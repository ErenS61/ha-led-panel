"""Config flow for LED Panel integration."""

from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.data_entry_flow import FlowResult

from .const import DOMAIN, CONF_MAC_ADDRESS, CONF_DEVICE_NAME


class LedPanelConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the config flow for LED Panel."""

    VERSION = 1

    def __init__(self) -> None:
        self._discovered: dict[str, str] = {}  # mac → name
        self._mac: str | None = None

    async def async_step_user(self, user_input=None) -> FlowResult:
        """Step 1 — show discovered devices or manual entry."""
        errors: dict[str, str] = {}

        # Discover nearby BLE devices
        self._discovered = {}
        for info in async_discovered_service_info(self.hass, connectable=True):
            name = info.name or info.address
            if "pixel" in name.lower() or "ipixel" in name.lower() or "bklight" in name.lower():
                self._discovered[info.address] = name

        if user_input is not None:
            mac  = user_input[CONF_MAC_ADDRESS].upper().strip()
            name = user_input.get(CONF_DEVICE_NAME) or self._discovered.get(mac, "LED Panel")

            await self.async_set_unique_id(mac)
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=name,
                data={CONF_MAC_ADDRESS: mac, CONF_DEVICE_NAME: name},
            )

        # Build schema — prefill MAC if only one device found
        default_mac = next(iter(self._discovered), "")

        # Show discovered devices as hint
        description = ""
        if self._discovered:
            found = ", ".join(f"{n} ({m})" for m, n in self._discovered.items())
            description = f"Appareils détectés : {found}"

        schema = vol.Schema({
            vol.Required(CONF_MAC_ADDRESS, default=default_mac): str,
            vol.Optional(CONF_DEVICE_NAME, default="LED Panel"): str,
        })

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={"discovered": description},
        )

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> FlowResult:
        """Handle Bluetooth auto-discovery."""
        mac  = discovery_info.address.upper()
        name = discovery_info.name or "LED Panel"

        await self.async_set_unique_id(mac)
        self._abort_if_unique_id_configured()

        self._mac = mac
        self.context["title_placeholders"] = {"name": name, "mac": mac}
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None) -> FlowResult:
        """Confirm auto-discovered device."""
        if user_input is not None:
            name = user_input.get(CONF_DEVICE_NAME, "LED Panel")
            return self.async_create_entry(
                title=name,
                data={CONF_MAC_ADDRESS: self._mac, CONF_DEVICE_NAME: name},
            )

        schema = vol.Schema({
            vol.Optional(CONF_DEVICE_NAME, default="LED Panel"): str,
        })

        return self.async_show_form(
            step_id="confirm",
            data_schema=schema,
            description_placeholders={
                "mac": self._mac,
            },
        )
