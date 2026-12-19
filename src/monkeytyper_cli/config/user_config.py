import json
import pathlib
import sys

from pydantic import BaseModel, ValidationError

from monkeytyper_cli.core.models import GameMode, Language

DEFAULT_CONFIG_DIR_NAME = "monkeytyper-cli"
DEFAULT_CONFIG_FILE_NAME = "user_settings.json"


def get_config_path() -> pathlib.Path:
    """Determines the path for the user configuration file."""
    if sys.platform == "win32":
        app_data = pathlib.Path.home() / "AppData" / "Local"
    elif sys.platform == "darwin":
        app_data = pathlib.Path.home() / "Library" / "Application Support"
    else:  # Assume Linux/other Unix-like
        app_data = pathlib.Path.home() / ".config"

    config_dir = app_data / DEFAULT_CONFIG_DIR_NAME
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir / DEFAULT_CONFIG_FILE_NAME


class UserSettings(BaseModel):
    """User-specific preferences."""

    default_language: Language = Language.EN
    default_mode: GameMode = GameMode.TIME
    default_duration: int = 30  # Default for time mode
    default_length: int = 25  # Default for words mode

    def save(self) -> None:
        """Saves the current settings to the user config file."""
        config_file = get_config_path()
        try:
            config_file.write_text(self.model_dump_json(indent=4), encoding="utf-8")
        except OSError as e:
            print(f"Error saving user settings to {config_file}: {e}", file=sys.stderr)

    @classmethod
    def load(cls) -> "UserSettings":
        """Loads settings from the user config file, returning defaults if unavailable."""
        config_file = get_config_path()
        if not config_file.exists():
            return cls()

        try:
            data = json.loads(config_file.read_text(encoding="utf-8"))
            return cls(**data)
        except (OSError, json.JSONDecodeError, ValidationError) as e:
            print(
                f"Error loading user settings from {config_file}: {e}. Using defaults.",
                file=sys.stderr,
            )
            return cls()
