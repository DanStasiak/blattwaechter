"""Websocket commands and file views used by the page."""

from __future__ import annotations

import io
import json
import tempfile
import zipfile
from datetime import timedelta
from pathlib import Path
from typing import Any

import voluptuous as vol
from aiohttp import web
from aiohttp.hdrs import CACHE_CONTROL
from homeassistant.components import websocket_api
from homeassistant.components.http import KEY_HASS, KEY_HASS_USER, HomeAssistantView
from homeassistant.components.http.auth import async_sign_path
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from . import ai
from .card import summary
from .const import (
    COLLECTIONS,
    CONF_ADMIN_ONLY,
    DOMAIN,
    MAX_IMPORT_BYTES,
    MAX_PHOTO_BYTES,
    MAX_UNPACKED_BYTES,
    RE_BLOB_ID,
    RE_DOC_ID,
    URL_API,
    VERSION,
)
from .journal import find_planting
from .series import async_series
from .store import Journal, JournalError, sniff

PHOTO_LINK_LIFE = timedelta(hours=24)


def journal_of(hass: HomeAssistant) -> Journal | None:
    """Return the loaded journal."""
    return hass.data.get(DOMAIN)


def may_read(hass: HomeAssistant, user: Any) -> bool:
    """Everyone in the house, unless the owner limited it to administrators."""
    journal = journal_of(hass)
    return journal is not None and (user.is_admin or not journal.admin_only)


def _blob_id(value: Any) -> str:
    """A photo id and nothing else, because the answer is a signed address."""
    if not isinstance(value, str) or not RE_BLOB_ID.fullmatch(value):
        raise vol.Invalid("not a photo id")
    return value


def _command(write: bool):
    """Shared checks and error answers for all commands."""

    def decorate(func):
        @callback
        def wrapper(
            hass: HomeAssistant,
            connection: websocket_api.ActiveConnection,
            msg: dict[str, Any],
        ) -> None:
            journal = journal_of(hass)
            if journal is None:
                connection.send_error(msg["id"], "not_ready", "Not set up")
                return
            if not may_read(hass, connection.user) or (
                write and not connection.user.is_admin
            ):
                connection.send_error(msg["id"], "unauthorized", "Not allowed")
                return
            try:
                func(hass, journal, connection, msg)
            except JournalError as err:
                connection.send_error(msg["id"], err.code, str(err))

        return wrapper

    return decorate


@websocket_api.websocket_command({vol.Required("type"): "blattwaechter/info"})
@_command(write=False)
def ws_info(hass, journal, connection, msg):
    """What this user may do."""
    connection.send_result(
        msg["id"],
        {
            "version": VERSION,
            "can_write": connection.user.is_admin,
            "ai": ai.available(hass),
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): "blattwaechter/subscribe",
        vol.Required("collection"): vol.In(COLLECTIONS),
    }
)
@_command(write=False)
def ws_subscribe(hass, journal, connection, msg):
    """Send the whole collection, then every change."""
    wanted = msg["collection"]

    @callback
    def changed(collection: str, doc_id: str, record: dict[str, Any] | None) -> None:
        if collection == wanted:
            connection.send_event(msg["id"], {"id": doc_id, "record": record})

    connection.subscriptions[msg["id"]] = journal.listen(changed)
    connection.send_result(msg["id"])
    connection.send_event(msg["id"], {"all": journal.all(wanted)})


@websocket_api.websocket_command({vol.Required("type"): "blattwaechter/plantings"})
@_command(write=False)
def ws_plantings(hass, journal, connection, msg):
    """The running plantings in short, for the card. Sent again on every change."""

    @callback
    def changed(collection: str, *_: Any) -> None:
        if collection == "plants":
            connection.send_event(msg["id"], {"plantings": summary(journal)})

    connection.subscriptions[msg["id"]] = journal.listen(changed)
    connection.send_result(msg["id"])
    changed("plants")


@websocket_api.websocket_command(
    {
        vol.Required("type"): "blattwaechter/get",
        vol.Required("collection"): vol.In(COLLECTIONS),
        vol.Required("doc_id"): str,
    }
)
@_command(write=False)
def ws_get(hass, journal, connection, msg):
    """One document."""
    connection.send_result(msg["id"], journal.get(msg["collection"], msg["doc_id"]))


@websocket_api.websocket_command(
    {
        vol.Required("type"): "blattwaechter/write",
        vol.Required("collection"): vol.In(COLLECTIONS),
        vol.Required("doc_id"): str,
        vol.Required("data"): dict,
        vol.Optional("merge", default=False): bool,
        vol.Optional("if_version"): int,
    }
)
@_command(write=True)
def ws_write(hass, journal, connection, msg):
    """Replace or merge a document."""
    record = journal.write(
        msg["collection"],
        msg["doc_id"],
        msg["data"],
        merge=msg["merge"],
        if_version=msg.get("if_version"),
    )
    connection.send_result(msg["id"], {"version": record["version"]})


@websocket_api.websocket_command(
    {
        vol.Required("type"): "blattwaechter/delete",
        vol.Required("collection"): vol.In(COLLECTIONS),
        vol.Required("doc_id"): str,
    }
)
@_command(write=True)
def ws_delete(hass, journal, connection, msg):
    """Remove a document."""
    journal.delete(msg["collection"], msg["doc_id"])
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "blattwaechter/sign_photos",
        vol.Required("ids"): vol.All([_blob_id], vol.Length(max=500)),
    }
)
@_command(write=False)
def ws_sign_photos(hass, journal, connection, msg):
    """Links for <img> and <video>, which cannot send a login.

    Each link belongs to the login that asked for it and ends after a day.
    """
    connection.send_result(
        msg["id"],
        {
            "expires_in": int(PHOTO_LINK_LIFE.total_seconds()),
            "urls": {
                blob_id: async_sign_path(
                    hass,
                    f"{URL_API}/photo/{blob_id}",
                    PHOTO_LINK_LIFE,
                    refresh_token_id=connection.refresh_token_id,
                )
                for blob_id in msg["ids"]
            },
        },
    )


@websocket_api.websocket_command(
    {vol.Required("type"): "blattwaechter/series", vol.Required("planting"): str}
)
@websocket_api.async_response
async def ws_series(hass, connection, msg):
    """Chart data for one planting."""
    if not may_read(hass, connection.user):
        connection.send_error(msg["id"], "unauthorized", "Not allowed")
        return
    try:
        _, plant, index = find_planting(journal_of(hass), msg["planting"])
    except JournalError as err:
        connection.send_error(msg["id"], err.code, str(err))
        return
    connection.send_result(msg["id"], await async_series(hass, plant["grows"][index]))


@websocket_api.websocket_command(
    {vol.Required("type"): "blattwaechter/ai_check", vol.Required("planting"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_ai_check(hass, connection, msg):
    """The AI looks at the plant now."""
    if (journal := journal_of(hass)) is None:
        connection.send_error(msg["id"], "not_ready", "Not set up")
        return
    try:
        verdict = await ai.async_check(hass, journal, msg["planting"])
    except JournalError as err:
        connection.send_error(msg["id"], err.code, str(err))
        return
    connection.send_result(msg["id"], verdict)


class _View(HomeAssistantView):
    def _journal(self, request: web.Request, *, write: bool = True) -> Journal:
        hass = request.app[KEY_HASS]
        journal = journal_of(hass)
        if journal is None:
            raise web.HTTPServiceUnavailable
        user = request[KEY_HASS_USER]
        if not may_read(hass, user) or (write and not user.is_admin):
            raise web.HTTPForbidden
        return journal


async def _receive(request: web.Request, target: Any, limit: int) -> int:
    """Copy the request body to `target`, but never more than `limit`."""
    size = 0
    async for chunk in request.content.iter_chunked(256 * 1024):
        size += len(chunk)
        if size > limit:
            raise web.HTTPRequestEntityTooLarge(max_size=limit, actual_size=size)
        await request.app[KEY_HASS].async_add_executor_job(target.write, chunk)
    return size


class PhotoUploadView(_View):
    """Store a photo."""

    url = f"{URL_API}/photo"
    name = "api:blattwaechter:photo"

    async def post(self, request: web.Request) -> web.Response:
        """Body = the image file itself."""
        journal = self._journal(request)
        request._client_max_size = MAX_PHOTO_BYTES  # noqa: SLF001
        buffer = io.BytesIO()
        await _receive(request, buffer, MAX_PHOTO_BYTES)
        try:
            blob_id = await request.app[KEY_HASS].async_add_executor_job(
                journal.save_blob, buffer.getvalue()
            )
        except JournalError as err:
            return self.json_message(str(err), 400)
        return self.json({"id": blob_id})


class PhotoView(_View):
    """Show a photo to somebody who may read the journal.

    An <img> cannot send a login, so the page uses links from ws_sign_photos.
    """

    url = f"{URL_API}/photo/{{blob_id}}"
    name = "api:blattwaechter:photo_file"

    async def get(self, request: web.Request, blob_id: str) -> web.StreamResponse:
        """Send the file with the type found in its content."""
        hass = request.app[KEY_HASS]
        journal = self._journal(request, write=False)

        def look() -> tuple[Path, str] | None:
            path = journal.blob_path(blob_id)
            if path is None:
                return None
            with path.open("rb") as file:
                kind = sniff(file.read(16))
            return (path, kind) if kind else None

        found = await hass.async_add_executor_job(look)
        if found is None:
            raise web.HTTPNotFound
        return web.FileResponse(
            found[0],
            headers={
                "Content-Type": found[1],
                CACHE_CONTROL: f"private, max-age={int(PHOTO_LINK_LIFE.total_seconds())}",
                "X-Content-Type-Options": "nosniff",
                "X-Robots-Tag": "noindex",
            },
        )


class BackupView(_View):
    """Save the whole journal as one file, and read such a file back."""

    url = f"{URL_API}/export"
    extra_urls = [f"{URL_API}/import"]
    name = "api:blattwaechter:export"

    async def get(self, request: web.Request) -> web.StreamResponse:
        """All documents and photos as a zip."""
        journal = self._journal(request)
        hass = request.app[KEY_HASS]
        docs = {
            c: {i: r["data"] for i, r in journal.all(c).items()} for c in COLLECTIONS
        }
        text = json.dumps(
            {
                "app": DOMAIN,
                "format": 1,
                "version": VERSION,
                "options": {CONF_ADMIN_ONLY: journal.admin_only},
                "docs": docs,
            },
            ensure_ascii=False,
        )

        def pack() -> Any:
            file = tempfile.TemporaryFile()  # noqa: SIM115
            with zipfile.ZipFile(file, "w", zipfile.ZIP_STORED) as archive:
                archive.writestr("journal.json", text, zipfile.ZIP_DEFLATED)
                for path in sorted(journal.blob_dir.glob("*")):
                    if RE_BLOB_ID.fullmatch(path.name) and path.name in text:
                        archive.write(path, f"photos/{path.name}")
            file.seek(0)
            return file

        file = await hass.async_add_executor_job(pack)
        day = dt_util.now().date().isoformat()
        response = web.StreamResponse(
            headers={
                "Content-Type": "application/zip",
                "Content-Disposition": f'attachment; filename="blattwaechter-{day}.zip"',
            }
        )
        try:
            await response.prepare(request)
            while chunk := await hass.async_add_executor_job(file.read, 512 * 1024):
                await response.write(chunk)
            await response.write_eof()
        finally:
            await hass.async_add_executor_job(file.close)
        return response

    async def post(self, request: web.Request) -> web.Response:
        """Add the documents of a saved file. A document with the same id is replaced."""
        journal = self._journal(request)
        hass = request.app[KEY_HASS]
        file = await hass.async_add_executor_job(tempfile.TemporaryFile)
        try:
            await _receive(request, file, MAX_IMPORT_BYTES)
            docs, photos, private = await hass.async_add_executor_job(
                _unpack, journal, file
            )
            for collection, items in docs.items():
                for doc_id, data in items.items():
                    journal.write(collection, doc_id, data)
        except JournalError as err:
            return self.json_message(str(err), 400)
        finally:
            await hass.async_add_executor_job(file.close)
        if private and not journal.admin_only:
            # A journal that was for administrators only stays that way.
            entry = hass.config_entries.async_entries(DOMAIN)[0]
            hass.config_entries.async_update_entry(
                entry, options={**entry.options, CONF_ADMIN_ONLY: True}
            )
        plants = docs.get("plants", {})
        return self.json(
            {
                "plants": len(plants),
                "plantings": sum(len(p.get("grows") or []) for p in plants.values()),
                "equipment": len(docs.get("equipment", {})),
                "photos": photos,
            }
        )


def _unpack(journal: Journal, file: Any) -> tuple[dict[str, dict[str, Any]], int, bool]:
    """Check the whole file first, then store its photos. Runs in the executor."""
    bad = JournalError("invalid_argument", "This is not a saved Blattwächter journal")
    try:
        with zipfile.ZipFile(file) as archive:
            infos = archive.infolist()
            if sum(i.file_size for i in infos) > MAX_UNPACKED_BYTES:
                raise JournalError("quota_exceeded", "The file is too large")
            content = json.loads(archive.read("journal.json"))
            if not isinstance(content, dict) or content.get("app") != DOMAIN:
                raise bad
            docs = content.get("docs")
            if not isinstance(docs, dict):
                raise bad
            for collection, items in docs.items():
                if collection not in COLLECTIONS or not isinstance(items, dict):
                    raise bad
                for doc_id, data in items.items():
                    if not RE_DOC_ID.fullmatch(doc_id) or not isinstance(data, dict):
                        raise bad
            count = 0
            for info in infos:
                folder, _, name = info.filename.partition("/")
                if folder == "photos" and RE_BLOB_ID.fullmatch(name):
                    journal.save_blob(archive.read(info), name)
                    count += 1
    except (zipfile.BadZipFile, KeyError, ValueError) as err:
        raise bad from err
    options = content.get("options")
    private = isinstance(options, dict) and options.get(CONF_ADMIN_ONLY) is True
    return docs, count, private


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register everything once."""
    for command in (
        ws_info,
        ws_subscribe,
        ws_plantings,
        ws_get,
        ws_write,
        ws_delete,
        ws_sign_photos,
        ws_series,
        ws_ai_check,
    ):
        websocket_api.async_register_command(hass, command)
    hass.http.register_view(PhotoUploadView)
    hass.http.register_view(PhotoView)
    hass.http.register_view(BackupView)
