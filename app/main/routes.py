from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from app.main import bp
from app.models import UserProgress
from app.exercises.morse_data import get_all_lessons_up_to_level


@bp.route("/")
def landing():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("main/landing.html")


@bp.route("/dashboard")
@login_required
def dashboard():
    if not current_user.placement_completed:
        return redirect(url_for("placement.start"))

    lessons = get_all_lessons_up_to_level(current_user.skill_level)
    progress_records = UserProgress.query.filter_by(user_id=current_user.id).all()

    lesson_progress = {}
    for lesson in lessons:
        completed = [
            p for p in progress_records if p.lesson_id == lesson["id"]
        ]
        lesson_progress[lesson["id"]] = {
            "name": lesson["name"],
            "level": lesson["level"],
            "attempts": len(completed),
            "best_score": max((p.score for p in completed), default=0),
        }

    return render_template(
        "main/dashboard.html",
        lessons=lessons,
        lesson_progress=lesson_progress,
    )
