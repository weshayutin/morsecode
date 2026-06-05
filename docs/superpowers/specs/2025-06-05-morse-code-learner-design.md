# Morse Code Learner — Design Spec

**Date:** 2026-06-05
**Status:** Draft
**Project:** `/home/whayutin/git/PERSONAL_PROJECTS/LEV/morsecode`

## Overview

A Python/Flask web application that teaches Morse code through interactive exercises. The app supports all ages and skill levels, using a placement test to match learners to the right difficulty. Light gamification (XP, streaks, customizable avatars) keeps learners motivated.

## Key Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Audience | All ages | UI must be clear and welcoming for kids through adults |
| Progression | Placement test | Assess skill upfront, drop learners into the right level |
| Morse format | Visual only | Dots and dashes as text — no audio |
| Gamification | Light | Avatar, streaks, XP. No social/leaderboard features. |
| Auth | Required accounts | Email/password signup for progress tracking |
| Framework | Flask | Lightweight, flexible, good learning project |
| Rendering | Server-rendered Jinja2 | Simplest approach; minimal JS only where needed |
| Database | SQLite | Local-only deployment, no server infrastructure |
| Deployment | Local | Run on local machine for now |

## Architecture

### Tech Stack

- **Backend:** Python 3, Flask, Flask-Login, Flask-WTF
- **Database:** SQLite via SQLAlchemy ORM
- **Templating:** Jinja2
- **Frontend:** HTML/CSS with minimal vanilla JavaScript (flashcard flip, form validation)
- **CSS:** Custom CSS — clean, modern, responsive. No heavy framework.
- **Password hashing:** Werkzeug security utilities

### Project Structure

```
morsecode/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py            # SQLAlchemy models
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── routes.py        # Login, signup, logout
│   │   └── forms.py         # WTForms for auth
│   ├── main/
│   │   ├── __init__.py
│   │   ├── routes.py        # Dashboard, landing page
│   │   └── forms.py
│   ├── exercises/
│   │   ├── __init__.py
│   │   ├── routes.py        # Exercise pages, scoring
│   │   ├── forms.py
│   │   └── morse_data.py    # Morse code mappings and lesson definitions
│   ├── profile/
│   │   ├── __init__.py
│   │   └── routes.py        # Profile page, avatar selection
│   ├── placement/
│   │   ├── __init__.py
│   │   └── routes.py        # Placement test logic
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   ├── js/
│   │   │   └── app.js       # Minimal JS (flashcard flip, timers)
│   │   └── avatars/         # Pre-made avatar images
│   └── templates/
│       ├── base.html         # Base layout with nav
│       ├── auth/
│       │   ├── login.html
│       │   └── signup.html
│       ├── main/
│       │   ├── landing.html
│       │   └── dashboard.html
│       ├── exercises/
│       │   ├── flashcard.html
│       │   ├── multiple_choice.html
│       │   ├── fill_blank.html
│       │   ├── translate_morse.html
│       │   ├── decode_morse.html
│       │   └── results.html
│       ├── placement/
│       │   └── test.html
│       ├── profile/
│       │   └── profile.html
│       └── reference/
│           └── morse_chart.html
├── config.py                 # App configuration
├── run.py                    # Entry point
├── requirements.txt
└── README.md
```

## Data Model

### Users

| Column | Type | Notes |
|---|---|---|
| id | Integer, PK | Auto-increment |
| username | String(80) | Unique, required |
| email | String(120) | Unique, required |
| password_hash | String(256) | Werkzeug hashed |
| avatar_id | String(50) | Filename of selected avatar, default provided |
| xp_points | Integer | Starts at 0 |
| current_streak | Integer | Consecutive days with activity |
| longest_streak | Integer | All-time best streak |
| last_active_date | Date | For streak calculation |
| skill_level | String(20) | "beginner", "intermediate", "advanced" |
| placement_completed | Boolean | Whether placement test has been taken |
| created_at | DateTime | Account creation timestamp |

### UserProgress

| Column | Type | Notes |
|---|---|---|
| id | Integer, PK | Auto-increment |
| user_id | Integer, FK | References Users |
| lesson_id | String(50) | Identifies the lesson (e.g., "letters_a_to_f") |
| exercise_type | String(30) | "flashcard", "multiple_choice", "fill_blank", "translate", "decode" |
| score | Integer | Points earned on this attempt |
| max_score | Integer | Maximum possible points |
| completed_at | DateTime | When this attempt was finished |

### Lesson Structure (defined in code, not DB)

Lessons are defined in `morse_data.py` as Python data structures:

- **Beginner lessons:** Individual letter groups (A-F, G-L, M-R, S-Z), then numbers (0-9)
- **Intermediate lessons:** Common words (SOS, HELLO, HELP, etc.), short phrases
- **Advanced lessons:** Full sentences, mixed content, speed challenges

## Exercise Types

### 1. Flashcards

- Show a Morse pattern on the front of a card
- Learner clicks/taps to flip and see the English letter
- Self-paced, no scoring pressure
- Can filter by lesson group
- Awards 5 XP per card reviewed
- Minimal JS handles the flip animation

### 2. Multiple Choice

- Display a Morse code pattern
- Present 4 options (1 correct, 3 distractors)
- Distractors are pulled from the same lesson group to keep difficulty appropriate
- Immediate visual feedback: green for correct, red for incorrect
- Awards 10 XP per correct answer
- Standard HTML form submission, server validates

### 3. Fill in the Blank

- Show an English word with one or more letters replaced by their Morse code equivalent
- Example: `H [.-] L L O` — learner types "E"
- Text input field, server validates the answer
- Awards 15 XP per correct answer
- Difficulty scales: beginners get 1 blank, advanced get multiple

### 4. Translate to Morse (Writing)

- Given an English letter, word, or sentence
- Learner types the Morse code using `.` (dot) and `-` (dash)
- Letters separated by spaces, words separated by `/`
- Server-side validation with tolerance for extra whitespace
- Awards 20 XP per correct answer
- Beginners translate single letters, advanced translate sentences

### 5. Decode Morse

- Given a Morse code sequence
- Learner types the English translation
- Case-insensitive validation
- Awards 20 XP per correct answer
- Reverse of exercise 4, same difficulty scaling

## Placement Test

- 10 questions presented on first login
- Mix of exercise types: 3 multiple choice, 3 decode, 2 fill-blank, 2 translate
- Questions span beginner through advanced difficulty
- Scoring determines skill level:
  - **Beginner** (0-3 correct): Start with individual letters
  - **Intermediate** (4-7 correct): Start with common words and phrases
  - **Advanced** (8-10 correct): Start with sentences and mixed exercises
- Results stored in user profile
- Can be retaken anytime from the profile/settings page
- Retaking updates the user's skill_level

## Gamification

### XP System

| Action | XP |
|---|---|
| Flashcard review (per card) | +5 |
| Multiple choice correct | +10 |
| Fill-in-the-blank correct | +15 |
| Translate to Morse correct | +20 |
| Decode Morse correct | +20 |
| Lesson completion bonus | +50 |

### Streaks

- A streak increments for each consecutive day with at least one completed exercise
- Displayed on the dashboard as current streak and longest streak
- Resets to 0 if a day is missed
- Streak calculation happens on login: compare `last_active_date` to today

### Avatars

- 15-20 pre-made avatar images stored in `app/static/avatars/`
- Themes: animals (fox, owl, cat, dog, bear), characters (robot, astronaut, ninja, wizard), abstract shapes
- Users select one at signup via a clickable grid
- Changeable anytime from the profile page
- Avatar appears on dashboard, nav bar, and profile page
- No user uploads — selection only

## Pages

### 1. Landing Page (`/`)
- Welcome message, brief description of the app
- Login and signup buttons
- Morse code visual decoration/theming

### 2. Signup (`/signup`)
- Form: username, email, password, confirm password
- Avatar selection grid below the form
- Validation with helpful error messages
- Redirects to placement test on success

### 3. Login (`/login`)
- Form: email, password
- Redirects to dashboard on success

### 4. Placement Test (`/placement`)
- Shown on first login (if `placement_completed` is False)
- 10 questions shown one at a time (one per page, "Next" button advances)
- Submit button shows results and assigned level
- "Continue to Dashboard" button after completion

### 5. Dashboard (`/dashboard`)
- Avatar and username greeting ("Hello, Lev!")
- XP total and current skill level
- Streak counter (current and longest)
- Progress overview: completion percentage per lesson group
- Quick-start buttons: "Continue where you left off" and "Practice" per exercise type
- Link to Morse reference chart

### 6. Lessons (`/lessons`)
- Grid/list of lesson groups organized by level
- Visual indicators: locked (above current level), available, completed
- Click to see available exercises within a lesson

### 7. Exercise Page (`/exercise/<type>/<lesson_id>`)
- Renders the appropriate exercise template based on type
- Shows question count and progress within the set (e.g., "Question 3 of 10")
- Submit answer, get immediate feedback
- "Next" button to advance
- Running score displayed

### 8. Results (`/results`)
- Score summary: X out of Y correct
- XP earned this session
- Streak update notification if applicable
- Buttons: "Try Again", "Next Lesson", "Back to Dashboard"

### 9. Profile (`/profile`)
- Current avatar (click to change)
- Stats: total XP, current streak, longest streak, account age
- Skill level with option to retake placement test
- Exercise history / recent activity

### 10. Morse Reference (`/reference`)
- Full A-Z alphabet with Morse equivalents
- Numbers 0-9
- Common punctuation
- Always accessible from the nav bar (even during exercises)

## Visual Design

- **Color palette:** Friendly, accessible — a primary blue/teal with warm accents. High contrast for readability.
- **Typography:** Clean sans-serif (system fonts). Large, readable Morse code display using monospace for dot/dash patterns.
- **Layout:** Centered content, max-width container. Responsive for tablet/phone but desktop-first.
- **Tone:** Encouraging, not childish. Works for a 10-year-old and a 40-year-old. Think "friendly textbook" not "cartoon game."
- **Nav bar:** Logo/app name, links to Dashboard, Lessons, Reference, Profile. Avatar thumbnail in nav.
- **Morse display:** Dots and dashes rendered large and clear, with consistent spacing. Monospace font for code patterns.

## Error Handling

- Form validation errors shown inline below fields
- Flash messages for success/error notifications (Flask flash system)
- 404 and 500 custom error pages
- Exercise answers validated server-side with tolerance for whitespace/case
- Session expiration redirects to login with flash message

## Security

- Werkzeug password hashing (pbkdf2:sha256)
- CSRF protection via Flask-WTF on all forms
- Flask-Login session management with `@login_required` on protected routes
- Input sanitization on all user-submitted text
- SECRET_KEY loaded from config (not hardcoded)

## Out of Scope (for v1)

- Audio playback of Morse code
- Social features (leaderboards, friends, sharing)
- Timed speed drills
- Mobile native app
- Deployment to cloud
- Password reset via email
- OAuth / social login
- Unlockable avatar items or cosmetic progression
