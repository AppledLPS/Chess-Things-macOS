import json
import os

from settings_screen import DEFAULT_SETTINGS

def _get_settings_path():
    appdata = os.environ.get("APPDATA")
    if appdata:
        base = os.path.join(appdata, "ChessThings")
    else:
        base = os.path.join(os.path.expanduser("~"), ".chess_things")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "settings.json")

SETTINGS_PATH = _get_settings_path()

def load_settings():
    defaults = DEFAULT_SETTINGS.copy()
    if not os.path.exists(SETTINGS_PATH):
        return defaults
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return defaults

    if not isinstance(data, dict):
        return defaults

    result = defaults.copy()
    for key, value in data.items():
        if key in result and isinstance(value, type(result[key])):
            result[key] = value
    return result

def save_settings(settings):
    try:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except OSError:
        pass