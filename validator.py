"""
validator.py  –  Address Validator & Cleaner
============================================
Validates, cleans, normalises, and deduplicates US address lists.
Works standalone — no external APIs required.
"""

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Optional

# ── Constants ─────────────────────────────────────────────────────────────────

US_STATES = {
    "AL","AK","AZ","AR","CA","CO","CT","DE","FL","GA",
    "HI","ID","IL","IN","IA","KS","KY","LA","ME","MD",
    "MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ",
    "NM","NY","NC","ND","OH","OK","OR","PA","RI","SC",
    "SD","TN","TX","UT","VT","VA","WA","WV","WI","WY",
    "DC","PR","GU","VI","AS","MP",
}

STATE_NAMES = {
    "alabama":"AL","alaska":"AK","arizona":"AZ","arkansas":"AR",
    "california":"CA","colorado":"CO","connecticut":"CT","delaware":"DE",
    "florida":"FL","georgia":"GA","hawaii":"HI","idaho":"ID",
    "illinois":"IL","indiana":"IN","iowa":"IA","kansas":"KS",
    "kentucky":"KY","louisiana":"LA","maine":"ME","maryland":"MD",
    "massachusetts":"MA","michigan":"MI","minnesota":"MN","mississippi":"MS",
    "missouri":"MO","montana":"MT","nebraska":"NE","nevada":"NV",
    "new hampshire":"NH","new jersey":"NJ","new mexico":"NM","new york":"NY",
    "north carolina":"NC","north dakota":"ND","ohio":"OH","oklahoma":"OK",
    "oregon":"OR","pennsylvania":"PA","rhode island":"RI","south carolina":"SC",
    "south dakota":"SD","tennessee":"TN","texas":"TX","utah":"UT",
    "vermont":"VT","virginia":"VA","washington":"WA","west virginia":"WV",
    "wisconsin":"WI","wyoming":"WY","district of columbia":"DC",
}

STREET_ABBR = {
    r"\bstreet\b": "St", r"\bavenue\b": "Ave", r"\bboulevard\b": "Blvd",
    r"\broad\b": "Rd",   r"\bdrive\b": "Dr",   r"\blane\b": "Ln",
    r"\bcourt\b": "Ct",  r"\bplace\b": "Pl",   r"\bcircle\b": "Cir",
    r"\bterrace\b": "Ter",r"\bparkway\b": "Pkwy",r"\bhighway\b": "Hwy",
    r"\bway\b": "Way",   r"\bloop\b": "Loop",  r"\btrail\b": "Trl",
}

UNIT_KEYWORDS = re.compile(
    r"\b(apt|apartment|unit|ste|suite|#|floor|fl|room|rm)\b", re.IGNORECASE
)
INTERSECTION_RE = re.compile(r"\s(&|and|@)\s", re.IGNORECASE)
ZIP_RE          = re.compile(r"^\d{5}(-\d{4})?$")
STREET_NUM_RE   = re.compile(r"^\d{1,5}[A-Za-z]?\s")


# ── Data model ────────────────────────────────────────────────────────────────

@dataclass
class ValidationResult:
    original:   str
    street:     str  = ""
    city:       str  = ""
    state:      str  = ""
    zip_code:   str  = ""
    is_valid:   bool = False
    issues:     list = field(default_factory=list)
    cleaned:    str  = ""

    @property
    def status(self) -> str:
        return "valid" if self.is_valid else "invalid"

    def to_dict(self) -> dict:
        return {
            "original":  self.original,
            "street":    self.street,
            "city":      self.city,
            "state":     self.state,
            "zip_code":  self.zip_code,
            "cleaned":   self.cleaned,
            "is_valid":  self.is_valid,
            "status":    self.status,
            "issues":    "; ".join(self.issues) if self.issues else "",
        }


# ── Cleaner ───────────────────────────────────────────────────────────────────

class AddressCleaner:
    """Normalise a raw address string."""

    @staticmethod
    def remove_accents(text: str) -> str:
        return "".join(
            c for c in unicodedata.normalize("NFD", text)
            if unicodedata.category(c) != "Mn"
        )

    @staticmethod
    def normalise_whitespace(text: str) -> str:
        return " ".join(text.split())

    @staticmethod
    def abbreviate_street_type(text: str) -> str:
        for pattern, abbr in STREET_ABBR.items():
            text = re.sub(pattern, abbr, text, flags=re.IGNORECASE)
        return text

    @staticmethod
    def normalise_state(state: str) -> str:
        s = state.strip().upper()
        if s in US_STATES:
            return s
        # Try full name
        return STATE_NAMES.get(state.strip().lower(), s)

    def clean(self, street: str, city: str,
              state: str, zip_code: str) -> tuple[str, str, str, str]:
        street   = self.remove_accents(self.normalise_whitespace(street)).title()
        street   = self.abbreviate_street_type(street)
        city     = self.remove_accents(self.normalise_whitespace(city)).title()
        state    = self.normalise_state(state)
        zip_code = self.normalise_whitespace(zip_code)
        return street, city, state, zip_code


# ── Validator ─────────────────────────────────────────────────────────────────

class AddressValidator:
    """
    Validate a single address.
    Optionally restrict to a specific state (e.g. state_filter="CA").
    """

    def __init__(self, state_filter: Optional[str] = None):
        self.state_filter = state_filter.upper() if state_filter else None
        self.cleaner      = AddressCleaner()

    def validate(self, street: str, city: str = "",
                 state: str = "", zip_code: str = "") -> ValidationResult:

        original = ", ".join(p for p in [street, city, state, zip_code] if p)
        issues   = []

        # ── Clean first ──────────────────────────────────────────────────────
        street, city, state, zip_code = self.cleaner.clean(
            street, city, state, zip_code
        )

        # ── Rules ────────────────────────────────────────────────────────────
        if not street:
            issues.append("Street is empty")

        elif len(street) < 8:
            issues.append("Street too short")

        elif not STREET_NUM_RE.match(street):
            issues.append("Missing street number")

        if INTERSECTION_RE.search(street):
            issues.append("Looks like an intersection, not an address")

        if UNIT_KEYWORDS.search(street) and not re.search(r"\d", street[street.lower().find("apt"):street.lower().find("apt")+10] if "apt" in street.lower() else "x"):
            pass  # unit designator is fine as long as there's a number

        if state and state not in US_STATES:
            issues.append(f"Unknown state: '{state}'")

        if self.state_filter and state and state != self.state_filter:
            issues.append(f"State '{state}' filtered out (expected {self.state_filter})")

        if zip_code and not ZIP_RE.match(zip_code):
            issues.append(f"Invalid ZIP code: '{zip_code}'")

        # ── Build cleaned string ─────────────────────────────────────────────
        parts   = [p for p in [street, city, state, zip_code] if p]
        cleaned = ", ".join(parts)

        return ValidationResult(
            original  = original,
            street    = street,
            city      = city,
            state     = state,
            zip_code  = zip_code,
            is_valid  = len(issues) == 0,
            issues    = issues,
            cleaned   = cleaned,
        )


# ── Batch processor ───────────────────────────────────────────────────────────

class AddressProcessor:
    """
    Process a list of address dicts through validation,
    deduplication, and optional state filtering.

    Each input dict must have at least a 'street' key.
    Optional keys: 'city', 'state', 'zip_code'.
    """

    def __init__(self, state_filter: Optional[str] = None):
        self.validator    = AddressValidator(state_filter)
        self.state_filter = state_filter

    def process(self, addresses: list[dict]) -> dict:
        results     = []
        seen        = set()
        valid_count = 0
        dup_count   = 0

        for addr in addresses:
            street   = addr.get("street",   "").strip()
            city     = addr.get("city",     "").strip()
            state    = addr.get("state",    "").strip()
            zip_code = addr.get("zip_code", "").strip()

            result = self.validator.validate(street, city, state, zip_code)

            # Deduplication key: cleaned address lowercase
            key = result.cleaned.lower()
            if key and key in seen:
                dup_count += 1
                result.issues.append("Duplicate removed")
                result.is_valid = False
            elif key:
                seen.add(key)

            if result.is_valid:
                valid_count += 1

            results.append(result)

        return {
            "results":     results,
            "total":       len(results),
            "valid":       valid_count,
            "invalid":     len(results) - valid_count - dup_count,
            "duplicates":  dup_count,
            "state_filter": self.state_filter or "none",
        }
