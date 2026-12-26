"""HTTP handlers for timetable slots and commitments."""

from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from stem.blueprints.timetable import timetable_bp
from stem.blueprints.timetable.forms import CommitmentForm, TimetableSlotForm
from stem.models.course import Course
from stem.services.timetable_service import (
    TimetableError,
    create_commitment,
    create_slot,
    delete_commitment,
    delete_slot,
    get_commitment,
    get_slot,
    get_user_commitments,
    get_user_slots,
    update_commitment,
    update_slot,
)

DAY_NAMES = {
    0: "Monday",
    1: "Tuesday",
    2: "Wednesday",
    3: "Thursday",
    4: "Friday",
    5: "Saturday",
    6: "Sunday",
}


def _user_courses():
    return (
        Course.query.filter_by(user_id=current_user.id)
        .order_by(Course.course_code)
        .all()
    )


def _populate_slot_form_courses(form, courses):
    form.course_id.choices = [("", "-- No Course --")] + [
        (c.id, f"{c.course_code} - {c.course_name}") for c in courses
    ]


def _apply_timetable_error(form, exc):
    field = getattr(form, exc.field, None) if exc.field else None
    if field is not None:
        field.errors.append(exc.message)
    else:
        flash(exc.message, "danger")


def _validate_owned_course(course_id, form):
    if course_id is None:
        return True
    owned = Course.query.filter_by(id=course_id, user_id=current_user.id).first()
    if owned is None:
        form.course_id.errors.append("Selected course not found or you do not own it.")
        return False
    return True


@timetable_bp.route("/timetable", methods=["GET"])
@login_required
def index():
    """Show the current user's weekly timetable slots and commitments."""
    slots = get_user_slots(current_user.id)
    commitments = get_user_commitments(current_user.id)
    courses = _user_courses()
    return render_template(
        "timetable/index.html",
        slots=slots,
        commitments=commitments,
        courses=courses,
        day_names=DAY_NAMES,
    )


# ---------------------------------------------------------------------------
# TimetableSlot routes
# ---------------------------------------------------------------------------

@timetable_bp.route("/timetable/slots/new", methods=["GET", "POST"])
@login_required
def new_slot():
    """Create a timetable slot for the current user."""
    courses = _user_courses()
    form = TimetableSlotForm()
    _populate_slot_form_courses(form, courses)

    if form.validate_on_submit():
        if _validate_owned_course(form.course_id.data, form):
            try:
                create_slot(
                    current_user.id,
                    title=form.title.data.strip(),
                    course_id=form.course_id.data,
                    day_of_week=form.day_of_week.data,
                    start_time=form.start_time.data,
                    end_time=form.end_time.data,
                    slot_type=form.slot_type.data,
                    is_locked=form.is_locked.data,
                )
            except TimetableError as exc:
                _apply_timetable_error(form, exc)
            else:
                flash("Timetable slot created.", "success")
                return redirect(url_for("timetable.index"))

    return render_template(
        "timetable/slot_form.html",
        form=form,
        courses=courses,
        slot=None,
    )


@timetable_bp.route("/timetable/slots/<int:slot_id>/edit", methods=["GET", "POST"])
@login_required
def edit_slot(slot_id):
    """Edit an owned timetable slot."""
    slot = get_slot(slot_id, current_user.id)
    if slot is None:
        flash("Timetable slot not found or you do not own it.", "danger")
        return redirect(url_for("timetable.index"))

    courses = _user_courses()
    form = TimetableSlotForm(obj=slot)
    _populate_slot_form_courses(form, courses)

    if form.validate_on_submit():
        if _validate_owned_course(form.course_id.data, form):
            try:
                updated = update_slot(
                    slot_id,
                    current_user.id,
                    title=form.title.data.strip(),
                    course_id=form.course_id.data,
                    day_of_week=form.day_of_week.data,
                    start_time=form.start_time.data,
                    end_time=form.end_time.data,
                    slot_type=form.slot_type.data,
                    is_locked=form.is_locked.data,
                )
            except TimetableError as exc:
                _apply_timetable_error(form, exc)
            else:
                if updated is None:
                    flash("Timetable slot not found or you do not own it.", "danger")
                    return redirect(url_for("timetable.index"))
                flash("Timetable slot updated.", "success")
                return redirect(url_for("timetable.index"))

    return render_template(
        "timetable/slot_form.html",
        form=form,
        courses=courses,
        slot=slot,
    )


@timetable_bp.route("/timetable/slots/<int:slot_id>/delete", methods=["POST"])
@login_required
def delete_slot_route(slot_id):
    """Delete an owned timetable slot."""
    if delete_slot(slot_id, current_user.id):
        flash("Timetable slot deleted.", "info")
    else:
        flash("Timetable slot not found or you do not own it.", "danger")
    return redirect(url_for("timetable.index"))


# ---------------------------------------------------------------------------
# Commitment routes
# ---------------------------------------------------------------------------

@timetable_bp.route("/timetable/commitments/new", methods=["GET", "POST"])
@login_required
def new_commitment():
    """Create a recurring or one-off commitment for the current user."""
    form = CommitmentForm()

    if form.validate_on_submit():
        try:
            create_commitment(
                current_user.id,
                title=form.title.data.strip(),
                category=form.category.data,
                is_recurring=form.is_recurring.data,
                day_of_week=form.day_of_week.data,
                specific_date=form.specific_date.data,
                start_time=form.start_time.data,
                end_time=form.end_time.data,
                flexibility=form.flexibility.data,
            )
        except TimetableError as exc:
            _apply_timetable_error(form, exc)
        else:
            flash("Commitment created.", "success")
            return redirect(url_for("timetable.index"))

    return render_template(
        "timetable/commitment_form.html",
        form=form,
        commitment=None,
    )


@timetable_bp.route(
    "/timetable/commitments/<int:commitment_id>/edit",
    methods=["GET", "POST"],
)
@login_required
def edit_commitment(commitment_id):
    """Edit an owned commitment."""
    commitment = get_commitment(commitment_id, current_user.id)
    if commitment is None:
        flash("Commitment not found or you do not own it.", "danger")
        return redirect(url_for("timetable.index"))

    form = CommitmentForm(obj=commitment)

    if form.validate_on_submit():
        try:
            updated = update_commitment(
                commitment_id,
                current_user.id,
                title=form.title.data.strip(),
                category=form.category.data,
                is_recurring=form.is_recurring.data,
                day_of_week=form.day_of_week.data,
                specific_date=form.specific_date.data,
                start_time=form.start_time.data,
                end_time=form.end_time.data,
                flexibility=form.flexibility.data,
            )
        except TimetableError as exc:
            _apply_timetable_error(form, exc)
        else:
            if updated is None:
                flash("Commitment not found or you do not own it.", "danger")
                return redirect(url_for("timetable.index"))
            flash("Commitment updated.", "success")
            return redirect(url_for("timetable.index"))

    return render_template(
        "timetable/commitment_form.html",
        form=form,
        commitment=commitment,
    )


@timetable_bp.route(
    "/timetable/commitments/<int:commitment_id>/delete",
    methods=["POST"],
)
@login_required
def delete_commitment_route(commitment_id):
    """Delete an owned commitment."""
    if delete_commitment(commitment_id, current_user.id):
        flash("Commitment deleted.", "info")
    else:
        flash("Commitment not found or you do not own it.", "danger")
    return redirect(url_for("timetable.index"))