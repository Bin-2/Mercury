"""Keep references to Mozilla's mobile browser independent of desktop branding."""

import json
from pathlib import Path
import re


_RULES_PATH = (
    Path(__file__).resolve().parents[1]
    / "browser/branding/mercury/content/firefox-mobile-messages.json"
)
FIREFOX_MOBILE_MESSAGES = {
    path: tuple(keys)
    for path, keys in json.loads(_RULES_PATH.read_text(encoding="utf-8")).items()
}


def restore_firefox_mobile_branding(text: str, keys: tuple[str, ...]) -> str:
    def replace_message(match):
        message = match.group(0)
        if match.group(1) in keys:
            return re.sub(
                r"\{\s*-brand-product-name(?:\([^{}]*\))?\s*\}",
                "Firefox",
                message,
            )
        return message

    return re.sub(
        r"^([A-Za-z][\w-]*)\s*=.*?(?=^\S|\Z)",
        replace_message,
        text,
        flags=re.MULTILINE | re.DOTALL,
    )
