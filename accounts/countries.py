"""Build country dial-code choices from the phonenumbers library."""

from __future__ import annotations

from functools import lru_cache

import phonenumbers
import pycountry

# Common defaults shown near the top of the list
PRIORITY_REGIONS = ("NZ", "AU", "US", "GB", "CA", "DE", "FR", "AE", "TR", "IR", "IN", "CN", "JP")

EXTRA_REGION_NAMES = {
    "AC": "Ascension Island",
    "TA": "Tristan da Cunha",
    "XK": "Kosovo",
    "IR": "Iran",
    "RU": "Russia",
    "KR": "South Korea",
    "VN": "Vietnam",
    "SY": "Syria",
    "LA": "Laos",
    "MD": "Moldova",
    "BO": "Bolivia",
    "VE": "Venezuela",
    "TZ": "Tanzania",
}


def _region_display_name(region: str) -> str:
    if region in EXTRA_REGION_NAMES:
        return EXTRA_REGION_NAMES[region]
    country = pycountry.countries.get(alpha_2=region)
    if country:
        return country.name
    return region


def _flag_emoji(region: str) -> str:
    if len(region) != 2 or not region.isalpha():
        return "🌐"
    return "".join(chr(127397 + ord(c)) for c in region.upper())


@lru_cache(maxsize=1)
def get_country_choices() -> tuple[tuple[str, str], ...]:
    """
    Return (region_code, label) choices, e.g. ("IR", "🇮🇷 Iran (+98)").
    Region codes keep shared dial codes (+1) unambiguous.
    """
    items: list[tuple[str, str, str]] = []
    for region in sorted(phonenumbers.SUPPORTED_REGIONS):
        if not region or len(region) != 2:
            continue
        dial = phonenumbers.country_code_for_region(region)
        if not dial:
            continue
        name = _region_display_name(region)
        label = f"{_flag_emoji(region)} {name} (+{dial})"
        items.append((region, name, label))

    items.sort(key=lambda row: row[1].lower())

    by_region = {region: label for region, _name, label in items}
    ordered_priority = [(r, by_region[r]) for r in PRIORITY_REGIONS if r in by_region]
    rest = [(region, label) for region, _name, label in items if region not in set(PRIORITY_REGIONS)]
    return tuple(ordered_priority + rest)


def split_e164(phone: str) -> tuple[str, str]:
    """Return (region_code, national_number) for form initial values."""
    parsed = phonenumbers.parse(phone, None)
    region = phonenumbers.region_code_for_number(parsed) or ""
    return region, str(parsed.national_number)
