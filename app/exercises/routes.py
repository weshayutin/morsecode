import random
from flask import render_template, redirect, url_for, session, request, flash
from flask_login import login_required, current_user
from app.exercises import bp
from app.extensions import db
from app.models import UserProgress
from app.exercises.morse_data import (
    MORSE_CODE, REVERSE_MORSE, get_lesson, get_all_lessons_up_to_level,
    encode_to_morse, decode_from_morse,
)

XP_VALUES = {
    "flashcard": 5,
    "multiple_choice": 10,
    "fill_blank": 15,
    "translate": 20,
    "decode": 20,
}
LESSON_COMPLETE_BONUS = 50
QUESTIONS_PER_SET = 10


def _record_progress(lesson_id, exercise_type, score, max_score):
    progress = UserProgress(
        user_id=current_user.id,
        lesson_id=lesson_id,
        exercise_type=exercise_type,
        score=score,
        max_score=max_score,
    )
    db.session.add(progress)
    db.session.commit()


@bp.route("/lessons")
@login_required
def lessons():
    all_lessons = get_all_lessons_up_to_level(current_user.skill_level)
    return render_template("exercises/lessons.html", lessons=all_lessons)


@bp.route("/flashcard/<lesson_id>")
@login_required
def flashcard(lesson_id):
    lesson = get_lesson(lesson_id)
    if not lesson:
        flash("Lesson not found.", "error")
        return redirect(url_for("exercises.lessons"))
    cards = []
    for ch in lesson["characters"]:
        cards.append({"character": ch, "morse": MORSE_CODE[ch]})
    random.shuffle(cards)
    cards = cards[:QUESTIONS_PER_SET]

    current_user.add_xp(XP_VALUES["flashcard"] * len(cards))
    current_user.update_streak()
    db.session.commit()

    return render_template(
        "exercises/flashcard.html",
        lesson=lesson,
        cards=cards,
    )


@bp.route("/multiple_choice/<lesson_id>", methods=["GET", "POST"])
@login_required
def multiple_choice(lesson_id):
    lesson = get_lesson(lesson_id)
    if not lesson:
        flash("Lesson not found.", "error")
        return redirect(url_for("exercises.lessons"))

    if request.method == "GET":
        questions = []
        chars = lesson["characters"]
        sample = random.sample(chars, min(QUESTIONS_PER_SET, len(chars)))
        for correct_char in sample:
            morse = MORSE_CODE[correct_char]
            distractors = random.sample(
                [c for c in chars if c != correct_char],
                min(3, len(chars) - 1),
            )
            options = [correct_char] + distractors
            random.shuffle(options)
            questions.append({
                "morse": morse,
                "correct": correct_char,
                "options": options,
            })
        session["mc_questions"] = questions
        session["mc_index"] = 0
        session["mc_score"] = 0
        session["mc_lesson_id"] = lesson_id

        return render_template(
            "exercises/multiple_choice.html",
            lesson=lesson,
            question=questions[0],
            index=0,
            total=len(questions),
            score=0,
        )

    questions = session.get("mc_questions", [])
    index = session.get("mc_index", 0)
    score = session.get("mc_score", 0)

    if index >= len(questions):
        return redirect(url_for("exercises.results_page"))

    user_answer = request.form.get("answer", "").strip().upper()
    is_correct = user_answer == questions[index]["correct"]
    if is_correct:
        score += 1
        current_user.add_xp(XP_VALUES["multiple_choice"])

    session["mc_score"] = score
    session["mc_index"] = index + 1

    if index + 1 >= len(questions):
        current_user.update_streak()
        if score == len(questions):
            current_user.add_xp(LESSON_COMPLETE_BONUS)
        db.session.commit()
        _record_progress(lesson_id, "multiple_choice", score, len(questions))
        session["last_results"] = {
            "score": score, "total": len(questions),
            "xp": score * XP_VALUES["multiple_choice"],
            "exercise_type": "Multiple Choice",
            "lesson_id": lesson_id,
        }
        return redirect(url_for("exercises.results_page"))

    return render_template(
        "exercises/multiple_choice.html",
        lesson=lesson,
        question=questions[index + 1],
        index=index + 1,
        total=len(questions),
        score=score,
        last_correct=is_correct,
        last_answer=user_answer,
        correct_answer=questions[index]["correct"],
    )


@bp.route("/fill_blank/<lesson_id>", methods=["GET", "POST"])
@login_required
def fill_blank(lesson_id):
    lesson = get_lesson(lesson_id)
    if not lesson:
        flash("Lesson not found.", "error")
        return redirect(url_for("exercises.lessons"))

    if request.method == "GET":
        words = lesson.get("words", None)
        if not words:
            chars = lesson["characters"]
            words = []
            for _ in range(QUESTIONS_PER_SET):
                length = random.randint(2, min(4, len(chars)))
                words.append("".join(random.sample(chars, length)))

        questions = []
        for word in words[:QUESTIONS_PER_SET]:
            blank_idx = random.randint(0, len(word) - 1)
            blank_letter = word[blank_idx]
            display = list(word)
            display[blank_idx] = f"[{MORSE_CODE[blank_letter]}]"
            questions.append({
                "word": word,
                "display": " ".join(display),
                "blank_letter": blank_letter,
                "blank_morse": MORSE_CODE[blank_letter],
            })

        session["fb_questions"] = questions
        session["fb_index"] = 0
        session["fb_score"] = 0
        session["fb_lesson_id"] = lesson_id

        return render_template(
            "exercises/fill_blank.html",
            lesson=lesson,
            question=questions[0],
            index=0,
            total=len(questions),
            score=0,
        )

    questions = session.get("fb_questions", [])
    index = session.get("fb_index", 0)
    score = session.get("fb_score", 0)

    if index >= len(questions):
        return redirect(url_for("exercises.results_page"))

    user_answer = request.form.get("answer", "").strip().upper()
    is_correct = user_answer == questions[index]["blank_letter"]
    if is_correct:
        score += 1
        current_user.add_xp(XP_VALUES["fill_blank"])

    session["fb_score"] = score
    session["fb_index"] = index + 1

    if index + 1 >= len(questions):
        current_user.update_streak()
        db.session.commit()
        _record_progress(lesson_id, "fill_blank", score, len(questions))
        session["last_results"] = {
            "score": score, "total": len(questions),
            "xp": score * XP_VALUES["fill_blank"],
            "exercise_type": "Fill in the Blank",
            "lesson_id": lesson_id,
        }
        return redirect(url_for("exercises.results_page"))

    return render_template(
        "exercises/fill_blank.html",
        lesson=lesson,
        question=questions[index + 1],
        index=index + 1,
        total=len(questions),
        score=score,
        last_correct=is_correct,
    )


@bp.route("/translate/<lesson_id>", methods=["GET", "POST"])
@login_required
def translate(lesson_id):
    lesson = get_lesson(lesson_id)
    if not lesson:
        flash("Lesson not found.", "error")
        return redirect(url_for("exercises.lessons"))

    if request.method == "GET":
        chars = lesson["characters"]
        questions = []
        sample = random.sample(chars, min(QUESTIONS_PER_SET, len(chars)))
        for ch in sample:
            questions.append({
                "character": ch,
                "morse": MORSE_CODE[ch],
            })
        session["tr_questions"] = questions
        session["tr_index"] = 0
        session["tr_score"] = 0
        session["tr_lesson_id"] = lesson_id

        return render_template(
            "exercises/translate_morse.html",
            lesson=lesson,
            question=questions[0],
            index=0,
            total=len(questions),
            score=0,
        )

    questions = session.get("tr_questions", [])
    index = session.get("tr_index", 0)
    score = session.get("tr_score", 0)

    if index >= len(questions):
        return redirect(url_for("exercises.results_page"))

    user_answer = request.form.get("answer", "").strip()
    correct_answer = questions[index]["morse"]
    is_correct = user_answer.replace("  ", " ").strip() == correct_answer

    if is_correct:
        score += 1
        current_user.add_xp(XP_VALUES["translate"])

    session["tr_score"] = score
    session["tr_index"] = index + 1

    if index + 1 >= len(questions):
        current_user.update_streak()
        db.session.commit()
        _record_progress(lesson_id, "translate", score, len(questions))
        session["last_results"] = {
            "score": score, "total": len(questions),
            "xp": score * XP_VALUES["translate"],
            "exercise_type": "Translate to Morse",
            "lesson_id": lesson_id,
        }
        return redirect(url_for("exercises.results_page"))

    return render_template(
        "exercises/translate_morse.html",
        lesson=lesson,
        question=questions[index + 1],
        index=index + 1,
        total=len(questions),
        score=score,
        last_correct=is_correct,
        correct_answer=correct_answer,
    )


@bp.route("/decode/<lesson_id>", methods=["GET", "POST"])
@login_required
def decode(lesson_id):
    lesson = get_lesson(lesson_id)
    if not lesson:
        flash("Lesson not found.", "error")
        return redirect(url_for("exercises.lessons"))

    if request.method == "GET":
        chars = lesson["characters"]
        questions = []
        sample = random.sample(chars, min(QUESTIONS_PER_SET, len(chars)))
        for ch in sample:
            questions.append({
                "character": ch,
                "morse": MORSE_CODE[ch],
            })
        session["dc_questions"] = questions
        session["dc_index"] = 0
        session["dc_score"] = 0
        session["dc_lesson_id"] = lesson_id

        return render_template(
            "exercises/decode_morse.html",
            lesson=lesson,
            question=questions[0],
            index=0,
            total=len(questions),
            score=0,
        )

    questions = session.get("dc_questions", [])
    index = session.get("dc_index", 0)
    score = session.get("dc_score", 0)

    if index >= len(questions):
        return redirect(url_for("exercises.results_page"))

    user_answer = request.form.get("answer", "").strip().upper()
    is_correct = user_answer == questions[index]["character"]

    if is_correct:
        score += 1
        current_user.add_xp(XP_VALUES["decode"])

    session["dc_score"] = score
    session["dc_index"] = index + 1

    if index + 1 >= len(questions):
        current_user.update_streak()
        db.session.commit()
        _record_progress(lesson_id, "decode", score, len(questions))
        session["last_results"] = {
            "score": score, "total": len(questions),
            "xp": score * XP_VALUES["decode"],
            "exercise_type": "Decode Morse",
            "lesson_id": lesson_id,
        }
        return redirect(url_for("exercises.results_page"))

    return render_template(
        "exercises/decode_morse.html",
        lesson=lesson,
        question=questions[index + 1],
        index=index + 1,
        total=len(questions),
        score=score,
        last_correct=is_correct,
        correct_answer=questions[index]["character"],
    )


@bp.route("/results")
@login_required
def results_page():
    results = session.pop("last_results", None)
    if not results:
        return redirect(url_for("exercises.lessons"))
    return render_template("exercises/results.html", results=results)


@bp.route("/reference")
@login_required
def reference():
    return render_template(
        "reference/morse_chart.html",
        morse_code=MORSE_CODE,
    )
