from app.exercises import bp


@bp.route("/")
def index():
    return "exercises placeholder"
