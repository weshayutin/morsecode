from app.models import User
from app.extensions import db


def _login_user(client, app):
    with app.app_context():
        user = User(username="exerciser", email="ex@example.com")
        user.set_password("pass")
        user.placement_completed = True
        user.skill_level = "beginner"
        db.session.add(user)
        db.session.commit()
    client.post("/auth/login", data={
        "email": "ex@example.com", "password": "pass",
    })


def test_lessons_page_loads(client, app):
    _login_user(client, app)
    resp = client.get("/exercises/lessons")
    assert resp.status_code == 200
    assert b"Letters" in resp.data


def test_flashcard_page_loads(client, app):
    _login_user(client, app)
    resp = client.get("/exercises/flashcard/letters_a_to_f")
    assert resp.status_code == 200
    assert b"Flashcard" in resp.data or b"flashcard" in resp.data.lower()


def test_multiple_choice_page_loads(client, app):
    _login_user(client, app)
    resp = client.get("/exercises/multiple_choice/letters_a_to_f")
    assert resp.status_code == 200


def test_multiple_choice_submit(client, app):
    _login_user(client, app)
    client.get("/exercises/multiple_choice/letters_a_to_f")
    resp = client.post("/exercises/multiple_choice/letters_a_to_f", data={
        "answer": "A",
    }, follow_redirects=True)
    assert resp.status_code == 200


def test_fill_blank_page_loads(client, app):
    _login_user(client, app)
    resp = client.get("/exercises/fill_blank/letters_a_to_f")
    assert resp.status_code == 200


def test_translate_morse_page_loads(client, app):
    _login_user(client, app)
    resp = client.get("/exercises/translate/letters_a_to_f")
    assert resp.status_code == 200


def test_decode_morse_page_loads(client, app):
    _login_user(client, app)
    resp = client.get("/exercises/decode/letters_a_to_f")
    assert resp.status_code == 200


def test_reference_page_loads(client, app):
    _login_user(client, app)
    resp = client.get("/exercises/reference")
    assert resp.status_code == 200
    assert b".-" in resp.data
