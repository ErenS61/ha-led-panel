"""Constants for LED Panel integration."""

DOMAIN = "led_panel"

# Config entry keys
CONF_MAC_ADDRESS  = "mac_address"
CONF_DEVICE_NAME  = "device_name"
CONF_UPDATE_INTERVAL = "update_interval"

# Default values
DEFAULT_BRIGHTNESS    = 50
DEFAULT_SPEED         = 60
DEFAULT_UPDATE_INTERVAL = 30

# Display modes
MODE_TEXT     = "text"
MODE_CLOCK    = "clock"
MODE_ANALOG   = "analog"
MODE_ANALOG2  = "analog2"
MODE_WEATHER  = "weather"
MODE_ANIMATION = "animation"
MODE_IMAGE    = "image"

DISPLAY_MODES = [
    MODE_TEXT,
    MODE_CLOCK,
    MODE_ANALOG,
    MODE_ANALOG2,
    MODE_WEATHER,
    MODE_ANIMATION,
]

# Clock styles
CLOCK_STYLES = {
    0: "Style 1",
    1: "Style 2",
    2: "Style 3",
    3: "Style 4",
    4: "Style 5",
    5: "Style 6",
}

# Text fonts
TEXT_FONTS = ["CUSONG", "SIMSUN", "VCR_OSD_MONO"]

# Text char heights
TEXT_CHAR_HEIGHTS = [16, 32]

# Text animations
TEXT_ANIMATIONS = {
    0: "Fixe",
    1: "Défilement →",
    2: "Défilement ←",
    5: "Fondu",
    6: "Clignotant",
    7: "Laser",
}

# Animations
ANIM_FIRE    = "fire"
ANIM_MATRIX  = "matrix"
ANIM_SNOW    = "snow"
ANIM_AURORA  = "aurora"
ANIM_WAVES   = "waves"
ANIM_RAINBOW = "rainbow"
ANIM_PLASMA  = "plasma"

ANIMATIONS = {
    ANIM_FIRE:    {"label": "Feu",            "fps": 12},
    ANIM_MATRIX:  {"label": "Matrix",         "fps": 10},
    ANIM_SNOW:    {"label": "Neige",          "fps": 8},
    ANIM_AURORA:  {"label": "Aurore boréale", "fps": 6},
    ANIM_WAVES:   {"label": "Vagues",         "fps": 10},
    ANIM_RAINBOW: {"label": "Arc-en-ciel",    "fps": 12},
    ANIM_PLASMA:  {"label": "Plasma",         "fps": 12},
}

ANIMATION_IDS = list(ANIMATIONS.keys())

# Weather
WEATHER_DAYS_OPTIONS = [1, 3, 5, 7]

# Services
SERVICE_SEND_TEXT     = "send_text"
SERVICE_SEND_IMAGE    = "send_image"
SERVICE_CLEAR         = "clear"
SERVICE_SET_PIXELS    = "set_pixels"
SERVICE_SHOW_WEATHER  = "show_weather"
SERVICE_START_ANIM    = "start_animation"
SERVICE_STOP_ANIM     = "stop_animation"

# Coordinator update signal
SIGNAL_UPDATE = f"{DOMAIN}_update"
