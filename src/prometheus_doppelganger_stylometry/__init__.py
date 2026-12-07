"""prometheus-doppelganger-stylometry public API."""

from __future__ import annotations

from .engine import (
    build_foresight_tree,
    purify_corporate_jargon,
    verify_author_stylometry,
)
from .license_guard import LicenseStatus, check_license_status
from .models import (
    ConsequenceNode,
    ForesightTreeReport,
    JargonReplacement,
    PurifyReport,
    StylometryReport,
)

__all__ = [
    "ConsequenceNode",
    "ForesightTreeReport",
    "JargonReplacement",
    "LicenseStatus",
    "PurifyReport",
    "StylometryReport",
    "build_foresight_tree",
    "check_license_status",
    "purify_corporate_jargon",
    "verify_author_stylometry",
]
