from app.models import User
from app.extensions import db


def _create_and_login(client, app):
    with app.app_context():
        user = User(username="placer", email="place@example.com")
        user.set_password("pass")
        db.session.add(user)
        db.session.commit()
    client.post("/auth/login", data={
        "email": "place@example.com",
        "password": "pass",
    })
    return user


def test_placement_page_loads(client, app):
    _create_and_login(client, app)
    resp = client.get("/placement/")
    assert resp.status_code == 200
    assert b"Question" in resp.data or b"placement" in resp.data.lower()


def test_placement_submit_sets_level(client, app):
    _create_and_login(client, app)
    resp = client.get("/placement/")
    assert resp.status_code == 200

    for i in range(10):
        resp = client.post("/placement/answer", data={
            "question_index": str(i),
            "answer": "wrong",
        }, follow_redirects=True)

    with app.app_context():
        user = User.query.filter_by(username="placer").first()
        assert user.placement_completed is True
        assert user.skill_level in ("beginner", "intermediate", "advanced")
