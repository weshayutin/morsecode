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
