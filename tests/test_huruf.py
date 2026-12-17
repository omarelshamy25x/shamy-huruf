"""Tests for the letter folding, the search key and the dedupe helpers."""

import os
import subprocess
import sys

import pytest

import shamy_huruf
from shamy_huruf import (
    collapse_whitespace,
    dedupe,
    duplicates,
    fold,
    has_arabic,
    remove_diacritics,
    same,
    search_key,
)

from shamy_huruf._fold import ALEF_FORMS, LIGATURES

ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def _run(*args, **kwargs):
    """Run the CLI as UTF-8 in both directions, whatever the platform default is."""
    kwargs.pop("text", None)
    return subprocess.run(*args, env=ENV, encoding="utf-8", errors="replace", **kwargs)


# --- folding ---------------------------------------------------------------


@pytest.mark.parametrize(
    "written, folded",
    [
        ("\u0623\u062d\u0645\u062f", "احمد"),
        ("\u0625\u0628\u0631\u0627\u0647\u064a\u0645", "ابراهيم"),
        ("\u0622\u0645\u0646", "امن"),
        ("\u0645\u064f\u062d\u064e\u0645\u064e\u0651\u062f", "محمد"),
        ("\u0645\u0635\u0637\u0641\u0649", "مصطفي"),
        ("\u0645\u062f\u0631\u0633\u0629", "مدرسه"),
        ("\u0643\u062a\u0627\u0628\u0640", "كتاب"),
        ("\u0645\u0633\u0624\u0648\u0644", "مسوول"),
        ("\u0634\u0627\u0637\u0626", "شاطي"),
        ("\ufefb", "لا"),
        ("\u0661\u0662\u0663", "123"),
        ("\u06f1\u06f2\u06f3", "123"),
    ],
)
def test_a_spelling_folds_to_the_shape_a_reader_hears(written, folded):
    assert fold(written) == folded


@pytest.mark.parametrize(
    "forms, expected, minimum_forms",
    [(ALEF_FORMS, "ا", 6), (LIGATURES, "لا", 4)],
    ids=["alef", "lam-alef"],
)
def test_fold_covers_all_table_entries(forms, expected, minimum_forms):
    # Iterating the table alone would silently drop a case if an entry disappeared.
    assert len(set(forms)) >= minimum_forms
    for form in forms:
        assert fold(form) == expected, "U+%04X" % ord(form)


def test_two_spellings_of_one_word_fold_together():
    assert fold("أحمد") == fold("احمد")


@pytest.mark.parametrize(
    "control",
    list(
        "\u200b\u200c\u200d\u200e\u200f"
        "\u202a\u202b\u202c\u202d\u202e"
        "\u2066\u2067\u2068\u2069\ufeff"
    ),
)
def test_fold_drops_invisible_controls_anywhere_in_a_word(control):
    assert fold(control + "أح" + control + "مد" + control) == fold("أحمد") == "احمد"
    assert remove_diacritics(control) == control


def test_fold_removes_controls_before_composing_hamza():
    assert fold("ا\u200b\u0654", hamza_to_alef=False) == "أ"


def test_search_keys_still_treat_invisible_controls_as_separators():
    assert same("أحمد", "أحمد\u200b") is True
    assert dedupe(["أحمد", "أحمد\u200b"]) == ["أحمد"]
    assert search_key("أحمد\u200bعلي") == "احمد علي"
    assert search_key("أحمد\u200bعلي", keep_spaces=False) == "احمدعلي"


def test_the_marks_can_be_stripped_without_folding_the_letters():
    assert remove_diacritics("مُحَمَّد") == "محمد"
    assert remove_diacritics("كتابـ") == "كتاب"
    assert remove_diacritics("أحمد") == "أحمد"


def test_the_extended_a_marks_are_stripped_without_removing_letters():
    marks = "\u08f0\u08f1\u08f2"
    assert remove_diacritics("ب" + marks) == "ب"
    assert fold("ب" + marks) == "ب"
    assert remove_diacritics("\u08a0") == "\u08a0"
    assert all(remove_diacritics(chr(codepoint)) == "" for codepoint in range(0x08D3, 0x08E2))
    assert all(remove_diacritics(chr(codepoint)) == "" for codepoint in range(0x08E3, 0x0900))
    assert remove_diacritics("\u08e2") == "\u08e2"


def test_ta_marbuta_can_stay_distinct():
    assert fold("مدرسة", ta_marbuta_to_ha=False) == "مدرسة"
    assert fold("مدرسة") == "مدرسه"


def test_the_hamza_forms_can_stay_distinct():
    assert fold("أحمد", hamza_to_alef=False) == "أحمد"


def test_the_persian_and_urdu_forms_fold_to_the_arabic_letters():
    assert same("کتاب", "كتاب")
    assert same("ہ", "ه")
    assert same("ے", "ي")
    assert same("ں", "ن")


def test_the_presentation_forms_fold_to_the_normal_letters():
    assert fold("ﻣﺤﻤﺪ") == "محمد"
    assert same("ﻣﺤﻤﺪ", "محمد")
    assert fold("ﻻ") == "لا"
    assert fold("ﻷ", hamza_to_alef=False) == "لأ"
    assert fold("Latin Ａ ①") == "Latin Ａ ①"
    assert fold("123") == "123"


def test_the_persian_and_urdu_forms_still_fold_when_the_hamza_is_kept():
    assert fold("کتاب", hamza_to_alef=False) == "كتاب"
    assert fold("ہے", hamza_to_alef=False) == "هي"
    assert fold("أحمد", hamza_to_alef=False) == "أحمد"


def test_letters_with_no_arabic_counterpart_stay_as_they_are():
    # Peh, tcheh, jeh and gaf are different letters, not spellings of beh,
    # jeem, zain and kaf, so folding them would match different words.
    assert fold("پچژگ") == "پچژگ"


def test_alef_maqsura_still_folds_when_the_hamza_is_kept():
    assert fold("مصطفى", hamza_to_alef=False) == "مصطفي"


def test_digits_can_be_left_as_they_are():
    assert fold("\u0661\u0662\u0663", digits_to_ascii=False) == "\u0661\u0662\u0663"


def test_latin_text_passes_through_folding():
    assert fold("hello world") == "hello world"


def test_has_arabic_sees_letters_and_not_latin():
    assert has_arabic("\u0645\u0631\u062d\u0628\u0627")
    assert not has_arabic("hello 123")


def test_has_arabic_does_not_count_marks_that_fold_away():
    # A bare tatweel and a lone isolated fathatan are marks, not letters: nothing
    # letter-like survives folding (the isolated fathatan NFKC-decomposes to a space plus
    # a fathatan, so the fold result is a bare space, not an empty string), and the search
    # key is empty. has_arabic must say no to all of them.
    for mark in ("\u0640", "\ufe70", "\u064e"):
        assert not has_arabic(mark)
        assert not has_arabic(fold(mark))
        assert search_key(mark) == ""


def test_has_arabic_sees_supplement_and_extended_letters_that_survive_folding():
    # U+0750 is ARABIC LETTER BEH WITH THREE DOTS HORIZONTALLY BELOW (Arabic Supplement);
    # U+08A0 is ARABIC LETTER BEH WITH SMALL V BELOW (Arabic Extended-A). Both survive
    # fold(), so has_arabic must say yes to both.
    for letter in ("\u0750", "\u08a0"):
        assert has_arabic(letter)
        assert fold(letter) == letter


def test_has_arabic_keeps_treating_digits_as_not_letters():
    assert not has_arabic("\u0660\u0661\u0662")
    assert not has_arabic("\u06f0\u06f1\u06f2")


# --- the key ---------------------------------------------------------------


def test_the_key_drops_punctuation_and_extra_space():
    assert search_key("  \u0645\u062d\u0645\u062f\u064c   \u0639\u0644\u064a  ") == "محمد علي"


def test_the_key_can_be_one_run_of_characters():
    assert search_key("محمد علي!", keep_spaces=False) == "محمدعلي"


def test_the_key_is_lowercase_for_latin_text():
    assert search_key("Hello World") == "hello world"


def test_same_compares_the_keys():
    assert same("إبراهيم", "ابراهيم")
    assert not same("احمد", "محمد")


def test_the_key_rejects_a_non_string():
    with pytest.raises(TypeError):
        search_key(42)


@pytest.mark.parametrize(
    "function, name",
    [
        (fold, "fold"),
        (remove_diacritics, "remove_diacritics"),
        (collapse_whitespace, "collapse_whitespace"),
        (has_arabic, "has_arabic"),
        (search_key, "search_key"),
    ],
)
@pytest.mark.parametrize("bad", [None, 5, b"x"])
def test_a_non_string_names_the_function_that_was_called(function, name, bad):
    with pytest.raises(TypeError) as caught:
        function(bad)
    assert name in str(caught.value)
    assert type(bad).__name__ in str(caught.value)


@pytest.mark.parametrize("bad", [None, 5, b"x"])
def test_same_names_itself_and_the_wrong_argument(bad):
    with pytest.raises(TypeError) as caught:
        same(bad, "محمد")
    assert "same()" in str(caught.value)
    assert "first argument" in str(caught.value)
    assert type(bad).__name__ in str(caught.value)
    with pytest.raises(TypeError) as caught:
        same("محمد", bad)
    assert "same()" in str(caught.value)
    assert "second argument" in str(caught.value)
    assert type(bad).__name__ in str(caught.value)


@pytest.mark.parametrize("function, name", [(dedupe, "dedupe"), (duplicates, "duplicates")])
@pytest.mark.parametrize("bad", [None, 5])
def test_a_non_iterable_names_the_function_that_was_called(function, name, bad):
    with pytest.raises(TypeError) as caught:
        function(bad)
    assert name in str(caught.value)
    assert "iterable" in str(caught.value)
    assert type(bad).__name__ in str(caught.value)


def test_collapse_whitespace_leaves_one_space():
    assert collapse_whitespace("  a   b \n c ") == "a b c"


# --- dedupe ----------------------------------------------------------------


def test_dedupe_keeps_the_first_spelling_and_the_order():
    items = ["محمد", "احمد", "مُحَمَّد", "أحمد", "علي"]
    assert dedupe(items) == ["محمد", "احمد", "علي"]


def test_duplicates_reports_what_was_dropped_and_what_was_kept():
    items = ["محمد", "احمد", "مُحَمَّد", "أحمد"]
    assert duplicates(items) == [("محمد", "مُحَمَّد"), ("احمد", "أحمد")]


def test_a_custom_key_can_be_used():
    assert dedupe(["A", "a", "B"], key=lambda item: item.lower()) == ["A", "B"]


def test_dedupe_of_an_empty_list_is_empty():
    assert dedupe([]) == []
    assert duplicates([]) == []


# --- the package -----------------------------------------------------------


def test_the_docstring_examples_run():
    import doctest

    failures = doctest.testmod(shamy_huruf)
    assert failures.failed == 0


def test_the_version_is_declared():
    assert shamy_huruf.__version__ == "0.2.0"


# --- command line ----------------------------------------------------------


def test_the_cli_folds_by_default():
    out = _run([sys.executable, "-m", "shamy_huruf", "\u0623\u062d\u0645\u062f"], capture_output=True, check=True)
    assert out.stdout.strip() == "احمد"


def test_the_cli_prints_the_key():
    out = _run([sys.executable, "-m", "shamy_huruf", "--key", "محمد, علي"], capture_output=True, check=True)
    assert out.stdout.strip() == "محمد علي"


def test_the_cli_writes_the_arabic_digits_as_ascii_by_default():
    out = _run([sys.executable, "-m", "shamy_huruf", "١٢٣٤"], capture_output=True, check=True)
    assert out.stdout.strip() == "1234"


def test_the_cli_can_keep_the_digits():
    out = _run([sys.executable, "-m", "shamy_huruf", "--keep-digits", "١٢٣"], capture_output=True, check=True)
    assert out.stdout.strip() == "١٢٣"


def test_the_cli_keeps_the_digits_in_text_with_letters():
    """The flag is for names and keys that carry numerals, not only for bare numbers."""
    out = _run([sys.executable, "-m", "shamy_huruf", "--keep-digits", "أحمد ٢٠٢٤"],
               capture_output=True, check=True)
    assert out.stdout.strip() == "احمد ٢٠٢٤"


def test_the_cli_can_keep_ta_marbuta():
    out = _run([sys.executable, "-m", "shamy_huruf", "--keep-ta-marbuta", "مدرسة"], capture_output=True, check=True)
    assert out.stdout.strip() == "مدرسة"


def test_the_cli_still_folds_persian_and_urdu_forms_when_keeping_hamza():
    out = _run([sys.executable, "-m", "shamy_huruf", "--keep-hamza", "کتاب"], capture_output=True, check=True)
    assert out.stdout.strip() == "كتاب"


def test_same_exits_zero_for_two_spellings_of_one_word():
    out = _run([sys.executable, "-m", "shamy_huruf", "--same", "أحمد", "احمد"], capture_output=True)
    assert out.returncode == 0


def test_same_exits_one_for_two_different_words():
    out = _run([sys.executable, "-m", "shamy_huruf", "--same", "أحمد", "محمد"], capture_output=True)
    assert out.returncode == 1


def test_the_cli_dedupes_standard_input():
    out = _run([sys.executable, "-m", "shamy_huruf", "--dedupe"],
               input="محمد\nأحمد\nمُحَمَّد\n", capture_output=True, check=True)
    assert out.stdout.splitlines() == ["محمد", "أحمد"]


def test_the_cli_reports_duplicates():
    out = _run([sys.executable, "-m", "shamy_huruf", "--duplicates"],
               input="محمد\nأحمد\nمُحَمَّد\n", capture_output=True, check=True)
    assert out.stdout.strip() == "محمد <- مُحَمَّد"


def test_the_cli_rejects_dedupe_with_duplicates():
    out = _run([sys.executable, "-m", "shamy_huruf", "--dedupe", "--duplicates"],
               input="أحمد\nاحمد\n", capture_output=True)
    assert out.returncode == 2
    assert "--dedupe" in out.stderr and "--duplicates" in out.stderr


@pytest.mark.parametrize("keep_flag", ["--keep-hamza", "--keep-ta-marbuta", "--keep-digits"])
@pytest.mark.parametrize(
    "mode, words, stdin",
    [
        ("--key", ["أحمد"], None),
        ("--same", ["أحمد", "احمد"], None),
        ("--dedupe", [], "مدرسة\nمدرسه\n"),
        ("--duplicates", [], "مدرسة\nمدرسه\n"),
    ],
)
def test_the_cli_rejects_keep_flags_in_modes_that_ignore_them(keep_flag, mode, words, stdin):
    out = _run(
        [sys.executable, "-m", "shamy_huruf", mode, keep_flag, *words],
        input=stdin,
        capture_output=True,
    )
    assert out.returncode == 2
    assert f"{keep_flag} cannot be used with {mode}" in out.stderr
    assert out.stdout == ""


def test_the_cli_strips_marks_only():
    out = _run([sys.executable, "-m", "shamy_huruf", "--strip", "مُحَمَّد"], capture_output=True, check=True)
    assert out.stdout.strip() == "محمد"


def test_the_cli_folds_text_piped_in():
    out = _run([sys.executable, "-m", "shamy_huruf"], input="مُحَمَّد\n", capture_output=True, check=True)
    assert out.stdout.strip() == "محمد"


def test_the_cli_refuses_empty_standard_input_for_dedupe():
    out = _run([sys.executable, "-m", "shamy_huruf", "--dedupe"], input="\n   \n", capture_output=True)
    assert out.returncode == 2
    assert "nothing on standard input" in out.stderr
    assert out.stdout == ""


def test_the_cli_asks_for_two_words_with_same():
    out = _run([sys.executable, "-m", "shamy_huruf", "--same", "أحمد"], capture_output=True)
    assert out.returncode == 2
    assert "--same takes exactly two arguments" in out.stderr


def test_the_cli_refuses_text_that_is_only_spaces():
    out = _run([sys.executable, "-m", "shamy_huruf", "   "], capture_output=True)
    assert out.returncode == 2
    assert "nothing to work on" in out.stderr
    assert out.stdout == ""
