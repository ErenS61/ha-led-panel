"""Number entities for LED Panel."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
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
    async_add_entities([
        LedPanelBrightness(coordinator, entry),
        LedPanelTextSpeed(coordinator, entry),
        LedPanelAnimFps(coordinator, entry),
    ])


def _device_info(coordinator: LedPanelCoordinator) -> dict:
    return {
        "identifiers":  {(DOMAIN, coordinator.mac_address)},
        "name":         coordinator.device_name,
        "manufacturer": "BK Light",
        "model":        "iPixel Color 32×32",
    }


class LedPanelBrightness(CoordinatorEntity, NumberEntity):
    _attr_icon           = "mdi:brightness-6"
    _attr_native_min_value = 1
    _attr_native_max_value = 100
    _attr_native_step    = 1
    _attr_mode           = NumberMode.SLIDER

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_brightness"
        self._attr_name        = f"{coordinator.device_name} Luminosité"
        self._attr_device_info = _device_info(coordinator)

    @property
    def native_value(self) -> float:
        return self.coordinator.brightness

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.set_brightness(int(value))
        self.async_write_ha_state()


class LedPanelTextSpeed(CoordinatorEntity, NumberEntity):
    _attr_icon             = "mdi:speedometer"
    _attr_native_min_value = 1
    _attr_native_max_value = 255
    _attr_native_step      = 1
    _attr_mode             = NumberMode.SLIDER

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_text_speed"
        self._attr_name        = f"{coordinator.device_name} Vitesse texte"
        self._attr_device_info = _device_info(coordinator)

    @property
    def native_value(self) -> float:
        return self.coordinator.text_speed

    async def async_set_native_value(self, value: float) -> None:
        self.coordinator.text_speed = int(value)
        self.async_write_ha_state()


class LedPanelAnimFps(CoordinatorEntity, NumberEntity):
    _attr_icon             = "mdi:play-speed"
    _attr_native_min_value = 1
    _attr_native_max_value = 20
    _attr_native_step      = 1
    _attr_mode             = NumberMode.SLIDER

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_anim_fps"
        self._attr_name        = f"{coordinator.device_name} FPS animation"
        self._attr_device_info = _device_info(coordinator)

    @property
    def native_value(self) -> float:
        return self.coordinator.anim_fps

    async def async_set_native_value(self, value: float) -> None:
        self.coordinator.anim_fps = int(value)
        self.async_write_ha_state()
