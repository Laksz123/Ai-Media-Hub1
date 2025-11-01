import json
from pathlib import Path
from typing import Dict, Any


class Localization:
    def __init__(self):
        self.locales: Dict[str, Dict[str, str]] = {}
        self.load_locales()

    def load_locales(self):
        locales_dir = Path(__file__).parent.parent / "locales"
        for locale_file in locales_dir.glob("*.json"):
            lang = locale_file.stem
            with open(locale_file, "r", encoding="utf-8") as f:
                self.locales[lang] = json.load(f)

    def get(self, key: str, lang: str = "ru", **kwargs) -> str:
        text = self.locales.get(lang, {}).get(key, self.locales["ru"].get(key, key))
        if kwargs:
            try:
                return text.format(**kwargs)
            except (KeyError, IndexError):
                return text
        return text


i18n = Localization()
