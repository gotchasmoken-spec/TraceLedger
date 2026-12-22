
"""Strict SHA-256 event ledger for TraceLedger v0.2.1."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import re
from typing import Any

GENESIS_HASH = "0" * 64
HASH_RE = re.compile(r"^[0-9a-f]{64}$")
REQUIRED_EVENT_FIELDS = (
    "index", "timestamp", "event_type",
    "prev_hash", "payload", "event_hash"
)


def canonical_json(value: Any) -> str:
    """Canonical JSON used by event and metadata commitments."""
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def sha256_json(value: Any) -> str:
    return hashlib.sha256(
        canonical_json(value).encode("utf-8")
    ).hexdigest()


def validate_timestamp(value: Any) -> bool:
    """Require timezone-aware ISO-8601 with a valid UTC offset."""
    if not isinstance(value, str) or not value or len(value) > 64:
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return (
        parsed.tzinfo is not None
        and parsed.utcoffset() is not None
        and 1970 <= parsed.year <= 9999
    )


def compute_event_hash(event: dict[str, Any]) -> str:
    body = {
        key: value
        for key, value in event.items()
        if key != "event_hash"
    }
    return sha256_json(body)


@dataclass
class EventLedger:
    events: list[dict[str, Any]] = field(default_factory=list)

    def append(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        timestamp: str | None = None,
    ) -> dict[str, Any]:
        if not isinstance(event_type, str) or not event_type.strip():
            raise TypeError("event_type must be a non-empty string")
        if not isinstance(payload, dict):
            raise TypeError("payload must be a dictionary")

        stamp = (
            datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            if timestamp is None
            else timestamp
        )

        if not validate_timestamp(stamp):
            raise ValueError(
                "timestamp must be timezone-aware ISO-8601"
            )

        # Validate JSON compatibility before mutating the ledger.
        canonical_json(payload)

        previous = (
            self.events[-1]["event_hash"]
            if self.events
            else GENESIS_HASH
        )

        event = {
            "index": len(self.events),
            "timestamp": stamp,
            "event_type": event_type,
            "prev_hash": previous,
            "payload": json.loads(canonical_json(payload)),
        }

        event["event_hash"] = compute_event_hash(event)
        self.events.append(event)

        return json.loads(canonical_json(event))

    def verify(self) -> dict[str, Any]:
        return verify_event_sequence(self.events)


def verify_event_sequence(events: Any) -> dict[str, Any]:
    errors: list[str] = []

    if not isinstance(events, list) or not events:
        return {
            "status": "FAILED",
            "event_count": 0,
            "head_hash": None,
            "errors": ["events must be a non-empty list."],
        }

    previous = GENESIS_HASH
    previous_time: datetime | None = None

    for position, event in enumerate(events):
        if not isinstance(event, dict):
            errors.append(f"Event {position} must be an object.")
            continue

        missing = [
            key for key in REQUIRED_EVENT_FIELDS
            if key not in event
        ]
        extra = [
            key for key in event
            if key not in REQUIRED_EVENT_FIELDS
        ]

        if missing:
            errors.append(
                f"Event {position} missing fields: {missing}."
            )
            continue

        if extra:
            errors.append(
                f"Event {position} has unexpected fields: {extra}."
            )

        if type(event["index"]) is not int or event["index"] != position:
            errors.append(f"Index mismatch at position {position}.")

        if not validate_timestamp(event["timestamp"]):
            errors.append(
                f"Invalid timezone-aware ISO-8601 timestamp "
                f"at event {position}."
            )
        else:
            parsed = datetime.fromisoformat(
                event["timestamp"].replace("Z", "+00:00")
            )
            if previous_time is not None and parsed < previous_time:
                errors.append(
                    f"Timestamp regression at event {position}."
                )
            previous_time = parsed

        if (
            not isinstance(event["event_type"], str)
            or not event["event_type"].strip()
        ):
            errors.append(f"Invalid event_type at event {position}.")

        if not isinstance(event["payload"], dict):
            errors.append(
                f"Payload must be an object at event {position}."
            )

        if event["prev_hash"] != previous:
            errors.append(
                f"Broken prev_hash link at event {position}."
            )

        stored_hash = event["event_hash"]

        if (
            not isinstance(stored_hash, str)
            or not HASH_RE.fullmatch(stored_hash)
        ):
            errors.append(
                f"Invalid event_hash format at event {position}."
            )
            previous = (
                stored_hash if isinstance(stored_hash, str) else ""
            )
            continue

        try:
            actual_hash = compute_event_hash(event)
        except (TypeError, ValueError, OverflowError):
            errors.append(
                f"Event {position} is not canonical-JSON serializable."
            )
            previous = stored_hash
            continue

        if actual_hash != stored_hash:
            errors.append(f"Hash mismatch at event {position}.")

        previous = stored_hash

    return {
        "status": "VERIFIED" if not errors else "FAILED",
        "event_count": len(events),
        "head_hash": (
            events[-1].get("event_hash")
            if isinstance(events[-1], dict)
            else None
        ),
        "errors": errors,
    }
