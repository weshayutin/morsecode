from app.placement import bp


@bp.route("/")
def index():
    return "placement placeholder"
