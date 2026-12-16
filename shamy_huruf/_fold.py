"""Folding Arabic letters into one shape, and turning a string into a search key.

Arabic writes the same word several ways. Hamza sits on a seat or on nothing, alef maqsura and
yeh are drawn the same in Egypt, ta marbuta is typed as heh at the end of a word, and a
ligature or a tatweel can appear in the middle of a letter for no reason at all. A search box
that compares raw strings misses all of that.

Folding is lossy on purpose: it throws away the distinctions a reader does not hear. The key
built from it is what you compare, store or dedupe on. The original text is never touched.
"""

from __future__ import annotations

import re
import unicodedata

#: Six forms fold to bare alef: madda, hamza above and below, wasla,
#: and wavy hamza above and below.
ALEF_FORMS = "\u0622\u0623\u0625\u0671\u0672\u0673"

#: The letters that fold to a yeh: alef maqsura, and the two hamza seats on a yeh.
YEH_FORMS = "\u0649\u0626\u06cc"

#: The letters that fold to a waw: hamza on waw.
WAW_FORMS = "\u0624"

#: Persian and Urdu letter forms that mean the same as an Arabic letter, folded to that
#: letter: kaf, heh goal, yeh barree and noon ghunna. Letters with no Arabic counterpart
#: (peh, tcheh, jeh, gaf) are deliberately absent, so different words never fold together.
PERSIAN_URDU_FORMS = {
    "\u06a9": "\u0643",
    "\u06c1": "\u0647",
    "\u06d2": "\u064a",
    "\u06ba": "\u0646",
}

#: The ligatures that stand for two letters, mapped to the two letters.
LIGATURES = {
    "\ufefb": "\u0644\u0627",
    "\ufefc": "\u0644\u0623",
    "\ufef5": "\u0644\u0622",
    "\ufef7": "\u0644\u0625",
}

#: Marks that carry no letter: the short vowels, the Quranic annotation marks, the superscript
#: alef, and the tatweel that is only there to stretch a word.
DIACRITICS = (
    "\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0653\u0654\u0655\u0656\u0657\u0658"
    "\u0659\u065a\u065b\u065c\u065d\u065e\u065f\u0670\u06d6\u06d7\u06d8\u06d9\u06da\u06db"
    "\u06dc\u06dd\u06de\u06df\u06e0\u06e1\u06e2\u06e3\u06e4\u06e5\u06e6\u06e7\u06e8\u06e9"
    "\u06ea\u06eb\u06ec\u06ed\u0610\u0611\u0612\u0613\u0614\u0615\u0616\u0617\u0618\u0619"
    "\u061a\u0640"
    "\u08d3\u08d4\u08d5\u08d6\u08d7\u08d8\u08d9\u08da\u08db\u08dc\u08dd\u08de\u08df\u08e0\u08e1"
    "\u08e3\u08e4\u08e5\u08e6\u08e7\u08e8\u08e9\u08ea\u08eb\u08ec\u08ed\u08ee\u08ef"
    "\u08f0\u08f1\u08f2\u08f3\u08f4\u08f5\u08f6\u08f7\u08f8\u08f9\u08fa\u08fb\u08fc\u08fd\u08fe\u08ff"
)

_DIACRITICS_RE = re.compile("[%s]" % re.escape(DIACRITICS))
_INVISIBLE_CONTROLS_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
_WHITESPACE_RE = re.compile(r"\s+")

#: The letter ranges the folder knows, in order: the base Arabic block (hamza through
#: ghain, then feh through yeh, skipping the marks between them), the letters after the
#: digits and the Persian/Urdu forms, the Arabic Supplement block, the letter half of
#: Arabic Extended-A (U+08A0-U+08D2; the rest are Quranic annotation marks that already
#: sit in ``DIACRITICS``), and the presentation forms of letters. The presentation forms
#: of marks (U+FE70-U+FE7F) are deliberately absent.
_ARABIC_LETTER_RANGES = (
    (0x0621, 0x063A),
    (0x0641, 0x064A),
    (0x066E, 0x06D3),
    (0x06FA, 0x06FC),
    (0x0750, 0x077F),
    (0x08A0, 0x08D2),
    (0xFB50, 0xFDFD),
    (0xFE80, 0xFEFC),
)


def _build_arabic_letter_re() -> "re.Pattern[str]":
    """Compile the Arabic-letter test from the named ranges, minus the marks.

    The exclusion is derived from ``DIACRITICS`` itself, so a mark added there can never be
    counted as a letter again. This is what keeps ``has_arabic`` and ``fold`` in step: the
    tatweel, the harakat and the Quranic marks sit inside otherwise-letter ranges, and the
    subtraction drops them without a second list that could drift.
    """
    marks = frozenset(DIACRITICS)
    letters = "".join(
        chr(c)
        for lo, hi in _ARABIC_LETTER_RANGES
        for c in range(lo, hi + 1)
        if chr(c) not in marks
    )
    return re.compile("[%s]" % re.escape(letters))


#: Every Arabic letter the folder knows, used to decide whether a string is worth folding.
_ARABIC_LETTER_RE = _build_arabic_letter_re()

_ASCII_DIGITS = "0123456789"
_ARABIC_DIGITS = "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
_PERSIAN_DIGITS = "\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9"


def _require_str(text, function, argument="text"):
    """Raise a TypeError naming the public function when ``text`` is not a str."""
    if not isinstance(text, str):
        raise TypeError(
            "%s() expects a str for %s, got %s" % (function, argument, type(text).__name__)
        )


def _require_iterable(items, function):
    """Raise a TypeError naming the public function when ``items`` is not iterable."""
    try:
        iter(items)
    except TypeError:
        raise TypeError(
            "%s() expects an iterable for items, got %s" % (function, type(items).__name__)
        ) from None


def has_arabic(text: str) -> bool:
    """True when ``text`` contains at least one Arabic letter."""
    _require_str(text, "has_arabic")
    return bool(_ARABIC_LETTER_RE.search(text))


def remove_diacritics(text: str) -> str:
    """Remove the short vowels, the Quranic marks and the tatweel.

    A tatweel is a stretching character with no sound, so it goes with them. Letters are kept.
    """
    _require_str(text, "remove_diacritics")
    return _DIACRITICS_RE.sub("", text)


def fold(
    text: str,
    ta_marbuta_to_ha: bool = True,
    hamza_to_alef: bool = True,
    digits_to_ascii: bool = True,
) -> str:
    """Reduce every letter to the shape a reader hears.

    By default the alef forms become a bare alef, alef maqsura and hamza on yeh become yeh,
    hamza on waw becomes waw, ta marbuta becomes heh (that is how it is said at the end of a
    word in Egyptian Arabic), the ligatures are spelled out and the diacritics go. Set
    ``ta_marbuta_to_ha=False`` to keep the ta marbuta distinct, which matters when the word is
    being read rather than searched, and ``hamza_to_alef=False`` to keep the hamza forms.

    Common zero-width and bidirectional controls (U+200B to U+200F, U+202A to U+202E,
    U+2066 to U+2069 and U+FEFF) are removed even inside words. Keep the original for
    display, since a bidi isolate may be deliberate in mixed-direction text.
    """
    _require_str(text, "fold")
    text = _INVISIBLE_CONTROLS_RE.sub("", text)
    return _fold_letters(text, ta_marbuta_to_ha, hamza_to_alef, digits_to_ascii)


def _fold_letters(
    text: str, ta_marbuta_to_ha: bool, hamza_to_alef: bool, digits_to_ascii: bool
) -> str:
    out = unicodedata.normalize("NFC", text)
    out = "".join(
        unicodedata.normalize("NFKC", char)
        if "\ufb50" <= char <= "\ufdff" or "\ufe70" <= char <= "\ufeff" else char
        for char in out
    )
    for ligature, spelled in LIGATURES.items():
        out = out.replace(ligature, spelled)
    out = remove_diacritics(out)
    if hamza_to_alef:
        for char in ALEF_FORMS:
            out = out.replace(char, "\u0627")
        for char in YEH_FORMS:
            out = out.replace(char, "\u064a")
        for char in WAW_FORMS:
            out = out.replace(char, "\u0648")
    else:
        out = out.replace("\u0649", "\u064a")
    for char, folded in PERSIAN_URDU_FORMS.items():
        out = out.replace(char, folded)
    if ta_marbuta_to_ha:
        out = out.replace("\u0629", "\u0647")
    if digits_to_ascii:
        for source in (_ARABIC_DIGITS, _PERSIAN_DIGITS):
            for index, char in enumerate(source):
                out = out.replace(char, _ASCII_DIGITS[index])
    return out


def search_key(text: str, keep_spaces: bool = True) -> str:
    """Build the key two spellings of the same word share.

    The letters are folded and lowercased. Everything else except digits becomes a space,
    including punctuation and invisible controls. With ``keep_spaces`` the words
    stay apart; without it the key is one run of characters, which is what you want for
    comparing a single word.
    """
    if not isinstance(text, str):
        raise TypeError("search_key() expects a str, got %s" % type(text).__name__)
    # Keep controls here so they still separate words like punctuation.
    folded = _fold_letters(
        text, ta_marbuta_to_ha=True, hamza_to_alef=True, digits_to_ascii=True
    ).casefold()
    chars = [char if char.isalnum() else " " for char in folded]
    joined = "".join(chars)
    if not keep_spaces:
        return _WHITESPACE_RE.sub("", joined)
    return _WHITESPACE_RE.sub(" ", joined).strip()


def same(a: str, b: str) -> bool:
    """True when two spellings fold to the same search key."""
    _require_str(a, "same", "its first argument")
    _require_str(b, "same", "its second argument")
    return search_key(a) == search_key(b)


def collapse_whitespace(text: str) -> str:
    """Squeeze every run of whitespace to one space and strip the ends."""
    _require_str(text, "collapse_whitespace")
    return _WHITESPACE_RE.sub(" ", text).strip()


def dedupe(items, key=None) -> list:
    """Drop later items whose key matches an earlier one, keeping the first spelling.

    ``key`` defaults to :func:`search_key`. Order is preserved, and the first spelling of each
    key wins, which is the one a reader saw first.
    """
    _require_iterable(items, "dedupe")
    key = key or search_key
    seen = set()
    kept = []
    for item in items:
        marker = key(item)
        if marker in seen:
            continue
        seen.add(marker)
        kept.append(item)
    return kept


def duplicates(items, key=None) -> list:
    """Return the items that repeat an earlier one, as ``(kept, repeated)`` pairs.

    This is the report :func:`dedupe` cannot give: what it would throw away, and which spelling
    it kept instead.
    """
    _require_iterable(items, "duplicates")
    key = key or search_key
    first: dict = {}
    found = []
    for item in items:
        marker = key(item)
        if marker in first:
            found.append((first[marker], item))
        else:
            first[marker] = item
    return found
