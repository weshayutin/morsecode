from app.main import bp


@bp.route("/")
def landing():
    return "landing placeholder"


@bp.route("/dashboard")
def dashboard():
    return "dashboard placeholder"
