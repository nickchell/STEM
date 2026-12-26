"""Service helpers for TimetableSlot and Commitment CRUD operations."""

from stem.extensions import db
from stem.models.timetable import Commitment, TimetableSlot


class TimetableError(Exception):
    """Domain validation error that routes can attach to a form field or flash."""

    def __init__(self, message, field=None):
        super().__init__(message)
        self.message = message
        self.field = field


def _validate_time_range(start_time, end_time):
    if start_time and end_time and end_time <= start_time:
        raise TimetableError("End time must be after start time.", field="end_time")


def _validate_commitment_schedule(is_recurring, day_of_week, specific_date):
    if is_recurring:
        if day_of_week is None or not (0 <= day_of_week <= 6):
            raise TimetableError(
                "Recurring commitments require a day of week (0=Mon .. 6=Sun).",
                field="day_of_week",
            )
    else:
        if specific_date is None:
            raise TimetableError(
                "One-off commitments require a specific date.",
                field="specific_date",
            )


# ---------------------------------------------------------------------------
# TimetableSlot helpers
# ---------------------------------------------------------------------------

def get_user_slots(user_id):
    """Return all timetable slots owned by user_id."""
    return (
        TimetableSlot.query.filter_by(user_id=user_id)
        .order_by(TimetableSlot.day_of_week, TimetableSlot.start_time)
        .all()
    )


def get_slot(slot_id, user_id):
    """Return a single slot if owned by user_id, else None."""
    return TimetableSlot.query.filter_by(id=slot_id, user_id=user_id).first()


def create_slot(user_id, **kwargs):
    """Create and persist a new timetable slot owned by user_id."""
    _validate_time_range(kwargs.get("start_time"), kwargs.get("end_time"))
    slot = TimetableSlot(user_id=user_id, **kwargs)
    db.session.add(slot)
    db.session.commit()
    return slot


def update_slot(slot_id, user_id, **kwargs):
    """Update an owned timetable slot; return None if not found/owned."""
    slot = get_slot(slot_id, user_id)
    if slot is None:
        return None

    start_time = kwargs.get("start_time", slot.start_time)
    end_time = kwargs.get("end_time", slot.end_time)
    _validate_time_range(start_time, end_time)

    for key, value in kwargs.items():
        if hasattr(slot, key):
            setattr(slot, key, value)
    db.session.commit()
    return slot


def delete_slot(slot_id, user_id):
    """Delete an owned timetable slot; return True if deleted, else False."""
    slot = get_slot(slot_id, user_id)
    if slot is None:
        return False
    db.session.delete(slot)
    db.session.commit()
    return True


# ---------------------------------------------------------------------------
# Commitment helpers
# ---------------------------------------------------------------------------

def get_user_commitments(user_id):
    """Return all commitments owned by user_id."""
    return (
        Commitment.query.filter_by(user_id=user_id)
        .order_by(
            Commitment.is_recurring.desc(),
            Commitment.day_of_week,
            Commitment.specific_date,
            Commitment.start_time,
        )
        .all()
    )


def get_commitment(commitment_id, user_id):
    """Return a single commitment if owned by user_id, else None."""
    return Commitment.query.filter_by(id=commitment_id, user_id=user_id).first()


def create_commitment(user_id, **kwargs):
    """Create and persist a new commitment owned by user_id."""
    _validate_time_range(kwargs.get("start_time"), kwargs.get("end_time"))
    _validate_commitment_schedule(
        bool(kwargs.get("is_recurring", False)),
        kwargs.get("day_of_week"),
        kwargs.get("specific_date"),
    )
    commitment = Commitment(user_id=user_id, **kwargs)
    db.session.add(commitment)
    db.session.commit()
    return commitment


def update_commitment(commitment_id, user_id, **kwargs):
    """Update an owned commitment; return None if not found/owned."""
    commitment = get_commitment(commitment_id, user_id)
    if commitment is None:
        return None

    start_time = kwargs.get("start_time", commitment.start_time)
    end_time = kwargs.get("end_time", commitment.end_time)
    _validate_time_range(start_time, end_time)

    is_recurring = bool(kwargs.get("is_recurring", commitment.is_recurring))
    day_of_week = kwargs.get("day_of_week", commitment.day_of_week)
    specific_date = kwargs.get("specific_date", commitment.specific_date)
    _validate_commitment_schedule(is_recurring, day_of_week, specific_date)

    for key, value in kwargs.items():
        if hasattr(commitment, key):
            setattr(commitment, key, value)
    db.session.commit()
    return commitment


def delete_commitment(commitment_id, user_id):
    """Delete an owned commitment; return True if deleted, else False."""
    commitment = get_commitment(commitment_id, user_id)
    if commitment is None:
        return False
    db.session.delete(commitment)
    db.session.commit()
    return True