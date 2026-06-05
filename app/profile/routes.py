from app.profile import bp


@bp.route("/")
def index():
    return "profile placeholder"
