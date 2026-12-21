"""The run's time zone, one owner (L-J4JR): how heartbeat, run-watch, run-costs and run-charts (and
any other skill's script that loads this file by its path) read and write a run's times.

watch.json's optional "timezone" names the run's IANA zone ("Europe/Helsinki"), recorded in Prepare. With it,
every time a script shows is that zone's wall clock, whatever zone the computer is in now (an owner who
travels mid-run), and every naive time (facts.json's "YYYY-MM-DD HH:MM", an ISO time with no offset) is read
in it. A time with an offset is an instant and keeps it. Without it (a run from before 5.59.0), each caller
keeps what it did: this computer's own zone, and run-charts' inference from times.log's offsets.

Nothing here sets the process's TZ: run-watch reads ps's start times in this computer's own zone.
Python 3.9 (macOS's /usr/bin/python3) and `python3 -I` both load it: callers load it by its path
(importlib.util.spec_from_file_location), never from sys.path.
"""

from __future__ import annotations

import math
import re
from datetime import datetime, timedelta

ISO_TIME = re.compile(r"^(?P<head>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?)(?:[.,](?P<frac>\d+))?"
                      r"(?P<off>Z|z|[+-]\d{2}(?::?\d{2})?)?$")


def load_zone(name: str | None):
    """The ZoneInfo a run's "timezone" names, else None (none given, not a string, or a zone this computer's
    time zone database doesn't know). Never changes os.environ["TZ"]."""
    if not isinstance(name, str) or not name or name != name.strip():
        return None
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name)
    except Exception:   # ZoneInfoNotFoundError, ValueError (a path-like name), OSError, a missing zoneinfo
        return None


def normalize_iso(text: str) -> str:
    """An ISO 8601 time as Python 3.9's datetime.fromisoformat reads it: "Z" as "+00:00", an offset "+HHMM" or
    "+HH" as "+HH:MM", and a fraction of a second as six digits (padded or cut). Anything else is returned
    stripped, for fromisoformat to accept or refuse."""
    s = str(text).strip()
    m = ISO_TIME.match(s)
    if not m:
        return s[:-1] + "+00:00" if s[-1:] in ("Z", "z") else s
    out = m.group("head")
    if m.group("frac"):
        out += "." + (m.group("frac") + "000000")[:6]
    off = m.group("off")
    if off:
        if off in ("Z", "z"):
            off = "+00:00"
        else:
            digits = off[1:].replace(":", "")
            off = off[0] + digits[:2] + ":" + (digits[2:4] or "00")
        out += off
    return out


def parse_iso(text: str):
    """An ISO time as a datetime (aware when it carries an offset), else None."""
    if not isinstance(text, str) or not text.strip():
        return None
    try:
        return datetime.fromisoformat(normalize_iso(text))
    except (ValueError, OverflowError):
        return None


def parse_iso_epoch(text: str, default_tz=None, anchor_epoch: float | None = None) -> float | None:
    """An ISO time as epoch seconds: its own offset always wins; a naive one is read in default_tz when given
    (with optional anchor_epoch for a repeated autumn hour), else in this computer's own zone. None when it
    can't be read."""
    moment = parse_iso(text)
    if moment is None:
        return None
    try:
        if moment.tzinfo is None and default_tz is not None:
            return float(resolve_wall_epoch(moment, default_tz, anchor_epoch, exact=True))
        return moment.timestamp()
    except (ValueError, OverflowError, OSError):   # a year this computer's clock can't hold
        return None


def _gap_start(dt_naive: datetime, tz) -> float | None:
    """The instant a spring-forward gap ends when dt_naive (a wall time) lies in it, else None: the wall time
    read with the offset before the change and after it disagree, and neither reads back as dt_naive."""
    early = dt_naive.replace(tzinfo=tz, fold=0).timestamp()
    late = dt_naive.replace(tzinfo=tz, fold=1).timestamp()
    if early == late:
        return None
    if datetime.fromtimestamp(early, tz).replace(tzinfo=None) == dt_naive.replace(fold=0):
        return None   # a repeated (fall-back) hour: both readings exist
    lo, hi = math.floor(min(early, late)), math.ceil(max(early, late))   # whole seconds: the search always ends
    off_lo = datetime.fromtimestamp(lo, tz).utcoffset()
    while hi - lo > 1:   # the instant the offset changes, to the second
        mid = (lo + hi) // 2
        if datetime.fromtimestamp(mid, tz).utcoffset() == off_lo:
            lo = mid
        else:
            hi = mid
    return hi


def resolve_wall_epoch(dt_naive: datetime, tz, anchor_epoch: float | None = None, exact: bool = False):
    """A wall time in tz as epoch seconds (an int; a float with exact). Its own fold picks which of a repeated
    (fall-back) hour's two instants it is; with anchor_epoch, a fold-0 reading before the anchor takes the
    later instant when that is not, so an end after its start never comes out earlier (no negative duration).
    A wall time in a spring-forward gap, which no clock showed, is the instant the gap ends, so the times
    around it stay in order. An aware datetime is its own instant."""
    if dt_naive.tzinfo is not None:
        at = dt_naive.timestamp()
        return at if exact else int(at)
    gap = _gap_start(dt_naive, tz)
    if gap is not None:
        at = float(gap)
    else:
        at = dt_naive.replace(tzinfo=tz).timestamp()
        if anchor_epoch is not None and dt_naive.fold == 0 and at < anchor_epoch:
            later = dt_naive.replace(tzinfo=tz, fold=1).timestamp()
            if later != at and later >= anchor_epoch:
                at = later
    return at if exact else int(at)


def wall_of(moment: datetime, tz=None):
    """An aware time as the naive wall clock of tz (this computer's own zone when None), its fold kept so a
    repeated hour's second pass still reads back as its own instant; a naive one as it is. None when the
    instant has no wall time there (a year past 9999 or before 1 once moved into tz: a malformed record)."""
    if moment.tzinfo is None:
        return moment
    try:
        return (moment.astimezone(tz) if tz is not None else moment.astimezone()).replace(tzinfo=None)
    except (ValueError, OverflowError, OSError):
        return None


def offset_changes(start_epoch: float, end_epoch: float, tz) -> list:
    """Each instant in [start_epoch, end_epoch] where tz's offset from UTC changes (daylight saving), to the
    second, with the offset after it in seconds: [(epoch, offset), ...], in order."""
    out = []
    try:
        offset = lambda at: datetime.fromtimestamp(at, tz).utcoffset().total_seconds()
        at, before = float(start_epoch), offset(start_epoch)
        while at < end_epoch:
            step = min(3600.0, end_epoch - at)
            after = offset(at + step)
            if after != before:
                lo, hi = math.floor(at), math.ceil(at + step)   # whole seconds: the search always ends
                while hi - lo > 1:
                    mid = (lo + hi) // 2
                    if offset(mid) == before:
                        lo = mid
                    else:
                        hi = mid
                out.append((hi, after))
                before = after
            at += step
    except (ValueError, OverflowError, OSError):
        pass
    return out


def format_epoch(epoch: float, fmt: str, tz=None) -> str:
    """Epoch seconds through strftime on tz's wall clock (this computer's own when None)."""
    return (datetime.fromtimestamp(epoch, tz) if tz is not None else datetime.fromtimestamp(epoch)).strftime(fmt)


def format_epoch_hhmm(epoch: float, tz=None) -> str:
    return format_epoch(epoch, "%H:%M", tz)


def format_epoch_iso(epoch: float, tz=None, timespec: str = "seconds") -> str:
    """Epoch seconds as ISO 8601 with tz's offset (this computer's own when None)."""
    moment = datetime.fromtimestamp(epoch, tz) if tz is not None else datetime.fromtimestamp(epoch).astimezone()
    return moment.isoformat(timespec=timespec)


def wall_to_epoch_resolver(tz_marks: list, run_tz=None):
    """A function reading a naive wall time as epoch seconds (an int), with an optional anchor_epoch. With the
    run's zone, that zone's rules (resolve_wall_epoch). Without it (a run from before 5.59.0), as run-charts
    always did: this computer's zone when its offsets match every mark (times.log's offset-aware times) or there
    are none, else the marks' own offsets (with a spring-forward change between two marks found on the hour)."""
    if run_tz is not None:
        def resolve_run_zone(dt_naive: datetime, anchor_epoch: float | None = None) -> int:
            return resolve_wall_epoch(dt_naive, run_tz, anchor_epoch)
        return resolve_run_zone

    sorted_marks = sorted(tz_marks, key=lambda m: m.timestamp())
    local_matches = all(m.astimezone().utcoffset() == m.utcoffset() for m in sorted_marks)

    if not sorted_marks or local_matches:
        def resolve_local(dt_naive: datetime, anchor_epoch: float | None = None) -> int:
            return int(dt_naive.astimezone().timestamp())
        return resolve_local

    # Pairs of (naive_wall_dt, tzinfo, utcoffset) in chronological UTC order from times.log.
    pts = [(m.replace(tzinfo=None), m.tzinfo, m.utcoffset()) for m in sorted_marks if m.tzinfo is not None and m.utcoffset() is not None]

    def resolve_from_marks(dt_naive: datetime, anchor_epoch: float | None = None) -> int:
        if not pts:
            return int(dt_naive.astimezone().timestamp())
        if dt_naive <= pts[0][0]:
            return int(dt_naive.replace(tzinfo=pts[0][1]).timestamp())
        if dt_naive >= pts[-1][0]:
            return int(dt_naive.replace(tzinfo=pts[-1][1]).timestamp())
        for (wa, tza, offa), (wb, tzb, offb) in zip(pts, pts[1:]):
            if wa <= dt_naive < wb:
                if offa == offb:
                    return int(dt_naive.replace(tzinfo=tza).timestamp())
                if offb > offa:
                    # Spring-forward transition of `delta`: check if a unique whole-hour transition falls between wa and wb.
                    delta = offb - offa
                    cand = wa.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
                    hours = []
                    while cand + delta <= wb:
                        hours.append(cand)
                        cand += timedelta(hours=1)
                    if len(hours) == 1:
                        tz_use = tzb if dt_naive >= hours[0] + delta else tza
                        return int(dt_naive.replace(tzinfo=tz_use).timestamp())
                return int(dt_naive.replace(tzinfo=tza).timestamp())
        # Fallback for fall-back wall overlap: latest mark whose wall <= dt_naive, else first.
        chosen = pts[0][1]
        for w, tz, _ in pts:
            if w <= dt_naive:
                chosen = tz
        return int(dt_naive.replace(tzinfo=chosen).timestamp())

    return resolve_from_marks
