"""Constants for Blattwächter."""

from __future__ import annotations

import re

DOMAIN = "blattwaechter"
VERSION = "0.11.4"
EVENT_PHASE = f"{DOMAIN}_phase_changed"
AI_CHECK_AT = (12, 5)
STORAGE_VERSION = 1
COLLECTIONS = ("plants", "equipment", "sensors", "settings")
CONF_ADMIN_ONLY = "admin_only"

URL_STATIC = "/blattwaechter_static"
URL_API = "/api/blattwaechter"

RE_DOC_ID = re.compile(r"[a-z0-9][a-z0-9._-]{0,79}")
RE_BLOB_ID = re.compile(r"[0-9a-f]{32}")

MAX_DOC_BYTES = 2 * 1024 * 1024
MAX_PHOTO_BYTES = 25 * 1024 * 1024
MAX_IMPORT_BYTES = 1024 * 1024 * 1024
MAX_UNPACKED_BYTES = 2 * 1024 * 1024 * 1024

# Hourly points kept for the detailed charts.
HOURLY_DAYS = 14
# A planting older than this is charted from here on.
MAX_SERIES_DAYS = 730
