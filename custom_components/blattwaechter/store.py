"""Documents and photos, kept in Home Assistant's own configuration folder."""

from __future__ import annotations

import copy
import json
import logging
import secrets
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store

from .const import (
    COLLECTIONS,
    DOMAIN,
    MAX_DOC_BYTES,
    RE_BLOB_ID,
    RE_DOC_ID,
    STORAGE_VERSION,
)

_LOGGER = logging.getLogger(__name__)
SAVE_DELAY = 2
ORPHAN_AGE = 24 * 3600

Listener = Callable[[str, str, dict[str, Any] | None], None]


class JournalError(Exception):
    """A request that cannot be carried out. `code` is sent to the page."""

    def __init__(self, code: str, message: str) -> None:
        """Keep the code next to the text."""
        super().__init__(message)
        self.code = code


def sniff(data: bytes) -> str | None:
    """Return the media type from the first bytes, or None if it is not allowed."""
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[4:8] == b"ftyp":
        return "video/mp4"
    return None


class Journal:
    """All documents of the plant journal."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Prepare one store per collection."""
        self.hass = hass
        self.blob_dir = Path(hass.config.path(DOMAIN, "photos"))
        self._stores: dict[str, Store[dict[str, Any]]] = {
            c: Store(hass, STORAGE_VERSION, f"{DOMAIN}.{c}", private=True)
            for c in COLLECTIONS
        }
        self._docs: dict[str, dict[str, dict[str, Any]]] = {c: {} for c in COLLECTIONS}
        self._listeners: list[Listener] = []
        self.admin_only = False

    async def async_load(self) -> None:
        """Read everything from disk."""
        for name, store in self._stores.items():
            data = await store.async_load()
            self._docs[name] = dict((data or {}).get("docs", {}))
        await self.hass.async_add_executor_job(
            lambda: self.blob_dir.mkdir(parents=True, exist_ok=True)
        )

    async def async_flush(self) -> None:
        """Write everything now."""
        for name, store in self._stores.items():
            await store.async_save({"docs": self._docs[name]})

    @callback
    def listen(self, listener: Listener) -> Callable[[], None]:
        """Call `listener` on every change."""
        self._listeners.append(listener)

        @callback
        def remove() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return remove

    def _check(self, collection: str, doc_id: str) -> None:
        if collection not in COLLECTIONS:
            raise JournalError("invalid_argument", "Unknown collection")
        if not RE_DOC_ID.fullmatch(doc_id):
            raise JournalError("invalid_argument", "Invalid id")

    def all(self, collection: str) -> dict[str, dict[str, Any]]:
        """Return every record {id: {version, data}} of a collection."""
        if collection not in COLLECTIONS:
            raise JournalError("invalid_argument", "Unknown collection")
        return self._docs[collection]

    def get(self, collection: str, doc_id: str) -> dict[str, Any] | None:
        """Return one record {version, data} or None."""
        self._check(collection, doc_id)
        return self._docs[collection].get(doc_id)

    @callback
    def write(
        self,
        collection: str,
        doc_id: str,
        data: dict[str, Any],
        *,
        merge: bool = False,
        if_version: int | None = None,
    ) -> dict[str, Any]:
        """Replace a document, or merge top-level fields into it."""
        self._check(collection, doc_id)
        old = self._docs[collection].get(doc_id)
        if merge and old is None:
            raise JournalError("not_found", "This record does not exist")
        if if_version is not None and (old["version"] if old else 0) != if_version:
            raise JournalError("conflict", "The record was changed in the meantime")
        new = {**(old["data"] if merge and old else {}), **copy.deepcopy(data)}
        try:
            size = len(json.dumps(new, allow_nan=False).encode())
        except (TypeError, ValueError) as err:
            raise JournalError("invalid_argument", "Not plain JSON data") from err
        if size > MAX_DOC_BYTES:
            raise JournalError("quota_exceeded", "The record is too large")
        record = {"version": (old["version"] if old else 0) + 1, "data": new}
        self._docs[collection][doc_id] = record
        self._changed(collection, doc_id, record)
        return record

    @callback
    def delete(self, collection: str, doc_id: str) -> None:
        """Remove a document. Photos that nothing uses go with the daily clean-up."""
        self._check(collection, doc_id)
        if self._docs[collection].pop(doc_id, None) is not None:
            self._changed(collection, doc_id, None)

    @callback
    def _changed(
        self, collection: str, doc_id: str, record: dict[str, Any] | None
    ) -> None:
        self._stores[collection].async_delay_save(
            lambda: {"docs": self._docs[collection]}, SAVE_DELAY
        )
        for listener in list(self._listeners):
            listener(collection, doc_id, record)

    # ---- photos ----

    def blob_path(self, blob_id: str) -> Path | None:
        """Return the file of a photo, or None. Runs in the executor."""
        if not RE_BLOB_ID.fullmatch(blob_id):
            return None
        path = self.blob_dir / blob_id
        return path if path.is_file() else None

    def save_blob(self, data: bytes, blob_id: str | None = None) -> str:
        """Store a photo and return its id. Runs in the executor."""
        if sniff(data) is None:
            raise JournalError("invalid_argument", "Only JPEG, PNG, WebP or MP4")
        blob_id = blob_id or secrets.token_hex(16)
        if not RE_BLOB_ID.fullmatch(blob_id):
            raise JournalError("invalid_argument", "Invalid photo id")
        self.blob_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.blob_dir / f".{blob_id}.tmp"
        tmp.write_bytes(data)
        tmp.replace(self.blob_dir / blob_id)
        return blob_id

    async def async_clean_photos(self, *_: Any) -> int:
        """Delete photos that no record mentions any more and that are a day old."""
        text = json.dumps([self._docs[c] for c in COLLECTIONS])

        def clean() -> int:
            removed = 0
            limit = time.time() - ORPHAN_AGE
            for path in self.blob_dir.glob("*"):
                if (
                    RE_BLOB_ID.fullmatch(path.name)
                    and path.name not in text
                    and path.stat().st_mtime < limit
                ):
                    path.unlink(missing_ok=True)
                    removed += 1
            return removed

        removed = await self.hass.async_add_executor_job(clean)
        if removed:
            _LOGGER.debug("Removed %s unused photos", removed)
        return removed
