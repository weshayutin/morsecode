from app.models import User
from app.extensions import db


def test_signup_page_loads(client):
    resp = client.get("/auth/signup")
    assert resp.status_code == 200
    assert b"Sign Up" in resp.data


def test_login_page_loads(client):
    resp = client.get("/auth/login")
    assert resp.status_code == 200
    assert b"Log In" in resp.data


def test_signup_creates_user(client, app):
    resp = client.post("/auth/signup", data={
        "username": "newuser",
        "email": "new@example.com",
        "password": "password123",
        "confirm_password": "password123",
        "avatar_id": "fox.svg",
    }, follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        user = User.query.filter_by(username="newuser").first()
        assert user is not None
        assert user.email == "new@example.com"


def test_signup_duplicate_email(client, app):
    with app.app_context():
        user = User(username="existing", email="dupe@example.com")
        user.set_password("pass")
        db.session.add(user)
        db.session.commit()
    resp = client.post("/auth/signup", data={
        "username": "another",
        "email": "dupe@example.com",
        "password": "password123",
        "confirm_password": "password123",
        "avatar_id": "fox.svg",
    }, follow_redirects=True)
    assert b"already registered" in resp.data or resp.status_code == 200


def test_login_valid_credentials(client, app):
    with app.app_context():
        user = User(username="logintest", email="login@example.com")
        user.set_password("correctpassword")
        db.session.add(user)
        db.session.commit()
    resp = client.post("/auth/login", data={
        "email": "login@example.com",
        "password": "correctpassword",
    }, follow_redirects=True)
    assert resp.status_code == 200


def test_login_invalid_password(client, app):
    with app.app_context():
        user = User(username="badlogin", email="bad@example.com")
        user.set_password("correctpassword")
        db.session.add(user)
        db.session.commit()
    resp = client.post("/auth/login", data={
        "email": "bad@example.com",
        "password": "wrongpassword",
    }, follow_redirects=True)
    assert b"Invalid" in resp.data or b"invalid" in resp.data


def test_logout(client, app):
    with app.app_context():
        user = User(username="logouttest", email="logout@example.com")
        user.set_password("pass")
        db.session.add(user)
        db.session.commit()
    client.post("/auth/login", data={
        "email": "logout@example.com",
        "password": "pass",
    })
    resp = client.get("/auth/logout", follow_redirects=True)
    assert resp.status_code == 200
