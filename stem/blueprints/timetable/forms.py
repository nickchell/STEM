"""WTForms for TimetableSlot and Commitment creation and editing."""

from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    Field,
    SelectField,
    StringField,
    SubmitField,
    TimeField,
)
from wtforms.validators import DataRequired, Length, Optional
from wtforms.widgets import TextInput

DAYS_OF_WEEK = [
    (0, "Monday"),
    (1, "Tuesday"),
    (2, "Wednesday"),
    (3, "Thursday"),
    (4, "Friday"),
    (5, "Saturday"),
    (6, "Sunday"),
]

SLOT_TYPES = [
    ("lecture", "Lecture"),
    ("lab", "Lab / Practical"),
    ("tutorial", "Tutorial"),
    ("study", "Personal Study"),
    ("other", "Other"),
]

COMMITMENT_CATEGORIES = [
    ("work", "Work"),
    ("club", "Club / Society"),
    ("sport", "Sport / Fitness"),
    ("personal", "Personal"),
    ("other", "Other"),
]

FLEXIBILITY_CHOICES = [
    ("fixed", "Fixed (Cannot move)"),
    ("flexible", "Flexible (Can move)"),
]


class EATDateField(Field):
    """Accepts DD/MM/YYYY (and YYYY-MM-DD fallback) and stores a datetime.date."""

    widget = TextInput()

    def _value(self):
        if self.raw_data:
            return self.raw_data[0]
        if self.data:
            return self.data.strftime("%d/%m/%Y")
        return ""

    def process_formdata(self, valuelist):
        if not valuelist:
            self.data = None
            return
        raw = valuelist[0].strip()
        if not raw:
            self.data = None
            return
        for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                self.data = datetime.strptime(raw, fmt).date()
                return
            except ValueError:
                continue
        self.data = None
        raise ValueError("Enter a valid date in DD/MM/YYYY format.")


class TimetableSlotForm(FlaskForm):
    """Form for creating or editing a recurring weekly timetable slot."""

    title = StringField(
        "Title",
        validators=[DataRequired(), Length(max=120)],
    )
    course_id = SelectField(
        "Course (Optional)",
        coerce=lambda x: int(x) if x else None,
        validators=[Optional()],
    )
    day_of_week = SelectField(
        "Day of Week",
        choices=DAYS_OF_WEEK,
        coerce=int,
        validators=[DataRequired()],
    )
    start_time = TimeField(
        "Start Time (EAT)",
        format="%H:%M",
        validators=[DataRequired()],
    )
    end_time = TimeField(
        "End Time (EAT)",
        format="%H:%M",
        validators=[DataRequired()],
    )
    slot_type = SelectField(
        "Slot Type",
        choices=SLOT_TYPES,
        default="lecture",
        validators=[DataRequired()],
    )
    is_locked = BooleanField("Locked (Fixed class time)", default=True)
    submit = SubmitField("Save Slot")


class CommitmentForm(FlaskForm):
    """Form for creating or editing a recurring or one-off commitment."""

    title = StringField(
        "Title",
        validators=[DataRequired(), Length(max=140)],
    )
    category = SelectField(
        "Category",
        choices=COMMITMENT_CATEGORIES,
        default="other",
        validators=[DataRequired()],
    )
    is_recurring = BooleanField("Repeats every week", default=False)
    day_of_week = SelectField(
        "Day of Week (if recurring)",
        choices=[("", "-- Select Day --")] + DAYS_OF_WEEK,
        coerce=lambda x: int(x) if x != "" and x is not None else None,
        validators=[Optional()],
    )
    specific_date = EATDateField(
        "Specific Date (DD/MM/YYYY, if one-off)",
        validators=[Optional()],
    )
    start_time = TimeField(
        "Start Time (EAT)",
        format="%H:%M",
        validators=[DataRequired()],
    )
    end_time = TimeField(
        "End Time (EAT)",
        format="%H:%M",
        validators=[DataRequired()],
    )
    flexibility = SelectField(
        "Flexibility",
        choices=FLEXIBILITY_CHOICES,
        default="fixed",
        validators=[DataRequired()],
    )
    submit = SubmitField("Save Commitment")