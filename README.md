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
