"""Input checks, identical to the TypeScript SDK (see packages/contract-cases.json).

Only inputs the API documents as invalid, or that cannot mean anything, are
rejected. Each would otherwise waste a call or, worse, return a confident
result for the wrong input.
"""

import datetime
import functools
import math
import numbers
import re
import zoneinfo
from typing import Any, Callable, Dict, FrozenSet, NoReturn

from .errors import NuminosValidationError


def _fail(field: str, message: str) -> NoReturn:
    raise NuminosValidationError(field, message)


def _text(limit: int) -> Callable[[str, Any], Any]:
    def check(field: str, value: Any) -> Any:
        if not isinstance(value, str):
            _fail(field, "must be a string")
        if not value.strip():
            _fail(field, "must not be empty")
        if len(value) > limit:
            _fail(field, f"must be at most {limit} characters")
        if any("\ud800" <= c <= "\udfff" for c in value):
            _fail(field, "contains a broken Unicode character (unpaired surrogate)")
        return value
    return check


def _range(low: float, high: float, whole: bool = False) -> Callable[[str, Any], Any]:
    def check(field: str, value: Any) -> Any:
        if isinstance(value, bool) or not isinstance(value, numbers.Real):
            _fail(field, "must be a number")
        if not isinstance(value, numbers.Integral):
            value = float(value)  # also turns NumPy numbers into plain ones
            if not math.isfinite(value):
                _fail(field, "must be a finite number")
            if whole and not value.is_integer():
                _fail(field, "must be a whole number")
        if not low <= value <= high:
            _fail(field, f"must be between {low:.15g} and {high:.15g}")
        return int(value) if whole or isinstance(value, numbers.Integral) else value
    return check


def _one_of(*allowed: str) -> Callable[[str, Any], Any]:
    def check(field: str, value: Any) -> Any:
        if value not in allowed:
            _fail(field, f"must be one of {', '.join(allowed)}")
        return value
    return check


def _matches(pattern: str, message: str) -> Callable[[str, Any], Any]:
    compiled = re.compile(pattern)

    def check(field: str, value: Any) -> Any:
        # fullmatch, because `$` would let a trailing newline through.
        if not isinstance(value, str) or not compiled.fullmatch(value):
            _fail(field, message)
        return value
    return check


_date_format = _matches(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", "must be a string in YYYY-MM-DD format")


def _date(field: str, value: Any) -> Any:
    _date_format(field, value)
    try:
        datetime.date(int(value[:4]), int(value[5:7]), int(value[8:]))
    except ValueError:
        _fail(field, "is not a real date in the Gregorian calendar")
    return value


@functools.lru_cache(maxsize=None)
def _known_timezones() -> FrozenSet[str]:
    """Empty where Python has no time zone data, which is normal on Windows."""
    return frozenset(name.casefold() for name in zoneinfo.available_timezones())


_timezone_format = _matches(r"[A-Za-z][A-Za-z0-9_+\-/]*",
                            "must be an IANA name such as America/New_York, not an offset")


def _timezone(field: str, value: Any) -> Any:
    _timezone_format(field, value)
    known = _known_timezones()
    if known and value.casefold() not in known:
        _fail(field, "is not a known IANA time zone")
    return value


_CHECKS: Dict[str, Callable[[str, Any], Any]] = {
    "birth_date": _date,
    "birth_time": _matches(r"([01][0-9]|2[0-3]):[0-5][0-9](:[0-5][0-9])?",
                           "must be a string in 24-hour HH:MM or HH:MM:SS format"),
    "birth_latitude": _range(-90, 90),
    "birth_longitude": _range(-180, 180),
    "birth_timezone": _timezone,
    "ayanamsa_name": _one_of("lahiri", "raman", "krishnamurti"),
    "house_system": _one_of("whole_sign", "placidus"),
    "node_type": _one_of("mean", "true"),
    "full_name": _text(500),
    "text": _text(2000),
    "number": _range(-1e15, 1e15, whole=True),
    "target_year": _range(1, 9999, whole=True),
}
_OPTIONAL = {"target_year", "ayanamsa_name", "house_system", "node_type"}


def camel(name: str) -> str:
    return re.sub(r"_(\w)", lambda m: m[1].upper(), name)


def check_params(**given: Any) -> Dict[str, Any]:
    """Validate arguments and return them under the names the API uses."""
    params = {}
    for name, value in given.items():
        if value is not None:
            params[camel(name)] = _CHECKS[name](name, value)
        elif name not in _OPTIONAL:
            _fail(name, "is required")
    return params
