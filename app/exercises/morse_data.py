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
