"""Switch entities for LED Panel."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import LedPanelCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([LedPanelPowerSwitch(coordinator, entry)])


class LedPanelPowerSwitch(CoordinatorEntity, SwitchEntity):
    """Power switch for the LED panel."""

    _attr_icon = "mdi:power"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id  = f"{coordinator.mac_address}_power"
        self._attr_name       = f"{coordinator.device_name} Alimentation"
        self._attr_device_info = {
            "identifiers":  {(DOMAIN, coordinator.mac_address)},
            "name":         coordinator.device_name,
            "manufacturer": "BK Light",
            "model":        "iPixel Color 32×32",
        }

    @property
    def is_on(self) -> bool:
        return self.coordinator.power_on

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.set_power(True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.set_power(False)
        self.async_write_ha_state()
