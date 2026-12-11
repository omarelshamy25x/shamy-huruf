"""shamy-huruf: fold Arabic letters into one shape and build keys you can compare.

Arabic writes the same word several ways: hamza on a seat or on nothing, alef maqsura for a
final yeh, ta marbuta typed as heh, a tatweel stretching a letter for no reason. A search box
that compares raw strings misses all of it. This library folds those spellings to one shape and
builds the key you compare, store or dedupe on. It never changes the text it is given.

    >>> from shamy_huruf import fold, same
    >>> fold("\u0623\u062d\u0645\u062f")
    'احمد'
    >>> same("\u0625\u0628\u0631\u0627\u0647\u064a\u0645", "\u0627\u0628\u0631\u0627\u0647\u064a\u0645")
    True
"""

from __future__ import annotations

from ._fold import (
    ALEF_FORMS,
    DIACRITICS,
    LIGATURES,
    collapse_whitespace,
    dedupe,
    duplicates,
    fold,
    has_arabic,
    remove_diacritics,
    same,
    search_key,
)

__version__ = "0.1.2"

__all__ = [
    "fold",
    "search_key",
    "same",
    "dedupe",
    "duplicates",
    "remove_diacritics",
    "collapse_whitespace",
    "has_arabic",
    "ALEF_FORMS",
    "DIACRITICS",
    "LIGATURES",
]
