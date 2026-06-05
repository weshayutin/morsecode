from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.profile import bp
from app.extensions import db
from app.models import UserProgress

AVAILABLE_AVATARS = [
    "fox.svg", "owl.svg", "cat.svg", "dog.svg", "bear.svg",
    "robot.svg", "astronaut.svg", "ninja.svg", "wizard.svg",
    "dragon.svg", "penguin.svg", "unicorn.svg", "panda.svg",
    "rocket.svg", "star.svg",
]


@bp.route("/")
@login_required
def index():
    recent_progress = (
        UserProgress.query
        .filter_by(user_id=current_user.id)
        .order_by(UserProgress.completed_at.desc())
        .limit(10)
        .all()
    )
    return render_template(
        "profile/profile.html",
        avatars=AVAILABLE_AVATARS,
        recent_progress=recent_progress,
    )


@bp.route("/avatar", methods=["POST"])
@login_required
def change_avatar():
    avatar_id = request.form.get("avatar_id", "")
    if avatar_id in AVAILABLE_AVATARS:
        current_user.avatar_id = avatar_id
        db.session.commit()
        flash("Avatar updated!", "success")
    else:
        flash("Invalid avatar selection.", "error")
    return redirect(url_for("profile.index"))


@bp.route("/retake-placement", methods=["POST"])
@login_required
def retake_placement():
    current_user.placement_completed = False
    db.session.commit()
    flash("Placement test reset. Take it again to update your level.", "info")
    return redirect(url_for("placement.start"))
