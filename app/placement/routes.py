from flask_login import login_required
from app.placement import bp


@bp.route("/")
@login_required
def start():
    return "placement test placeholder"
