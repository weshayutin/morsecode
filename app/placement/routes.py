import random
from flask import render_template, redirect, url_for, session, flash, request
from flask_login import login_required, current_user
from app.placement import bp
from app.extensions import db
from app.exercises.morse_data import MORSE_CODE, REVERSE_MORSE, encode_to_morse


def _generate_placement_questions():
    letters = list(MORSE_CODE.keys())[:26]
    questions = []

    for _ in range(3):
        correct = random.choice(letters)
        morse = MORSE_CODE[correct]
        distractors = random.sample([l for l in letters if l != correct], 3)
        options = [correct] + distractors
        random.shuffle(options)
        questions.append({
            "type": "multiple_choice",
            "prompt": f"What letter is this Morse code? {morse}",
            "answer": correct,
            "options": options,
        })

    for _ in range(3):
        letter = random.choice(letters)
        morse = MORSE_CODE[letter]
        questions.append({
            "type": "decode",
            "prompt": f"Decode this Morse code: {morse}",
            "answer": letter,
            "options": None,
        })

    words = ["SOS", "HI", "NO", "GO"]
    for word in random.sample(words, 2):
        morse = encode_to_morse(word)
        blank_idx = random.randint(0, len(word) - 1)
        blank_letter = word[blank_idx]
        display = list(word)
        display[blank_idx] = f"[{MORSE_CODE[blank_letter]}]"
        questions.append({
            "type": "fill_blank",
            "prompt": f"Fill in the blank: {' '.join(display)}",
            "answer": blank_letter,
            "options": None,
        })

    for _ in range(2):
        letter = random.choice(letters)
        morse = MORSE_CODE[letter]
        questions.append({
            "type": "translate",
            "prompt": f"Write the Morse code for: {letter}",
            "answer": morse,
            "options": None,
        })

    random.shuffle(questions)
    return questions


@bp.route("/")
@login_required
def start():
    if current_user.placement_completed:
        return redirect(url_for("main.dashboard"))
    questions = _generate_placement_questions()
    session["placement_questions"] = questions
    session["placement_answers"] = []
    session["placement_index"] = 0
    return render_template(
        "placement/test.html",
        question=questions[0],
        index=0,
        total=len(questions),
    )


@bp.route("/answer", methods=["POST"])
@login_required
def answer():
    questions = session.get("placement_questions", [])
    answers = session.get("placement_answers", [])
    index = session.get("placement_index", 0)

    if index >= len(questions):
        return redirect(url_for("placement.results"))

    user_answer = request.form.get("answer", "").strip().upper()
    correct_answer = questions[index]["answer"].upper()

    is_correct = user_answer == correct_answer
    answers.append(is_correct)
    session["placement_answers"] = answers
    session["placement_index"] = index + 1

    if index + 1 >= len(questions):
        return redirect(url_for("placement.results"))

    return render_template(
        "placement/test.html",
        question=questions[index + 1],
        index=index + 1,
        total=len(questions),
        last_correct=is_correct,
    )


@bp.route("/results")
@login_required
def results():
    answers = session.get("placement_answers", [])
    correct_count = sum(answers)
    total = len(answers)

    if correct_count <= 3:
        level = "beginner"
    elif correct_count <= 7:
        level = "intermediate"
    else:
        level = "advanced"

    current_user.skill_level = level
    current_user.placement_completed = True
    db.session.commit()

    session.pop("placement_questions", None)
    session.pop("placement_answers", None)
    session.pop("placement_index", None)

    return render_template(
        "placement/results.html",
        correct=correct_count,
        total=total,
        level=level,
    )
