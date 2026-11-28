"""Keep references to Mozilla's mobile browser independent of desktop branding."""

import re


FIREFOX_MOBILE_MESSAGES = {
    "browser/browser/preferences/moreFromMozilla.ftl": (
        "more-from-moz-firefox-mobile-title",
        "more-from-moz-firefox-mobile-title-1",
        "more-from-moz-firefox-mobile",
        "more-from-moz-qr-code-firefox-mobile-img",
    ),
    "browser/browser/preferences/fxaPairDevice.ftl": (
        "fxa-qrcode-pair-title",
        "fxa-qrcode-pair-step1",
    ),
    "browser/browser/firefoxView.ftl": (
        "firefoxview-syncedtabs-adddevice-description-2",
        "firefoxview-syncedtabs-adddevice-description-3",
        "firefoxview-syncedtabs-adddevice-primarybutton",
    ),
    "browser/browser/protections.ftl": ("mobile-app-links",),
    "browser/browser/newtab/newtab.ftl": (
        "newtab-download-mobile-highlight-title",
        "newtab-download-mobile-highlight-body-variant-c",
        "newtab-download-mobile-highlight-image",
    ),
    "browser/browser/newtab/onboarding.ftl": (
        "mr2022-onboarding-mobile-download-cta-text",
        "mr2022-onboarding-no-mobile-download-cta-text",
        "mr2022-onboarding-mobile-download-image-alt",
        "desktop-to-mobile-subtitle",
        "desktop-to-mobile-qr-code-alt",
    ),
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
