from app.main import bp


@bp.route("/")
def landing():
    return "landing placeholder"
