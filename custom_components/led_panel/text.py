"""Text entity for LED Panel."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MODE_TEXT
from .coordinator import LedPanelCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([LedPanelTextEntity(coordinator, entry)])


class LedPanelTextEntity(CoordinatorEntity, TextEntity):
    """Text to display on the LED panel."""

    _attr_icon      = "mdi:message-text"
    _attr_min       = 1
    _attr_max       = 200
    _attr_pattern   = None

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_text"
        self._attr_name        = f"{coordinator.device_name} Texte"
        self._attr_device_info = {
            "identifiers":  {(DOMAIN, coordinator.mac_address)},
            "name":         coordinator.device_name,
            "manufacturer": "BK Light",
            "model":        "iPixel Color 32×32",
        }

    @property
    def native_value(self) -> str:
        return self.coordinator.text

    async def async_set_value(self, value: str) -> None:
        self.coordinator.text = value
        self.coordinator.mode = MODE_TEXT
        await self.coordinator.send_text()
        self.async_write_ha_state()
