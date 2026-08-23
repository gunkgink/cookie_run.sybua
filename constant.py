import os
DEVICE_ID = "127.0.0.1:5555"

# button path
# Base directory for templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

# --- Template Image Paths ---
ACTIVATE_RELAY_COOKIE_BUTTON = os.path.join(
    TEMPLATES_DIR, "activate_relay_cookie_button.png"
)
AUTO_SELECT_BOOST_BUTTON = os.path.join(
    TEMPLATES_DIR, "auto_select_boost_button.png"
)
CONFIRM = os.path.join(TEMPLATES_DIR, "confirm.png")
END_SCREEN_OK = os.path.join(TEMPLATES_DIR, "end_screen_ok.png")
FIRST_SCREEN_PLAY_BUTTON = os.path.join(
    TEMPLATES_DIR, "first_screen_play_button.png"
)
MULTI_BUY_BUTTON = os.path.join(TEMPLATES_DIR, "multi_buy_button.png")
OPEN_ALL = os.path.join(TEMPLATES_DIR, "open_all.png")
RAW_LOBBY = os.path.join(TEMPLATES_DIR, "raw_lobby.png")
SECOND_SCREEN_PLAY_BUTTON = os.path.join(
    TEMPLATES_DIR, "second_screen_play_button.png"
)
SELECT_BOOST_BUTTON = os.path.join(TEMPLATES_DIR, "select_boost_button.png")
STOP_BUTTON = os.path.join(TEMPLATES_DIR, "stop_button.png")
GET_BUTTON = os.path.join(TEMPLATES_DIR,"get_button.png")
FAST_START_BUTTON = os.path.join(TEMPLATES_DIR,"fast_start_button.png")