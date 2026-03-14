"""LED Panel integration for Home Assistant."""

from __future__ import annotations

import logging
import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
import homeassistant.helpers.config_validation as cv

from .const import (
    DOMAIN,
    CONF_MAC_ADDRESS,
    CONF_DEVICE_NAME,
    SERVICE_SEND_TEXT,
    SERVICE_CLEAR,
    SERVICE_SHOW_WEATHER,
    SERVICE_START_ANIM,
    SERVICE_STOP_ANIM,
    ANIMATION_IDS,
    MODE_TEXT,
    MODE_CLOCK,
    MODE_ANALOG,
    MODE_ANALOG2,
    MODE_WEATHER,
    MODE_ANIMATION,
)
from .coordinator import LedPanelCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.SWITCH,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.TEXT,
    Platform.BUTTON,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up LED Panel from a config entry."""
    mac  = entry.data[CONF_MAC_ADDRESS]
    name = entry.data[CONF_DEVICE_NAME]

    coordinator = LedPanelCoordinator(hass, mac, name)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _register_services(hass, coordinator)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload LED Panel config entry."""
    coordinator: LedPanelCoordinator = hass.data[DOMAIN][entry.entry_id]
    await coordinator.stop_animation()

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


def _register_services(hass: HomeAssistant, coordinator: LedPanelCoordinator) -> None:
    """Register HA services."""

    async def svc_send_text(call: ServiceCall) -> None:
        coordinator.text        = call.data.get("text", coordinator.text)
        coordinator.text_color  = call.data.get("color", coordinator.text_color)
        coordinator.text_speed  = call.data.get("speed", coordinator.text_speed)
        coordinator.text_anim   = call.data.get("animation", coordinator.text_anim)
        coordinator.mode        = MODE_TEXT
        await coordinator.send_text()

    async def svc_clear(call: ServiceCall) -> None:
        await coordinator.clear()

    async def svc_show_weather(call: ServiceCall) -> None:
        coordinator.weather_lat  = call.data.get("lat",      coordinator.weather_lat)
        coordinator.weather_lon  = call.data.get("lon",      coordinator.weather_lon)
        coordinator.weather_days = call.data.get("days",     coordinator.weather_days)
        duration                 = call.data.get("duration", 5.0)
        coordinator.mode         = MODE_WEATHER
        await coordinator.show_weather(duration)

    async def svc_start_anim(call: ServiceCall) -> None:
        name = call.data.get("animation", coordinator.anim_name)
        fps  = call.data.get("fps", None)
        coordinator.anim_name = name
        coordinator.mode      = MODE_ANIMATION
        await coordinator.start_animation(name, fps)

    async def svc_stop_anim(call: ServiceCall) -> None:
        await coordinator.stop_animation()
        await coordinator.clear()

    hass.services.async_register(
        DOMAIN, SERVICE_SEND_TEXT, svc_send_text,
        schema=vol.Schema({
            vol.Optional("text"):      cv.string,
            vol.Optional("color"):     cv.string,
            vol.Optional("speed"):     vol.All(vol.Coerce(int), vol.Range(1, 255)),
            vol.Optional("animation"): vol.All(vol.Coerce(int), vol.Range(0, 10)),
        }),
    )

    hass.services.async_register(DOMAIN, SERVICE_CLEAR, svc_clear)

    hass.services.async_register(
        DOMAIN, SERVICE_SHOW_WEATHER, svc_show_weather,
        schema=vol.Schema({
            vol.Optional("lat"):      vol.Coerce(float),
            vol.Optional("lon"):      vol.Coerce(float),
            vol.Optional("days"):     vol.All(vol.Coerce(int), vol.Range(1, 7)),
            vol.Optional("duration"): vol.All(vol.Coerce(float), vol.Range(1, 30)),
        }),
    )

    hass.services.async_register(
        DOMAIN, SERVICE_START_ANIM, svc_start_anim,
        schema=vol.Schema({
            vol.Optional("animation"): vol.In(ANIMATION_IDS),
            vol.Optional("fps"):       vol.All(vol.Coerce(int), vol.Range(1, 24)),
        }),
    )

    hass.services.async_register(DOMAIN, SERVICE_STOP_ANIM, svc_stop_anim)
