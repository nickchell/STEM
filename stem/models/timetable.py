from datetime import datetime
from zoneinfo import ZoneInfo
from stem.extensions import db

EAT = ZoneInfo("Africa/Nairobi")


class TimetableSlot(db.Model):
    __tablename__ = "timetable_slots"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=True)
    title = db.Column(db.String(120), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)  # 0 = Monday .. 6 = Sunday
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    slot_type = db.Column(db.String(20), nullable=False, default="lecture")
    is_locked = db.Column(db.Boolean, default=True, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "course_id": self.course_id,
            "day_of_week": self.day_of_week,
            "start_time": self.start_time.strftime("%H:%M"),
            "end_time": self.end_time.strftime("%H:%M"),
            "slot_type": self.slot_type,
            "is_locked": self.is_locked,
            "category_style": "coursework",
        }


class Commitment(db.Model):
    __tablename__ = "commitments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(140), nullable=False)
    category = db.Column(db.String(30), nullable=False, default="other")
    is_recurring = db.Column(db.Boolean, default=False, nullable=False)
    day_of_week = db.Column(db.Integer, nullable=True)
    specific_date = db.Column(db.Date, nullable=True)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    flexibility = db.Column(db.String(20), nullable=False, default="fixed")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(EAT), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "is_recurring": self.is_recurring,
            "day_of_week": self.day_of_week,
            "specific_date": self.specific_date.strftime("%d-%m-%Y") if self.specific_date else None,
            "start_time": self.start_time.strftime("%H:%M"),
            "end_time": self.end_time.strftime("%H:%M"),
            "flexibility": self.flexibility,
            "category_style": "commitment",
        }