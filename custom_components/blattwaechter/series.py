"""Chart data for one planting, read from Home Assistant's long-term statistics."""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta
from statistics import fmean
from typing import Any

from astral import LocationInfo
from astral.sun import elevation
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import HOURLY_DAYS, MAX_SERIES_DAYS

# field of the planting's "entities" -> key in the chart data
KEYS = {
    "moist": "moist",
    "soil": "soil",
    "temp": "air",
    "hum": "hum",
    "vpd": "vpd",
    "light": "light",
    "ec": "ec",
}
UNITS = {"temperature": "°C", "pressure": "kPa", "conductivity": "µS/cm"}
DIGITS = {"vpd": 2, "ec": 0, "light": 1}


def vpd_kpa(temp_c: float, humidity: float) -> float:
    """Vapour pressure deficit of the air (Tetens formula)."""
    saturation = 0.6108 * math.exp(17.27 * temp_c / (temp_c + 237.3))
    return max(0.0, saturation * (1 - min(100.0, max(0.0, humidity)) / 100))


def _parse_day(value: Any) -> date | None:
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        return None


def build(
    rows: dict[str, dict[int, dict[str, float | None]]],
    start: date,
    now: datetime,
    is_night: Any = None,
) -> dict[str, Any]:
    """Turn hourly rows {key: {hour epoch: {mean, min, max}}} into chart data.

    Days are local days, so a day with a clock change has 23 or 25 hours.
    """
    tz = now.tzinfo
    if "vpd" not in rows and "air" in rows and "hum" in rows:
        rows["vpd"] = {}
        for hour, air in rows["air"].items():
            hum = rows["hum"].get(hour)
            if hum and air["mean"] is not None and hum["mean"] is not None:
                value = vpd_kpa(air["mean"], hum["mean"])
                rows["vpd"][hour] = {"mean": value, "min": value, "max": value}

    end_hour = int(now.timestamp()) // 3600 * 3600
    midnight = datetime(start.year, start.month, start.day, tzinfo=tz)
    first = max(end_hour - HOURLY_DAYS * 24 * 3600, int(midnight.timestamp()))
    hours = list(range(first, end_hour, 3600))

    def rnd(key: str, value: float | None) -> float | None:
        return None if value is None else round(value, DIGITS.get(key, 1))

    hourly: dict[str, Any] = {"t0": first * 1000, "n": len(hours)}
    for key, points in rows.items():
        hourly[key] = [rnd(key, points.get(h, {}).get("mean")) for h in hours]
    hourly["night"] = [1 if is_night and is_night(h) else 0 for h in hours]

    count = (now.date() - start).days + 1
    daily: dict[str, Any] = {"d0": start.isoformat(), "n": count}
    for key, points in rows.items():
        buckets: list[list[dict[str, float | None]]] = [[] for _ in range(count)]
        for hour, point in points.items():
            index = (datetime.fromtimestamp(hour, tz).date() - start).days
            if 0 <= index < count and point["mean"] is not None:
                buckets[index].append(point)
        if key == "light":
            # lux averaged over an hour, added up over the day: kilolux hours
            daily[key] = [
                round(sum(p["mean"] for p in b) / 1000, 1) if b else None
                for b in buckets
            ]
            continue
        daily[key] = [rnd(key, fmean(p["mean"] for p in b)) if b else None for b in buckets]
        for name, pick, field in (("Min", min, "min"), ("Max", max, "max")):
            daily[key + name] = [
                rnd(
                    key,
                    pick(p[field] if p[field] is not None else p["mean"] for p in b),
                )
                if b
                else None
                for b in buckets
            ]
    return {
        "built": int(now.timestamp() * 1000),
        "air": "air" in rows,
        "tent": "hum" in rows or "vpd" in rows,
        "indoor": True,
        "auto": True,
        "hourly": hourly,
        "daily": daily,
    }


async def async_series(hass: HomeAssistant, planting: dict[str, Any]) -> dict[str, Any]:
    """Read the statistics of the entities chosen for a planting."""
    entities = planting.get("entities") or {}
    wanted = {
        KEYS[field]: str(entity)
        for field, entity in entities.items()
        if field in KEYS and entity
    }
    now = dt_util.now()
    clock = planting.get("clock") or {}
    start = (
        _parse_day(clock.get("day1"))
        or _parse_day(planting.get("sort"))
        or now.date() - timedelta(days=HOURLY_DAYS)
    )
    start = min(max(start, now.date() - timedelta(days=MAX_SERIES_DAYS)), now.date())
    if not wanted:
        return {"missing": [], "empty": True}

    begin = datetime(start.year, start.month, start.day, tzinfo=now.tzinfo)
    found = await get_instance(hass).async_add_executor_job(
        statistics_during_period,
        hass,
        dt_util.as_utc(begin),
        None,
        set(wanted.values()),
        "hour",
        UNITS,
        {"mean", "min", "max"},
    )
    rows = {
        key: {
            int(row["start"]): {
                "mean": row.get("mean"),
                "min": row.get("min"),
                "max": row.get("max"),
            }
            for row in found[entity]
        }
        for key, entity in wanted.items()
        if found.get(entity)
    }
    place = LocationInfo(latitude=hass.config.latitude, longitude=hass.config.longitude)

    def is_night(hour: int) -> bool:
        return elevation(place.observer, dt_util.utc_from_timestamp(hour + 1800)) < 0

    def work() -> dict[str, Any]:
        return build(rows, start, now, is_night)

    doc = await hass.async_add_executor_job(work)
    doc["missing"] = sorted(e for e in wanted.values() if not found.get(e))
    doc["empty"] = not rows
    for field in ("waterLine", "soilBand", "humBand", "vpdBand"):
        if entities.get(field) is not None:
            doc[field] = entities[field]
    return doc
