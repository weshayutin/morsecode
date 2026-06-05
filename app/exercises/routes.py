from app.exercises import bp


@bp.route("/lessons")
def lessons():
    return "lessons placeholder"


@bp.route("/reference")
def reference():
    return "reference placeholder"


@bp.route("/flashcard/<lesson_id>")
def flashcard(lesson_id):
    return f"flashcard {lesson_id} placeholder"


@bp.route("/multiple_choice/<lesson_id>")
def multiple_choice(lesson_id):
    return f"multiple_choice {lesson_id} placeholder"
