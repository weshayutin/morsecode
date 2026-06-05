from app.exercises import bp


@bp.route("/lessons")
def lessons():
    return "lessons placeholder"


@bp.route("/reference")
def reference():
    return "reference placeholder"
