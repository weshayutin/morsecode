from app.models import User
from app.extensions import db


def _login_user(client, app):
    with app.app_context():
        user = User(username="profiler", email="prof@example.com")
        user.set_password("pass")
        user.placement_completed = True
        user.xp_points = 150
        user.current_streak = 3
        db.session.add(user)
        db.session.commit()
    client.post("/auth/login", data={
        "email": "prof@example.com", "password": "pass",
    })


def test_profile_page_loads(client, app):
    _login_user(client, app)
    resp = client.get("/profile/")
    assert resp.status_code == 200
    assert b"profiler" in resp.data
    assert b"150" in resp.data


def test_change_avatar(client, app):
    _login_user(client, app)
    resp = client.post("/profile/avatar", data={
        "avatar_id": "robot.svg",
    }, follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        user = User.query.filter_by(username="profiler").first()
        assert user.avatar_id == "robot.svg"


def test_retake_placement(client, app):
    _login_user(client, app)
    resp = client.post("/profile/retake-placement", follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        user = User.query.filter_by(username="profiler").first()
        assert user.placement_completed is False
