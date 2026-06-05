# Morse Code Learner Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Flask web app that teaches Morse code through 5 exercise types, with placement testing, XP/streaks, and customizable avatars.

**Architecture:** Server-rendered Flask app using Jinja2 templates, SQLite via SQLAlchemy, Flask-Login for auth, Flask-WTF for forms. Blueprints organize code by feature (auth, main, exercises, placement, profile). Morse data and lesson definitions live in a pure-Python module.

**Tech Stack:** Python 3, Flask, SQLAlchemy, Flask-Login, Flask-WTF, SQLite, Jinja2, pytest

---

## File Map

| File | Responsibility |
|---|---|
| `requirements.txt` | Python dependencies with pinned versions |
| `config.py` | App configuration (secret key, DB URI, etc.) |
| `run.py` | Entry point — creates and runs the app |
| `app/__init__.py` | App factory, register blueprints, init extensions |
| `app/extensions.py` | Shared extension instances (db, login_manager) |
| `app/models.py` | User and UserProgress SQLAlchemy models |
| `app/auth/__init__.py` | Auth blueprint registration |
| `app/auth/routes.py` | Login, signup, logout routes |
| `app/auth/forms.py` | WTForms for login and signup |
| `app/main/__init__.py` | Main blueprint registration |
| `app/main/routes.py` | Landing page and dashboard |
| `app/exercises/__init__.py` | Exercises blueprint registration |
| `app/exercises/routes.py` | All exercise type routes and scoring |
| `app/exercises/forms.py` | WTForms for exercise answers |
| `app/exercises/morse_data.py` | Morse mappings, lesson definitions, question generators |
| `app/placement/__init__.py` | Placement blueprint registration |
| `app/placement/routes.py` | Placement test flow and scoring |
| `app/profile/__init__.py` | Profile blueprint registration |
| `app/profile/routes.py` | Profile page and avatar selection |
| `app/templates/base.html` | Base layout with nav bar |
| `app/templates/auth/login.html` | Login form page |
| `app/templates/auth/signup.html` | Signup form with avatar picker |
| `app/templates/main/landing.html` | Public landing page |
| `app/templates/main/dashboard.html` | User dashboard |
| `app/templates/exercises/flashcard.html` | Flashcard exercise |
| `app/templates/exercises/multiple_choice.html` | Multiple choice exercise |
| `app/templates/exercises/fill_blank.html` | Fill-in-the-blank exercise |
| `app/templates/exercises/translate_morse.html` | English-to-Morse exercise |
| `app/templates/exercises/decode_morse.html` | Morse-to-English exercise |
| `app/templates/exercises/results.html` | Exercise results page |
| `app/templates/placement/test.html` | Placement test question page |
| `app/templates/placement/results.html` | Placement test results |
| `app/templates/profile/profile.html` | Profile and avatar selection |
| `app/templates/exercises/lessons.html` | Lesson listing page |
| `app/templates/reference/morse_chart.html` | Morse code reference chart |
| `app/templates/errors/404.html` | Not found page |
| `app/templates/errors/500.html` | Server error page |
| `app/static/css/style.css` | All application styles |
| `app/static/js/app.js` | Flashcard flip animation, form helpers |
| `app/static/avatars/` | 15 SVG avatar images |
| `tests/conftest.py` | Pytest fixtures (app, client, test user) |
| `tests/test_models.py` | Model unit tests |
| `tests/test_morse_data.py` | Morse data module tests |
| `tests/test_auth.py` | Auth route integration tests |
| `tests/test_exercises.py` | Exercise route integration tests |
| `tests/test_placement.py` | Placement test integration tests |
| `tests/test_profile.py` | Profile route integration tests |

---

### Task 1: Project Scaffolding and Dependencies

**Files:**
- Create: `requirements.txt`
- Create: `config.py`
- Create: `run.py`
- Create: `app/__init__.py`
- Create: `app/extensions.py`

- [ ] **Step 1: Create requirements.txt**

```
Flask==3.1.1
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-WTF==1.2.2
WTForms==3.2.1
email-validator==2.2.0
pytest==8.3.5
```

- [ ] **Step 2: Create config.py**

```python
import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(basedir, 'app.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SERVER_NAME = "localhost"
```

- [ ] **Step 3: Create app/extensions.py**

```python
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
```

- [ ] **Step 4: Create app/__init__.py**

```python
from flask import Flask, render_template
from app.extensions import db, login_manager


def create_app(config_class="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)

    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    from app.main import bp as main_bp
    app.register_blueprint(main_bp)

    from app.exercises import bp as exercises_bp
    app.register_blueprint(exercises_bp)

    from app.placement import bp as placement_bp
    app.register_blueprint(placement_bp)

    from app.profile import bp as profile_bp
    app.register_blueprint(profile_bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    with app.app_context():
        db.create_all()

    return app
```

- [ ] **Step 5: Create blueprint __init__.py stubs**

Create these 5 files, each following the same pattern:

`app/auth/__init__.py`:
```python
from flask import Blueprint

bp = Blueprint("auth", __name__, url_prefix="/auth")

from app.auth import routes  # noqa: E402, F401
```

`app/main/__init__.py`:
```python
from flask import Blueprint

bp = Blueprint("main", __name__)

from app.main import routes  # noqa: E402, F401
```

`app/exercises/__init__.py`:
```python
from flask import Blueprint

bp = Blueprint("exercises", __name__, url_prefix="/exercises")

from app.exercises import routes  # noqa: E402, F401
```

`app/placement/__init__.py`:
```python
from flask import Blueprint

bp = Blueprint("placement", __name__, url_prefix="/placement")

from app.placement import routes  # noqa: E402, F401
```

`app/profile/__init__.py`:
```python
from flask import Blueprint

bp = Blueprint("profile", __name__, url_prefix="/profile")

from app.profile import routes  # noqa: E402, F401
```

- [ ] **Step 6: Create minimal route stubs so the app can boot**

Each blueprint needs at least one route to avoid import errors.

`app/auth/routes.py`:
```python
from app.auth import bp


@bp.route("/login")
def login():
    return "login placeholder"
```

`app/main/routes.py`:
```python
from app.main import bp


@bp.route("/")
def landing():
    return "landing placeholder"
```

`app/exercises/routes.py`:
```python
from app.exercises import bp


@bp.route("/")
def index():
    return "exercises placeholder"
```

`app/placement/routes.py`:
```python
from app.placement import bp


@bp.route("/")
def index():
    return "placement placeholder"
```

`app/profile/routes.py`:
```python
from app.profile import bp


@bp.route("/")
def index():
    return "profile placeholder"
```

- [ ] **Step 7: Create run.py**

```python
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
```

- [ ] **Step 8: Create error templates**

`app/templates/errors/404.html`:
```html
<!DOCTYPE html>
<html>
<head><title>Page Not Found</title></head>
<body><h1>404 - Page Not Found</h1><p><a href="/">Go Home</a></p></body>
</html>
```

`app/templates/errors/500.html`:
```html
<!DOCTYPE html>
<html>
<head><title>Server Error</title></head>
<body><h1>500 - Something went wrong</h1><p><a href="/">Go Home</a></p></body>
</html>
```

- [ ] **Step 9: Install dependencies and verify app boots**

```bash
cd /home/whayutin/git/PERSONAL_PROJECTS/LEV/morsecode
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -c "from app import create_app; app = create_app(); print('App created successfully')"
```

Expected: "App created successfully" with no errors.

- [ ] **Step 10: Commit**

```bash
git add .
git commit -m "feat: project scaffolding with Flask app factory and blueprints"
```

---

### Task 2: Database Models

**Files:**
- Create: `app/models.py`
- Create: `tests/conftest.py`
- Create: `tests/test_models.py`

- [ ] **Step 1: Write model tests**

`tests/conftest.py`:
```python
import pytest
from app import create_app
from app.extensions import db as _db


@pytest.fixture
def app():
    app = create_app("config.TestConfig")
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def db(app):
    return _db


@pytest.fixture
def client(app):
    return app.test_client()
```

`tests/test_models.py`:
```python
from app.models import User, UserProgress
from app.extensions import db
from datetime import date, datetime


def test_create_user(app):
    with app.app_context():
        user = User(
            username="testuser",
            email="test@example.com",
            avatar_id="fox.svg",
        )
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()

        fetched = User.query.filter_by(username="testuser").first()
        assert fetched is not None
        assert fetched.email == "test@example.com"
        assert fetched.xp_points == 0
        assert fetched.current_streak == 0
        assert fetched.skill_level == "beginner"
        assert fetched.placement_completed is False


def test_password_hashing(app):
    with app.app_context():
        user = User(username="hashtest", email="hash@example.com")
        user.set_password("mypassword")
        assert user.password_hash != "mypassword"
        assert user.check_password("mypassword") is True
        assert user.check_password("wrongpassword") is False


def test_user_progress(app):
    with app.app_context():
        user = User(username="proguser", email="prog@example.com")
        user.set_password("pass")
        db.session.add(user)
        db.session.commit()

        progress = UserProgress(
            user_id=user.id,
            lesson_id="letters_a_to_f",
            exercise_type="multiple_choice",
            score=80,
            max_score=100,
        )
        db.session.add(progress)
        db.session.commit()

        assert len(user.progress) == 1
        assert user.progress[0].lesson_id == "letters_a_to_f"


def test_streak_update(app):
    with app.app_context():
        user = User(username="streakuser", email="streak@example.com")
        user.set_password("pass")
        user.current_streak = 5
        user.longest_streak = 10
        user.last_active_date = date.today()
        db.session.add(user)
        db.session.commit()

        fetched = User.query.first()
        assert fetched.current_streak == 5
        assert fetched.longest_streak == 10
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
source venv/bin/activate
pytest tests/test_models.py -v
```

Expected: FAIL with `ImportError: cannot import name 'User' from 'app.models'`

- [ ] **Step 3: Implement models**

`app/models.py`:
```python
from datetime import date, datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False, default="")
    avatar_id = db.Column(db.String(50), default="fox.svg")
    xp_points = db.Column(db.Integer, default=0)
    current_streak = db.Column(db.Integer, default=0)
    longest_streak = db.Column(db.Integer, default=0)
    last_active_date = db.Column(db.Date, nullable=True)
    skill_level = db.Column(db.String(20), default="beginner")
    placement_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )

    progress = db.relationship("UserProgress", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def update_streak(self):
        today = date.today()
        if self.last_active_date is None:
            self.current_streak = 1
        elif self.last_active_date == today:
            return
        elif (today - self.last_active_date).days == 1:
            self.current_streak += 1
        else:
            self.current_streak = 1
        self.last_active_date = today
        if self.current_streak > self.longest_streak:
            self.longest_streak = self.current_streak

    def add_xp(self, points):
        self.xp_points += points


class UserProgress(db.Model):
    __tablename__ = "user_progress"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    lesson_id = db.Column(db.String(50), nullable=False)
    exercise_type = db.Column(db.String(30), nullable=False)
    score = db.Column(db.Integer, default=0)
    max_score = db.Column(db.Integer, default=0)
    completed_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_models.py -v
```

Expected: All 4 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "feat: User and UserProgress models with password hashing and streaks"
```

---

### Task 3: Morse Code Data Module

**Files:**
- Create: `app/exercises/morse_data.py`
- Create: `tests/test_morse_data.py`

- [ ] **Step 1: Write morse data tests**

`tests/test_morse_data.py`:
```python
from app.exercises.morse_data import (
    MORSE_CODE,
    REVERSE_MORSE,
    LESSONS,
    encode_to_morse,
    decode_from_morse,
    get_lesson,
    get_lessons_for_level,
)


def test_morse_code_has_alphabet():
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        assert letter in MORSE_CODE


def test_morse_code_has_numbers():
    for digit in "0123456789":
        assert digit in MORSE_CODE


def test_reverse_morse():
    assert REVERSE_MORSE[".-"] == "A"
    assert REVERSE_MORSE["..."] == "S"
    assert REVERSE_MORSE["---"] == "O"


def test_encode_single_letter():
    assert encode_to_morse("S") == "..."
    assert encode_to_morse("O") == "---"
    assert encode_to_morse("s") == "..."


def test_encode_word():
    assert encode_to_morse("SOS") == "... --- ..."


def test_encode_sentence():
    assert encode_to_morse("HI MOM") == ".... .. / -- --- --"


def test_decode_single_letter():
    assert decode_from_morse("...") == "S"
    assert decode_from_morse("---") == "O"


def test_decode_word():
    assert decode_from_morse("... --- ...") == "SOS"


def test_decode_sentence():
    assert decode_from_morse(".... .. / -- --- --") == "HI MOM"


def test_lessons_structure():
    assert len(LESSONS) > 0
    for lesson in LESSONS:
        assert "id" in lesson
        assert "name" in lesson
        assert "level" in lesson
        assert "characters" in lesson
        assert lesson["level"] in ("beginner", "intermediate", "advanced")


def test_get_lesson():
    lesson = get_lesson("letters_a_to_f")
    assert lesson is not None
    assert lesson["level"] == "beginner"
    assert "A" in lesson["characters"]


def test_get_lessons_for_level():
    beginner = get_lessons_for_level("beginner")
    assert len(beginner) > 0
    assert all(l["level"] == "beginner" for l in beginner)
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_morse_data.py -v
```

Expected: FAIL with `ImportError`

- [ ] **Step 3: Implement morse_data.py**

`app/exercises/morse_data.py`:
```python
MORSE_CODE = {
    "A": ".-",    "B": "-...",  "C": "-.-.",  "D": "-..",
    "E": ".",     "F": "..-.",  "G": "--.",   "H": "....",
    "I": "..",    "J": ".---",  "K": "-.-",   "L": ".-..",
    "M": "--",    "N": "-.",    "O": "---",   "P": ".--.",
    "Q": "--.-",  "R": ".-.",   "S": "...",   "T": "-",
    "U": "..-",   "V": "...-",  "W": ".--",   "X": "-..-",
    "Y": "-.--",  "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--",
    "4": "....-", "5": ".....", "6": "-....", "7": "--...",
    "8": "---..", "9": "----.",
}

REVERSE_MORSE = {v: k for k, v in MORSE_CODE.items()}

LESSONS = [
    {
        "id": "letters_a_to_f",
        "name": "Letters A-F",
        "level": "beginner",
        "characters": list("ABCDEF"),
        "order": 1,
    },
    {
        "id": "letters_g_to_l",
        "name": "Letters G-L",
        "level": "beginner",
        "characters": list("GHIJKL"),
        "order": 2,
    },
    {
        "id": "letters_m_to_r",
        "name": "Letters M-R",
        "level": "beginner",
        "characters": list("MNOPQR"),
        "order": 3,
    },
    {
        "id": "letters_s_to_z",
        "name": "Letters S-Z",
        "level": "beginner",
        "characters": list("STUVWXYZ"),
        "order": 4,
    },
    {
        "id": "numbers",
        "name": "Numbers 0-9",
        "level": "beginner",
        "characters": list("0123456789"),
        "order": 5,
    },
    {
        "id": "common_words",
        "name": "Common Words",
        "level": "intermediate",
        "characters": list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        "words": ["SOS", "HELLO", "HELP", "YES", "NO", "STOP", "GO", "OK"],
        "order": 6,
    },
    {
        "id": "greetings",
        "name": "Greetings & Phrases",
        "level": "intermediate",
        "characters": list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        "words": ["HI", "BYE", "THANKS", "PLEASE", "SORRY", "GOOD", "BAD"],
        "order": 7,
    },
    {
        "id": "sentences_basic",
        "name": "Basic Sentences",
        "level": "advanced",
        "characters": list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"),
        "words": ["HELLO WORLD", "SEND HELP", "ALL IS WELL", "COME HOME"],
        "order": 8,
    },
    {
        "id": "sentences_mixed",
        "name": "Mixed Challenge",
        "level": "advanced",
        "characters": list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"),
        "words": ["MEET AT 5", "CALL 911", "ROOM 42", "CODE RED"],
        "order": 9,
    },
]


def encode_to_morse(text):
    text = text.upper()
    words = text.split(" ")
    coded_words = []
    for word in words:
        coded_letters = [MORSE_CODE[ch] for ch in word if ch in MORSE_CODE]
        coded_words.append(" ".join(coded_letters))
    return " / ".join(coded_words)


def decode_from_morse(morse):
    words = morse.strip().split(" / ")
    decoded_words = []
    for word in words:
        letters = word.strip().split(" ")
        decoded_words.append(
            "".join(REVERSE_MORSE.get(l, "?") for l in letters if l)
        )
    return " ".join(decoded_words)


def get_lesson(lesson_id):
    for lesson in LESSONS:
        if lesson["id"] == lesson_id:
            return lesson
    return None


def get_lessons_for_level(level):
    return [l for l in LESSONS if l["level"] == level]


def get_all_lessons_up_to_level(level):
    level_order = {"beginner": 1, "intermediate": 2, "advanced": 3}
    max_order = level_order.get(level, 1)
    return [l for l in LESSONS if level_order.get(l["level"], 1) <= max_order]
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_morse_data.py -v
```

Expected: All 13 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "feat: Morse code data module with encode/decode and lesson definitions"
```

---

### Task 4: Auth System (Signup, Login, Logout)

**Files:**
- Create: `app/auth/forms.py`
- Modify: `app/auth/routes.py`
- Create: `app/templates/auth/login.html`
- Create: `app/templates/auth/signup.html`
- Create: `tests/test_auth.py`

- [ ] **Step 1: Write auth tests**

`tests/test_auth.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_auth.py -v
```

Expected: FAIL (routes return placeholder strings, no templates)

- [ ] **Step 3: Create auth forms**

`app/auth/forms.py`:
```python
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, HiddenField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models import User


class SignupForm(FlaskForm):
    username = StringField("Username", validators=[
        DataRequired(), Length(min=3, max=80)
    ])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[
        DataRequired(), Length(min=6)
    ])
    confirm_password = PasswordField("Confirm Password", validators=[
        DataRequired(), EqualTo("password", message="Passwords must match")
    ])
    avatar_id = HiddenField("Avatar", default="fox.svg")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError("Email already registered.")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError("Username already taken.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
```

- [ ] **Step 4: Implement auth routes**

`app/auth/routes.py`:
```python
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from app.auth import bp
from app.auth.forms import SignupForm, LoginForm
from app.models import User
from app.extensions import db


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = SignupForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            avatar_id=form.avatar_id.data or "fox.svg",
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Welcome! Let's find out your Morse code level.", "success")
        return redirect(url_for("placement.start"))
    return render_template("auth/signup.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            user.update_streak()
            db.session.commit()
            next_page = request.args.get("next")
            if not user.placement_completed:
                return redirect(url_for("placement.start"))
            return redirect(next_page or url_for("main.dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("auth/login.html", form=form)


@bp.route("/logout")
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.landing"))
```

- [ ] **Step 5: Create base template**

`app/templates/base.html`:
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Morse Code Learner{% endblock %}</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav class="navbar">
        <a href="{{ url_for('main.landing') }}" class="nav-brand">&#x2736; Morse Learner</a>
        <div class="nav-links">
            {% if current_user.is_authenticated %}
            <a href="{{ url_for('main.dashboard') }}">Dashboard</a>
            <a href="{{ url_for('exercises.lessons') }}">Lessons</a>
            <a href="{{ url_for('exercises.reference') }}">Reference</a>
            <a href="{{ url_for('profile.index') }}" class="nav-avatar">
                <img src="{{ url_for('static', filename='avatars/' + current_user.avatar_id) }}" alt="avatar" class="avatar-tiny">
                {{ current_user.username }}
            </a>
            <a href="{{ url_for('auth.logout') }}">Log Out</a>
            {% else %}
            <a href="{{ url_for('auth.login') }}">Log In</a>
            <a href="{{ url_for('auth.signup') }}">Sign Up</a>
            {% endif %}
        </div>
    </nav>

    <main class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
        {% if messages %}
        {% for category, message in messages %}
        <div class="flash flash-{{ category }}">{{ message }}</div>
        {% endfor %}
        {% endif %}
        {% endwith %}

        {% block content %}{% endblock %}
    </main>

    <script src="{{ url_for('static', filename='js/app.js') }}"></script>
</body>
</html>
```

- [ ] **Step 6: Create login template**

`app/templates/auth/login.html`:
```html
{% extends "base.html" %}
{% block title %}Log In - Morse Code Learner{% endblock %}
{% block content %}
<div class="auth-container">
    <h1>Log In</h1>
    <form method="POST" class="auth-form">
        {{ form.hidden_tag() }}
        <div class="form-group">
            <label for="email">{{ form.email.label.text }}</label>
            {{ form.email(class="form-input", placeholder="you@example.com") }}
            {% for error in form.email.errors %}
            <span class="form-error">{{ error }}</span>
            {% endfor %}
        </div>
        <div class="form-group">
            <label for="password">{{ form.password.label.text }}</label>
            {{ form.password(class="form-input", placeholder="Your password") }}
            {% for error in form.password.errors %}
            <span class="form-error">{{ error }}</span>
            {% endfor %}
        </div>
        <button type="submit" class="btn btn-primary">Log In</button>
    </form>
    <p class="auth-link">Don't have an account? <a href="{{ url_for('auth.signup') }}">Sign up</a></p>
</div>
{% endblock %}
```

- [ ] **Step 7: Create signup template**

`app/templates/auth/signup.html`:
```html
{% extends "base.html" %}
{% block title %}Sign Up - Morse Code Learner{% endblock %}
{% block content %}
<div class="auth-container">
    <h1>Sign Up</h1>
    <form method="POST" class="auth-form">
        {{ form.hidden_tag() }}
        <div class="form-group">
            <label for="username">{{ form.username.label.text }}</label>
            {{ form.username(class="form-input", placeholder="Pick a username") }}
            {% for error in form.username.errors %}
            <span class="form-error">{{ error }}</span>
            {% endfor %}
        </div>
        <div class="form-group">
            <label for="email">{{ form.email.label.text }}</label>
            {{ form.email(class="form-input", placeholder="you@example.com") }}
            {% for error in form.email.errors %}
            <span class="form-error">{{ error }}</span>
            {% endfor %}
        </div>
        <div class="form-group">
            <label for="password">{{ form.password.label.text }}</label>
            {{ form.password(class="form-input", placeholder="At least 6 characters") }}
            {% for error in form.password.errors %}
            <span class="form-error">{{ error }}</span>
            {% endfor %}
        </div>
        <div class="form-group">
            <label for="confirm_password">{{ form.confirm_password.label.text }}</label>
            {{ form.confirm_password(class="form-input", placeholder="Repeat your password") }}
            {% for error in form.confirm_password.errors %}
            <span class="form-error">{{ error }}</span>
            {% endfor %}
        </div>
        <div class="form-group">
            <label>Choose Your Avatar</label>
            <div class="avatar-grid" id="avatar-grid">
                {% for avatar in ['fox.svg','owl.svg','cat.svg','dog.svg','bear.svg','robot.svg','astronaut.svg','ninja.svg','wizard.svg','dragon.svg','penguin.svg','unicorn.svg','panda.svg','rocket.svg','star.svg'] %}
                <div class="avatar-option {% if loop.first %}selected{% endif %}" data-avatar="{{ avatar }}" onclick="selectAvatar(this, '{{ avatar }}')">
                    <img src="{{ url_for('static', filename='avatars/' + avatar) }}" alt="{{ avatar }}">
                </div>
                {% endfor %}
            </div>
            {{ form.avatar_id(id="avatar-input") }}
        </div>
        <button type="submit" class="btn btn-primary">Create Account</button>
    </form>
    <p class="auth-link">Already have an account? <a href="{{ url_for('auth.login') }}">Log in</a></p>
</div>
{% endblock %}
```

- [ ] **Step 8: Create placeholder placement route so auth redirect works**

Update `app/placement/routes.py`:
```python
from flask import render_template
from flask_login import login_required
from app.placement import bp


@bp.route("/")
@login_required
def start():
    return "placement test placeholder"
```

- [ ] **Step 9: Create minimal static files so templates render**

`app/static/css/style.css`:
```css
/* Placeholder — full styles come in Task 10 */
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: system-ui, -apple-system, sans-serif; background: #f5f7fa; color: #1a1a2e; }
```

`app/static/js/app.js`:
```javascript
function selectAvatar(el, avatarId) {
    document.querySelectorAll('.avatar-option').forEach(function(opt) {
        opt.classList.remove('selected');
    });
    el.classList.add('selected');
    document.getElementById('avatar-input').value = avatarId;
}
```

- [ ] **Step 10: Run tests to verify they pass**

```bash
pytest tests/test_auth.py -v
```

Expected: All 7 tests PASS.

- [ ] **Step 11: Commit**

```bash
git add .
git commit -m "feat: auth system with signup, login, logout and templates"
```

---

### Task 5: Landing Page and Dashboard

**Files:**
- Modify: `app/main/routes.py`
- Create: `app/templates/main/landing.html`
- Create: `app/templates/main/dashboard.html`

- [ ] **Step 1: Implement main routes**

`app/main/routes.py`:
```python
from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from app.main import bp
from app.models import UserProgress
from app.exercises.morse_data import get_all_lessons_up_to_level


@bp.route("/")
def landing():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("main/landing.html")


@bp.route("/dashboard")
@login_required
def dashboard():
    if not current_user.placement_completed:
        return redirect(url_for("placement.start"))

    lessons = get_all_lessons_up_to_level(current_user.skill_level)
    progress_records = UserProgress.query.filter_by(user_id=current_user.id).all()

    lesson_progress = {}
    for lesson in lessons:
        completed = [
            p for p in progress_records if p.lesson_id == lesson["id"]
        ]
        lesson_progress[lesson["id"]] = {
            "name": lesson["name"],
            "level": lesson["level"],
            "attempts": len(completed),
            "best_score": max((p.score for p in completed), default=0),
        }

    return render_template(
        "main/dashboard.html",
        lessons=lessons,
        lesson_progress=lesson_progress,
    )
```

- [ ] **Step 2: Create landing page template**

`app/templates/main/landing.html`:
```html
{% extends "base.html" %}
{% block title %}Morse Code Learner{% endblock %}
{% block content %}
<div class="landing">
    <div class="landing-hero">
        <h1>Learn Morse Code</h1>
        <p class="landing-subtitle">Master the universal language of dots and dashes through fun, interactive exercises.</p>
        <div class="morse-decoration">
            <span class="morse-text">.... . .-.. .-.. ---</span>
            <span class="morse-translation">H E L L O</span>
        </div>
        <div class="landing-actions">
            <a href="{{ url_for('auth.signup') }}" class="btn btn-primary btn-large">Get Started</a>
            <a href="{{ url_for('auth.login') }}" class="btn btn-secondary btn-large">Log In</a>
        </div>
    </div>
    <div class="landing-features">
        <div class="feature-card">
            <div class="feature-icon">&#x1F4DA;</div>
            <h3>5 Exercise Types</h3>
            <p>Flashcards, multiple choice, fill-in-the-blank, encoding, and decoding.</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">&#x1F3AF;</div>
            <h3>Skill-Based Learning</h3>
            <p>Take a placement test and start at your level.</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">&#x2B50;</div>
            <h3>Track Your Progress</h3>
            <p>Earn XP, build streaks, and customize your avatar.</p>
        </div>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 3: Create dashboard template**

`app/templates/main/dashboard.html`:
```html
{% extends "base.html" %}
{% block title %}Dashboard - Morse Code Learner{% endblock %}
{% block content %}
<div class="dashboard">
    <div class="dashboard-header">
        <img src="{{ url_for('static', filename='avatars/' + current_user.avatar_id) }}" alt="avatar" class="avatar-large">
        <div class="dashboard-greeting">
            <h1>Hello, {{ current_user.username }}!</h1>
            <p class="skill-badge skill-{{ current_user.skill_level }}">{{ current_user.skill_level | title }}</p>
        </div>
    </div>

    <div class="stats-row">
        <div class="stat-card">
            <div class="stat-value">{{ current_user.xp_points }}</div>
            <div class="stat-label">XP Earned</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{{ current_user.current_streak }}</div>
            <div class="stat-label">Day Streak</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{{ current_user.longest_streak }}</div>
            <div class="stat-label">Best Streak</div>
        </div>
    </div>

    <h2>Your Lessons</h2>
    <div class="lesson-grid">
        {% for lesson in lessons %}
        {% set prog = lesson_progress.get(lesson.id, {}) %}
        <div class="lesson-card">
            <h3>{{ lesson.name }}</h3>
            <p class="lesson-level">{{ lesson.level | title }}</p>
            {% if prog.get('attempts', 0) > 0 %}
            <p class="lesson-score">Best: {{ prog.best_score }} pts</p>
            {% endif %}
            <a href="{{ url_for('exercises.lessons') }}?lesson={{ lesson.id }}" class="btn btn-small">Practice</a>
        </div>
        {% endfor %}
    </div>

    <div class="quick-actions">
        <h2>Quick Practice</h2>
        <div class="action-grid">
            <a href="{{ url_for('exercises.flashcard', lesson_id=lessons[0].id) }}" class="btn btn-secondary">Flashcards</a>
            <a href="{{ url_for('exercises.multiple_choice', lesson_id=lessons[0].id) }}" class="btn btn-secondary">Multiple Choice</a>
            <a href="{{ url_for('exercises.reference') }}" class="btn btn-secondary">Morse Reference</a>
        </div>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 4: Verify pages render**

```bash
python -c "
from app import create_app
app = create_app('config.TestConfig')
with app.test_client() as c:
    r = c.get('/')
    assert r.status_code == 200
    assert b'Learn Morse Code' in r.data
    print('Landing page OK')
"
```

Expected: "Landing page OK"

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "feat: landing page and dashboard with progress tracking"
```

---

### Task 6: Placement Test

**Files:**
- Modify: `app/placement/routes.py`
- Create: `app/templates/placement/test.html`
- Create: `app/templates/placement/results.html`
- Create: `tests/test_placement.py`

- [ ] **Step 1: Write placement tests**

`tests/test_placement.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_placement.py -v
```

Expected: FAIL

- [ ] **Step 3: Implement placement routes**

`app/placement/routes.py`:
```python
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
```

- [ ] **Step 4: Create placement test template**

`app/templates/placement/test.html`:
```html
{% extends "base.html" %}
{% block title %}Placement Test - Morse Code Learner{% endblock %}
{% block content %}
<div class="placement-container">
    <div class="progress-bar">
        <div class="progress-fill" style="width: {{ (index / total * 100) | int }}%"></div>
    </div>
    <p class="question-counter">Question {{ index + 1 }} of {{ total }}</p>

    {% if last_correct is defined %}
    <div class="flash flash-{{ 'success' if last_correct else 'error' }}">
        {{ "Correct!" if last_correct else "Not quite." }}
    </div>
    {% endif %}

    <div class="question-card">
        <h2>{{ question.prompt }}</h2>

        <form method="POST" action="{{ url_for('placement.answer') }}">
            <input type="hidden" name="question_index" value="{{ index }}">

            {% if question.options %}
            <div class="options-grid">
                {% for option in question.options %}
                <label class="option-label">
                    <input type="radio" name="answer" value="{{ option }}" required>
                    <span class="option-text">{{ option }}</span>
                </label>
                {% endfor %}
            </div>
            {% else %}
            <div class="form-group">
                <input type="text" name="answer" class="form-input answer-input"
                       placeholder="Type your answer" required autocomplete="off">
            </div>
            {% endif %}

            <button type="submit" class="btn btn-primary">
                {% if index + 1 >= total %}See Results{% else %}Next{% endif %}
            </button>
        </form>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 5: Create placement results template**

`app/templates/placement/results.html`:
```html
{% extends "base.html" %}
{% block title %}Your Level - Morse Code Learner{% endblock %}
{% block content %}
<div class="results-container">
    <h1>Placement Complete!</h1>
    <div class="results-score">
        <div class="score-circle">
            <span class="score-number">{{ correct }}</span>
            <span class="score-total">/ {{ total }}</span>
        </div>
    </div>
    <p class="results-level">Your level: <strong class="skill-badge skill-{{ level }}">{{ level | title }}</strong></p>
    <p class="results-message">
        {% if level == 'beginner' %}
        Great start! We'll begin with the basics — individual letters and their Morse code patterns.
        {% elif level == 'intermediate' %}
        Nice work! You already know some Morse code. We'll start you with common words and phrases.
        {% else %}
        Impressive! You've got solid Morse code skills. Jump right into sentences and mixed challenges.
        {% endif %}
    </p>
    <a href="{{ url_for('main.dashboard') }}" class="btn btn-primary btn-large">Go to Dashboard</a>
</div>
{% endblock %}
```

- [ ] **Step 6: Run tests to verify they pass**

```bash
pytest tests/test_placement.py -v
```

Expected: All 2 tests PASS.

- [ ] **Step 7: Commit**

```bash
git add .
git commit -m "feat: placement test with scoring and level assignment"
```

---

### Task 7: Exercise Routes and Templates

**Files:**
- Modify: `app/exercises/routes.py`
- Create: `app/exercises/forms.py`
- Create: `app/templates/exercises/flashcard.html`
- Create: `app/templates/exercises/multiple_choice.html`
- Create: `app/templates/exercises/fill_blank.html`
- Create: `app/templates/exercises/translate_morse.html`
- Create: `app/templates/exercises/decode_morse.html`
- Create: `app/templates/exercises/results.html`
- Create: `app/templates/exercises/lessons.html`
- Create: `app/templates/reference/morse_chart.html`
- Create: `tests/test_exercises.py`

- [ ] **Step 1: Write exercise tests**

`tests/test_exercises.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_exercises.py -v
```

Expected: FAIL

- [ ] **Step 3: Create exercise forms**

`app/exercises/forms.py`:
```python
from flask_wtf import FlaskForm
from wtforms import StringField, RadioField
from wtforms.validators import DataRequired


class AnswerForm(FlaskForm):
    answer = StringField("Answer", validators=[DataRequired()])


class MultipleChoiceForm(FlaskForm):
    answer = RadioField("Answer", validators=[DataRequired()])
```

- [ ] **Step 4: Implement exercise routes**

`app/exercises/routes.py`:
```python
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
```

- [ ] **Step 5: Create lessons template**

`app/templates/exercises/lessons.html`:
```html
{% extends "base.html" %}
{% block title %}Lessons - Morse Code Learner{% endblock %}
{% block content %}
<div class="lessons-container">
    <h1>Lessons</h1>
    <div class="lesson-grid">
        {% for lesson in lessons %}
        <div class="lesson-card lesson-{{ lesson.level }}">
            <h3>{{ lesson.name }}</h3>
            <span class="skill-badge skill-{{ lesson.level }}">{{ lesson.level | title }}</span>
            <div class="lesson-exercises">
                <a href="{{ url_for('exercises.flashcard', lesson_id=lesson.id) }}" class="btn btn-small">Flashcards</a>
                <a href="{{ url_for('exercises.multiple_choice', lesson_id=lesson.id) }}" class="btn btn-small">Multiple Choice</a>
                <a href="{{ url_for('exercises.fill_blank', lesson_id=lesson.id) }}" class="btn btn-small">Fill Blank</a>
                <a href="{{ url_for('exercises.translate', lesson_id=lesson.id) }}" class="btn btn-small">Translate</a>
                <a href="{{ url_for('exercises.decode', lesson_id=lesson.id) }}" class="btn btn-small">Decode</a>
            </div>
        </div>
        {% endfor %}
    </div>
</div>
{% endblock %}
```

- [ ] **Step 6: Create flashcard template**

`app/templates/exercises/flashcard.html`:
```html
{% extends "base.html" %}
{% block title %}Flashcards: {{ lesson.name }} - Morse Code Learner{% endblock %}
{% block content %}
<div class="exercise-container">
    <h1>Flashcards: {{ lesson.name }}</h1>
    <p class="exercise-subtitle">Click each card to reveal the answer</p>

    <div class="flashcard-grid">
        {% for card in cards %}
        <div class="flashcard" onclick="this.classList.toggle('flipped')">
            <div class="flashcard-inner">
                <div class="flashcard-front">
                    <span class="morse-display">{{ card.morse }}</span>
                </div>
                <div class="flashcard-back">
                    <span class="letter-display">{{ card.character }}</span>
                </div>
            </div>
        </div>
        {% endfor %}
    </div>

    <div class="exercise-actions">
        <a href="{{ url_for('exercises.flashcard', lesson_id=lesson.id) }}" class="btn btn-secondary">Shuffle & Restart</a>
        <a href="{{ url_for('exercises.lessons') }}" class="btn btn-primary">Back to Lessons</a>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 7: Create multiple choice template**

`app/templates/exercises/multiple_choice.html`:
```html
{% extends "base.html" %}
{% block title %}Multiple Choice: {{ lesson.name }}{% endblock %}
{% block content %}
<div class="exercise-container">
    <div class="progress-bar">
        <div class="progress-fill" style="width: {{ (index / total * 100) | int }}%"></div>
    </div>
    <p class="question-counter">Question {{ index + 1 }} of {{ total }} | Score: {{ score }}</p>

    {% if last_correct is defined %}
    <div class="flash flash-{{ 'success' if last_correct else 'error' }}">
        {% if last_correct %}Correct!{% else %}Wrong — the answer was {{ correct_answer }}.{% endif %}
    </div>
    {% endif %}

    <div class="question-card">
        <h2>What letter is this?</h2>
        <div class="morse-display morse-large">{{ question.morse }}</div>

        <form method="POST">
            <div class="options-grid">
                {% for option in question.options %}
                <label class="option-label">
                    <input type="radio" name="answer" value="{{ option }}" required>
                    <span class="option-text">{{ option }}</span>
                </label>
                {% endfor %}
            </div>
            <button type="submit" class="btn btn-primary">Submit</button>
        </form>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 8: Create fill-in-the-blank template**

`app/templates/exercises/fill_blank.html`:
```html
{% extends "base.html" %}
{% block title %}Fill in the Blank: {{ lesson.name }}{% endblock %}
{% block content %}
<div class="exercise-container">
    <div class="progress-bar">
        <div class="progress-fill" style="width: {{ (index / total * 100) | int }}%"></div>
    </div>
    <p class="question-counter">Question {{ index + 1 }} of {{ total }} | Score: {{ score }}</p>

    {% if last_correct is defined %}
    <div class="flash flash-{{ 'success' if last_correct else 'error' }}">
        {{ "Correct!" if last_correct else "Not quite — try the next one!" }}
    </div>
    {% endif %}

    <div class="question-card">
        <h2>Fill in the missing letter</h2>
        <div class="morse-display morse-large">{{ question.display }}</div>
        <p class="hint-text">The blank shows the Morse code for the missing letter.</p>

        <form method="POST">
            <div class="form-group">
                <input type="text" name="answer" class="form-input answer-input"
                       maxlength="1" placeholder="?" required autocomplete="off" autofocus>
            </div>
            <button type="submit" class="btn btn-primary">Submit</button>
        </form>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 9: Create translate-to-morse template**

`app/templates/exercises/translate_morse.html`:
```html
{% extends "base.html" %}
{% block title %}Translate to Morse: {{ lesson.name }}{% endblock %}
{% block content %}
<div class="exercise-container">
    <div class="progress-bar">
        <div class="progress-fill" style="width: {{ (index / total * 100) | int }}%"></div>
    </div>
    <p class="question-counter">Question {{ index + 1 }} of {{ total }} | Score: {{ score }}</p>

    {% if last_correct is defined %}
    <div class="flash flash-{{ 'success' if last_correct else 'error' }}">
        {% if last_correct %}Correct!{% else %}The answer was: <code>{{ correct_answer }}</code>{% endif %}
    </div>
    {% endif %}

    <div class="question-card">
        <h2>Write the Morse code for:</h2>
        <div class="letter-display letter-large">{{ question.character }}</div>
        <p class="hint-text">Use <code>.</code> for dot, <code>-</code> for dash. Separate letters with spaces, words with <code>/</code></p>

        <form method="POST">
            <div class="form-group">
                <input type="text" name="answer" class="form-input answer-input morse-input"
                       placeholder=".- -... -.-." required autocomplete="off" autofocus>
            </div>
            <button type="submit" class="btn btn-primary">Submit</button>
        </form>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 10: Create decode-morse template**

`app/templates/exercises/decode_morse.html`:
```html
{% extends "base.html" %}
{% block title %}Decode Morse: {{ lesson.name }}{% endblock %}
{% block content %}
<div class="exercise-container">
    <div class="progress-bar">
        <div class="progress-fill" style="width: {{ (index / total * 100) | int }}%"></div>
    </div>
    <p class="question-counter">Question {{ index + 1 }} of {{ total }} | Score: {{ score }}</p>

    {% if last_correct is defined %}
    <div class="flash flash-{{ 'success' if last_correct else 'error' }}">
        {% if last_correct %}Correct!{% else %}The answer was: <strong>{{ correct_answer }}</strong>{% endif %}
    </div>
    {% endif %}

    <div class="question-card">
        <h2>Decode this Morse code:</h2>
        <div class="morse-display morse-large">{{ question.morse }}</div>

        <form method="POST">
            <div class="form-group">
                <input type="text" name="answer" class="form-input answer-input"
                       placeholder="Type the letter" required autocomplete="off" autofocus>
            </div>
            <button type="submit" class="btn btn-primary">Submit</button>
        </form>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 11: Create results template**

`app/templates/exercises/results.html`:
```html
{% extends "base.html" %}
{% block title %}Results - Morse Code Learner{% endblock %}
{% block content %}
<div class="results-container">
    <h1>{{ results.exercise_type }} Complete!</h1>
    <div class="results-score">
        <div class="score-circle">
            <span class="score-number">{{ results.score }}</span>
            <span class="score-total">/ {{ results.total }}</span>
        </div>
    </div>
    <p class="results-xp">+{{ results.xp }} XP earned!</p>

    {% set pct = (results.score / results.total * 100) | int %}
    {% if pct == 100 %}
    <p class="results-message">Perfect score! Amazing work!</p>
    {% elif pct >= 70 %}
    <p class="results-message">Great job! Keep practicing to master it.</p>
    {% elif pct >= 40 %}
    <p class="results-message">Good effort! Review the reference chart and try again.</p>
    {% else %}
    <p class="results-message">Keep at it! Practice makes perfect.</p>
    {% endif %}

    <div class="results-actions">
        <a href="{{ url_for('exercises.lessons') }}?lesson={{ results.lesson_id }}" class="btn btn-secondary">Try Again</a>
        <a href="{{ url_for('exercises.lessons') }}" class="btn btn-secondary">All Lessons</a>
        <a href="{{ url_for('main.dashboard') }}" class="btn btn-primary">Dashboard</a>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 12: Create Morse reference template**

`app/templates/reference/morse_chart.html`:
```html
{% extends "base.html" %}
{% block title %}Morse Code Reference{% endblock %}
{% block content %}
<div class="reference-container">
    <h1>Morse Code Reference</h1>

    <h2>Letters</h2>
    <div class="reference-grid">
        {% for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" %}
        <div class="reference-card">
            <span class="ref-letter">{{ letter }}</span>
            <span class="ref-morse">{{ morse_code[letter] }}</span>
        </div>
        {% endfor %}
    </div>

    <h2>Numbers</h2>
    <div class="reference-grid">
        {% for digit in "0123456789" %}
        <div class="reference-card">
            <span class="ref-letter">{{ digit }}</span>
            <span class="ref-morse">{{ morse_code[digit] }}</span>
        </div>
        {% endfor %}
    </div>

    <div class="reference-tips">
        <h2>How to Read Morse Code</h2>
        <p><code>.</code> = dot (short signal) &nbsp;&nbsp; <code>-</code> = dash (long signal)</p>
        <p>Space between letters &nbsp;&nbsp; <code>/</code> between words</p>
        <p>Example: <code>.... . .-.. .-.. --- / .-- --- .-. .-.. -..</code> = HELLO WORLD</p>
    </div>
</div>
{% endblock %}
```

- [ ] **Step 13: Run tests to verify they pass**

```bash
pytest tests/test_exercises.py -v
```

Expected: All 8 tests PASS.

- [ ] **Step 14: Commit**

```bash
git add .
git commit -m "feat: all 5 exercise types, lessons page, results, and Morse reference"
```

---

### Task 8: Profile Page and Avatar Selection

**Files:**
- Modify: `app/profile/routes.py`
- Create: `app/templates/profile/profile.html`
- Create: `tests/test_profile.py`

- [ ] **Step 1: Write profile tests**

`tests/test_profile.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_profile.py -v
```

Expected: FAIL

- [ ] **Step 3: Implement profile routes**

`app/profile/routes.py`:
```python
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.profile import bp
from app.extensions import db
from app.models import UserProgress

AVAILABLE_AVATARS = [
    "fox.svg", "owl.svg", "cat.svg", "dog.svg", "bear.svg",
    "robot.svg", "astronaut.svg", "ninja.svg", "wizard.svg",
    "dragon.svg", "penguin.svg", "unicorn.svg", "panda.svg",
    "rocket.svg", "star.svg",
]


@bp.route("/")
@login_required
def index():
    recent_progress = (
        UserProgress.query
        .filter_by(user_id=current_user.id)
        .order_by(UserProgress.completed_at.desc())
        .limit(10)
        .all()
    )
    return render_template(
        "profile/profile.html",
        avatars=AVAILABLE_AVATARS,
        recent_progress=recent_progress,
    )


@bp.route("/avatar", methods=["POST"])
@login_required
def change_avatar():
    avatar_id = request.form.get("avatar_id", "")
    if avatar_id in AVAILABLE_AVATARS:
        current_user.avatar_id = avatar_id
        db.session.commit()
        flash("Avatar updated!", "success")
    else:
        flash("Invalid avatar selection.", "error")
    return redirect(url_for("profile.index"))


@bp.route("/retake-placement", methods=["POST"])
@login_required
def retake_placement():
    current_user.placement_completed = False
    db.session.commit()
    flash("Placement test reset. Take it again to update your level.", "info")
    return redirect(url_for("placement.start"))
```

- [ ] **Step 4: Create profile template**

`app/templates/profile/profile.html`:
```html
{% extends "base.html" %}
{% block title %}Profile - Morse Code Learner{% endblock %}
{% block content %}
<div class="profile-container">
    <div class="profile-header">
        <img src="{{ url_for('static', filename='avatars/' + current_user.avatar_id) }}" alt="avatar" class="avatar-large">
        <div>
            <h1>{{ current_user.username }}</h1>
            <span class="skill-badge skill-{{ current_user.skill_level }}">{{ current_user.skill_level | title }}</span>
        </div>
    </div>

    <div class="stats-row">
        <div class="stat-card">
            <div class="stat-value">{{ current_user.xp_points }}</div>
            <div class="stat-label">Total XP</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{{ current_user.current_streak }}</div>
            <div class="stat-label">Current Streak</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{{ current_user.longest_streak }}</div>
            <div class="stat-label">Best Streak</div>
        </div>
    </div>

    <h2>Change Avatar</h2>
    <form method="POST" action="{{ url_for('profile.change_avatar') }}">
        <div class="avatar-grid">
            {% for avatar in avatars %}
            <div class="avatar-option {% if current_user.avatar_id == avatar %}selected{% endif %}"
                 data-avatar="{{ avatar }}" onclick="selectAvatar(this, '{{ avatar }}')">
                <img src="{{ url_for('static', filename='avatars/' + avatar) }}" alt="{{ avatar }}">
            </div>
            {% endfor %}
        </div>
        <input type="hidden" name="avatar_id" id="avatar-input" value="{{ current_user.avatar_id }}">
        <button type="submit" class="btn btn-primary">Save Avatar</button>
    </form>

    <h2>Settings</h2>
    <form method="POST" action="{{ url_for('profile.retake_placement') }}">
        <p>Current level: <strong>{{ current_user.skill_level | title }}</strong></p>
        <button type="submit" class="btn btn-secondary">Retake Placement Test</button>
    </form>

    {% if recent_progress %}
    <h2>Recent Activity</h2>
    <table class="activity-table">
        <thead>
            <tr><th>Lesson</th><th>Type</th><th>Score</th><th>Date</th></tr>
        </thead>
        <tbody>
            {% for p in recent_progress %}
            <tr>
                <td>{{ p.lesson_id }}</td>
                <td>{{ p.exercise_type }}</td>
                <td>{{ p.score }} / {{ p.max_score }}</td>
                <td>{{ p.completed_at.strftime('%b %d, %Y') }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    {% endif %}
</div>
{% endblock %}
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
pytest tests/test_profile.py -v
```

Expected: All 3 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add .
git commit -m "feat: profile page with avatar selection and placement retake"
```

---

### Task 9: Avatar SVG Images

**Files:**
- Create: 15 SVG files in `app/static/avatars/`

- [ ] **Step 1: Create SVG avatar files**

Generate 15 simple, colorful SVG avatars. Each is a 100x100 SVG with a colored circle background and a simple icon shape. Keep them lightweight (under 1KB each).

Create these files in `app/static/avatars/`:
- `fox.svg` — orange circle, fox ears
- `owl.svg` — brown circle, owl eyes
- `cat.svg` — gray circle, cat ears
- `dog.svg` — tan circle, floppy ears
- `bear.svg` — brown circle, round ears
- `robot.svg` — silver circle, antenna
- `astronaut.svg` — blue circle, helmet visor
- `ninja.svg` — dark purple circle, mask eyes
- `wizard.svg` — purple circle, hat
- `dragon.svg` — green circle, horns
- `penguin.svg` — black/white, belly
- `unicorn.svg` — pink circle, horn
- `panda.svg` — white circle, eye patches
- `rocket.svg` — red circle, rocket shape
- `star.svg` — yellow circle, star shape

Each SVG should follow this structure (varying colors and shapes):
```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <circle cx="50" cy="50" r="48" fill="#COLOR"/>
  <!-- simple icon shapes here -->
</svg>
```

- [ ] **Step 2: Verify avatars render**

```bash
ls -la app/static/avatars/
python -c "
import os
avatars = os.listdir('app/static/avatars')
print(f'{len(avatars)} avatars found')
assert len(avatars) == 15, f'Expected 15, got {len(avatars)}'
for a in sorted(avatars):
    print(f'  {a}')
print('All avatars present')
"
```

Expected: 15 avatars listed, assertion passes.

- [ ] **Step 3: Commit**

```bash
git add .
git commit -m "feat: 15 SVG avatar images"
```

---

### Task 10: Full CSS Styling

**Files:**
- Modify: `app/static/css/style.css`

- [ ] **Step 1: Write the complete stylesheet**

Replace `app/static/css/style.css` with the full stylesheet. Design requirements:
- Color palette: Primary teal (#0d9488), warm accent (#f59e0b), backgrounds (#f5f7fa, white)
- System font stack, monospace for Morse code display
- Responsive centered layout with max-width: 800px
- Components to style:
  - `.navbar` — sticky top nav with brand, links, avatar
  - `.container` — centered content wrapper
  - `.auth-container`, `.auth-form` — centered auth forms
  - `.btn`, `.btn-primary`, `.btn-secondary`, `.btn-large`, `.btn-small` — button variants
  - `.form-group`, `.form-input`, `.form-error` — form elements
  - `.flash`, `.flash-success`, `.flash-error`, `.flash-info` — notification banners
  - `.avatar-grid`, `.avatar-option`, `.avatar-option.selected` — avatar picker grid
  - `.avatar-tiny`, `.avatar-large` — avatar size variants
  - `.landing`, `.landing-hero`, `.landing-features`, `.feature-card` — landing page
  - `.dashboard`, `.dashboard-header`, `.stats-row`, `.stat-card` — dashboard
  - `.lesson-grid`, `.lesson-card` — lesson listing
  - `.exercise-container`, `.question-card` — exercise wrapper
  - `.progress-bar`, `.progress-fill` — progress indicator
  - `.morse-display`, `.morse-large`, `.letter-display`, `.letter-large` — Morse/letter display
  - `.options-grid`, `.option-label`, `.option-text` — radio option cards
  - `.flashcard`, `.flashcard-inner`, `.flashcard-front`, `.flashcard-back` — CSS flip cards
  - `.results-container`, `.score-circle`, `.results-actions` — results page
  - `.reference-grid`, `.reference-card`, `.ref-letter`, `.ref-morse` — reference chart
  - `.profile-container`, `.profile-header` — profile page
  - `.skill-badge`, `.skill-beginner`, `.skill-intermediate`, `.skill-advanced` — level badges
  - `.activity-table` — recent activity table
  - `.morse-decoration`, `.morse-text`, `.morse-translation` — landing decoration

Key visual details:
- Flashcards use CSS 3D transform for flip animation (perspective, rotateY)
- Option labels highlight on hover, show selected state with border color
- Progress bar animates width with CSS transition
- Score circle is a large centered circle with the number inside
- Avatar grid is a flex-wrap grid, selected avatar gets a teal border ring
- All interactive elements have hover/focus states
- Mobile breakpoint at 600px: stack columns, reduce font sizes

- [ ] **Step 2: Verify styles load by running the app**

```bash
source venv/bin/activate
python run.py &
sleep 2
curl -s http://localhost:5000 | grep "style.css"
kill %1
```

Expected: HTML output contains a link to `style.css`.

- [ ] **Step 3: Commit**

```bash
git add .
git commit -m "feat: complete CSS styling with responsive design and animations"
```

---

### Task 11: Final Integration and README

**Files:**
- Create: `README.md`
- Verify: all tests pass end-to-end

- [ ] **Step 1: Run full test suite**

```bash
source venv/bin/activate
pytest tests/ -v
```

Expected: All tests pass (models: 4, morse_data: 13, auth: 7, exercises: 8, placement: 2, profile: 3 = ~37 tests).

- [ ] **Step 2: Create README.md**

`README.md`:
```markdown
# Morse Code Learner

A web app that teaches Morse code through interactive exercises. Built with Python and Flask.

## Features

- **5 Exercise Types:** Flashcards, Multiple Choice, Fill-in-the-Blank, Translate to Morse, Decode Morse
- **Placement Test:** 10-question assessment assigns Beginner, Intermediate, or Advanced level
- **XP & Streaks:** Earn points for correct answers, build daily streaks
- **Customizable Avatars:** Choose from 15 fun profile pictures
- **Morse Reference:** Always-accessible A-Z and 0-9 chart

## Quick Start

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open http://localhost:5000 in your browser.

## Running Tests

```bash
source venv/bin/activate
pytest tests/ -v
```

## Tech Stack

- Python 3 / Flask
- SQLite (via SQLAlchemy)
- Jinja2 templates
- Vanilla CSS and JavaScript
```

- [ ] **Step 3: Manual smoke test**

```bash
source venv/bin/activate
python run.py
```

Open http://localhost:5000 and verify:
1. Landing page loads with "Get Started" button
2. Signup creates account and shows placement test
3. Placement test scores and assigns level
4. Dashboard shows stats and lessons
5. Each exercise type works (flashcard, MC, fill-blank, translate, decode)
6. Profile page shows avatar selection
7. Morse reference chart displays correctly

- [ ] **Step 4: Final commit**

```bash
git add .
git commit -m "docs: README with setup instructions"
```
