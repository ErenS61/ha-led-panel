"""Coordinator for LED Panel integration."""

from __future__ import annotations

import asyncio
import io
import json
import logging
import os
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DOMAIN,
    DEFAULT_UPDATE_INTERVAL,
    ANIMATIONS,
    MODE_TEXT,
    MODE_CLOCK,
    MODE_ANALOG,
    MODE_ANALOG2,
    MODE_WEATHER,
    MODE_ANIMATION,
)
from .render_animations import create_animation
from .render_clock import render_analog_clock, render_analog_clock_square
from .render_weather import render_weather_frame, wmo_info

_LOGGER = logging.getLogger(__name__)


class LedPanelCoordinator(DataUpdateCoordinator):
    """Manages BLE connection and state for one LED Panel device."""

    def __init__(self, hass: HomeAssistant, mac_address: str, device_name: str) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_UPDATE_INTERVAL),
        )
        self.mac_address = mac_address.upper()
        self.device_name = device_name

        self._client     = None   # pypixelcolor.client.AsyncClient
        self._lock       = asyncio.Lock()

        # Display state
        self.mode        = MODE_TEXT
        self.power_on    = True
        self.brightness  = 50
        self.text        = "Hello!"
        self.text_color  = "ffffff"
        self.text_speed  = 60
        self.text_anim   = 1
        self.text_font   = "CUSONG"
        self.text_height = 16
        self.clock_style = 0
        self.anim_name   = "fire"
        self.anim_fps    = 10
        self.weather_lat = 0.0
        self.weather_lon = 0.0
        self.weather_days= 3

        # Runtime
        self._anim_task: asyncio.Task | None = None
        self._anim_running  = False
        self._weather_cache: dict = {}

    # ── Connection ────────────────────────────────────────────────────────────

    async def _get_client(self):
        """Return a connected AsyncClient, creating/reconnecting if needed."""
        if self._client is not None and self._client._connected:
            return self._client

        from pypixelcolor.client import AsyncClient  # type: ignore
        self._client = AsyncClient(self.mac_address)
        await self._client.connect()
        _LOGGER.info("[LED Panel] Connected to %s (%s)", self.device_name, self.mac_address)
        return self._client

    async def _disconnect(self) -> None:
        if self._client is not None:
            try:
                await self._client.disconnect()
            except Exception:
                pass
            self._client = None

    # ── Generic send ─────────────────────────────────────────────────────────

    async def _send(self, method: str, **kwargs) -> bool:
        """Call a method on AsyncClient with auto-reconnect on failure."""
        async with self._lock:
            for attempt in range(2):
                try:
                    client = await self._get_client()
                    await getattr(client, method)(**kwargs)
                    return True
                except Exception as err:
                    _LOGGER.warning("[LED Panel] %s failed (attempt %d): %s", method, attempt+1, err)
                    self._client = None
                    if attempt == 1:
                        return False
        return False

    async def _send_image(self, img) -> bool:
        """Save a PIL Image as temp PNG and send via send_image()."""
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            tmp = f.name
        try:
            await self.hass.async_add_executor_job(
                lambda: img.save(tmp, "PNG", compress_level=1)
            )
            return await self._send("send_image", path=tmp)
        finally:
            try: os.unlink(tmp)
            except OSError: pass

    # ── Coordinator update ────────────────────────────────────────────────────

    async def _async_update_data(self) -> dict:
        return {
            "connected": self._client is not None and getattr(self._client, "_connected", False),
            "mode": self.mode,
        }

    # ── Panel commands ────────────────────────────────────────────────────────

    async def set_power(self, on: bool) -> None:
        self.power_on = on
        await self._send("set_power", on=on)

    async def set_brightness(self, level: int) -> None:
        self.brightness = level
        await self._send("set_brightness", level=level)

    async def set_orientation(self, orientation: int) -> None:
        await self._send("set_orientation", orientation=orientation)

    async def send_text(self) -> None:
        await self._send(
            "send_text",
            text=self.text,
            color=self.text_color,
            speed=self.text_speed,
            animation=self.text_anim,
            rainbow_mode=0,
        )

    async def set_clock(self) -> None:
        await self._send("set_clock_mode", style=self.clock_style)

    async def clear(self) -> None:
        await self._send("clear")

    # ── Animation ─────────────────────────────────────────────────────────────

    async def start_animation(self, name: str, fps: int | None = None) -> None:
        await self.stop_animation()
        self.anim_name     = name
        self.anim_fps      = fps or ANIMATIONS.get(name, {}).get("fps", 10)
        self._anim_running = True
        self._anim_task    = asyncio.create_task(self._anim_loop(), name=f"led_anim_{name}")

    async def stop_animation(self) -> None:
        self._anim_running = False
        if self._anim_task and not self._anim_task.done():
            self._anim_task.cancel()
            try: await self._anim_task
            except asyncio.CancelledError: pass
        self._anim_task = None

    async def _anim_loop(self) -> None:
        anim     = create_animation(self.anim_name)
        interval = 1.0 / max(1, self.anim_fps)
        while self._anim_running:
            t0 = time.monotonic()
            try:
                frame = await self.hass.async_add_executor_job(anim.next_frame)
                await self._send_image(frame)
            except asyncio.CancelledError:
                break
            except Exception as err:
                _LOGGER.error("[LED Panel] Animation frame error: %s", err)
                await asyncio.sleep(1.0)
                continue
            await asyncio.sleep(max(0.0, interval - (time.monotonic() - t0)))

    # ── Analog clock ──────────────────────────────────────────────────────────

    async def start_analog_clock(self, square: bool = False) -> None:
        await self.stop_animation()
        self._anim_running = True
        self._anim_task    = asyncio.create_task(
            self._analog_loop(square), name="led_analog_clock"
        )

    async def _analog_loop(self, square: bool) -> None:
        render_fn = render_analog_clock_square if square else render_analog_clock
        while self._anim_running:
            try:
                now   = datetime.now()
                frame = await self.hass.async_add_executor_job(render_fn, now)
                await self._send_image(frame)
            except asyncio.CancelledError:
                break
            except Exception as err:
                _LOGGER.error("[LED Panel] Analog clock error: %s", err)
            await asyncio.sleep(1.0)

    # ── Weather ───────────────────────────────────────────────────────────────

    async def fetch_weather(self, lat: float, lon: float, days: int) -> list[dict]:
        cache_key = f"{lat:.3f},{lon:.3f},{days}"
        cached    = self._weather_cache.get(cache_key)
        if cached and (time.time() - cached["ts"]) < 1800:
            return cached["data"]

        def _fetch():
            params = urllib.parse.urlencode({
                "latitude": lat, "longitude": lon,
                "daily":    "weathercode,temperature_2m_max,temperature_2m_min",
                "timezone": "auto", "forecast_days": days,
            })
            with urllib.request.urlopen(
                f"https://api.open-meteo.com/v1/forecast?{params}", timeout=10
            ) as r:
                return json.loads(r.read())

        raw    = await self.hass.async_add_executor_job(_fetch)
        daily  = raw.get("daily", {})
        import datetime as dt
        DAYS   = ["Lun","Mar","Mer","Jeu","Ven","Sam","Dim"]
        result = []
        for i, date_str in enumerate(daily.get("time", [])):
            code       = int(daily.get("weathercode", [0])[i] or 0)
            desc, icon = wmo_info(code)
            d          = dt.date.fromisoformat(date_str)
            result.append({
                "date": date_str, "day": "Auj." if i == 0 else DAYS[d.weekday()],
                "code": code, "desc": desc, "icon": icon,
                "temp_max": round(float(daily.get("temperature_2m_max",[0])[i] or 0), 1),
                "temp_min": round(float(daily.get("temperature_2m_min",[0])[i] or 0), 1),
            })
        self._weather_cache[cache_key] = {"ts": time.time(), "data": result}
        return result

    async def show_weather(self, duration: float = 5.0) -> None:
        await self.stop_animation()
        forecast = await self.fetch_weather(self.weather_lat, self.weather_lon, self.weather_days)
        for day in forecast:
            frame = await self.hass.async_add_executor_job(render_weather_frame, day)
            await self._send_image(frame)
            await asyncio.sleep(duration)

    # ── Mode dispatcher ───────────────────────────────────────────────────────

    async def apply_mode(self) -> None:
        if not self.power_on:
            await self.clear(); return
        dispatch = {
            MODE_TEXT:      self.send_text,
            MODE_CLOCK:     self.set_clock,
            MODE_ANALOG:    lambda: self.start_analog_clock(square=False),
            MODE_ANALOG2:   lambda: self.start_analog_clock(square=True),
            MODE_ANIMATION: lambda: self.start_animation(self.anim_name, self.anim_fps),
            MODE_WEATHER:   self.show_weather,
        }
        fn = dispatch.get(self.mode)
        if fn: await fn()

    # ── Cleanup ───────────────────────────────────────────────────────────────

    async def async_shutdown(self) -> None:
        await self.stop_animation()
        await self._disconnect()
