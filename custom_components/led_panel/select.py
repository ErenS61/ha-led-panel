"""Select entities for LED Panel."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DOMAIN, DISPLAY_MODES, ANIMATION_IDS, ANIMATIONS,
    CLOCK_STYLES, TEXT_FONTS, TEXT_CHAR_HEIGHTS, TEXT_ANIMATIONS,
)
from .coordinator import LedPanelCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        LedPanelModeSelect(coordinator, entry),
        LedPanelAnimSelect(coordinator, entry),
        LedPanelClockStyleSelect(coordinator, entry),
        LedPanelFontSelect(coordinator, entry),
        LedPanelTextAnimSelect(coordinator, entry),
    ])


def _device_info(coordinator: LedPanelCoordinator) -> dict:
    return {
        "identifiers":  {(DOMAIN, coordinator.mac_address)},
        "name":         coordinator.device_name,
        "manufacturer": "BK Light",
        "model":        "iPixel Color 32×32",
    }


class LedPanelModeSelect(CoordinatorEntity, SelectEntity):
    _attr_icon = "mdi:monitor"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_mode"
        self._attr_name        = f"{coordinator.device_name} Mode"
        self._attr_options     = DISPLAY_MODES
        self._attr_device_info = _device_info(coordinator)

    @property
    def current_option(self) -> str:
        return self.coordinator.mode

    async def async_select_option(self, option: str) -> None:
        self.coordinator.mode = option
        await self.coordinator.apply_mode()
        self.async_write_ha_state()


class LedPanelAnimSelect(CoordinatorEntity, SelectEntity):
    _attr_icon = "mdi:animation-play"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_animation"
        self._attr_name        = f"{coordinator.device_name} Animation"
        self._attr_options     = ANIMATION_IDS
        self._attr_device_info = _device_info(coordinator)

    @property
    def current_option(self) -> str:
        return self.coordinator.anim_name

    async def async_select_option(self, option: str) -> None:
        self.coordinator.anim_name = option
        self.async_write_ha_state()


class LedPanelClockStyleSelect(CoordinatorEntity, SelectEntity):
    _attr_icon = "mdi:clock-outline"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_clock_style"
        self._attr_name        = f"{coordinator.device_name} Style horloge"
        self._attr_options     = [str(k) for k in CLOCK_STYLES.keys()]
        self._attr_device_info = _device_info(coordinator)

    @property
    def current_option(self) -> str:
        return str(self.coordinator.clock_style)

    async def async_select_option(self, option: str) -> None:
        self.coordinator.clock_style = int(option)
        self.async_write_ha_state()


class LedPanelFontSelect(CoordinatorEntity, SelectEntity):
    _attr_icon = "mdi:format-font"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_font"
        self._attr_name        = f"{coordinator.device_name} Police"
        self._attr_options     = TEXT_FONTS
        self._attr_device_info = _device_info(coordinator)

    @property
    def current_option(self) -> str:
        return self.coordinator.text_font

    async def async_select_option(self, option: str) -> None:
        self.coordinator.text_font = option
        self.async_write_ha_state()


class LedPanelTextAnimSelect(CoordinatorEntity, SelectEntity):
    _attr_icon = "mdi:text-box-outline"

    def __init__(self, coordinator: LedPanelCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id   = f"{coordinator.mac_address}_text_anim"
        self._attr_name        = f"{coordinator.device_name} Animation texte"
        self._attr_options     = [str(k) for k in TEXT_ANIMATIONS.keys()]
        self._attr_device_info = _device_info(coordinator)

    @property
    def current_option(self) -> str:
        return str(self.coordinator.text_anim)

    async def async_select_option(self, option: str) -> None:
        self.coordinator.text_anim = int(option)
        self.async_write_ha_state()
