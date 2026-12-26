from flask import Blueprint

timetable_bp = Blueprint("timetable", __name__)

from stem.blueprints.timetable import routes  # noqa: E402, F401