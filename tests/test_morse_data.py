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
