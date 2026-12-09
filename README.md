# shamy-huruf

[![PyPI version](https://img.shields.io/pypi/v/shamy-huruf.svg)](https://pypi.org/project/shamy-huruf/)
[![Python versions](https://img.shields.io/pypi/pyversions/shamy-huruf.svg)](https://pypi.org/project/shamy-huruf/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![tests](https://github.com/omarelshamy25x/shamy-huruf/actions/workflows/tests.yml/badge.svg)](https://github.com/omarelshamy25x/shamy-huruf/actions/workflows/tests.yml)
[![docs](https://img.shields.io/badge/docs-shamy%20hub-d7613c)](https://omarelshamy25x.github.io/shamy/)

Fold Arabic spellings into one shape, and build keys you can compare.

توحيد كتابة الكلمة العربية في صورة واحدة، وبناء مفتاح بحث تقارن به وتخزّن عليه.

Arabic writes the same word several ways. Hamza sits on a seat or on nothing, alef maqsura is
drawn for a final yeh in Egypt, ta marbuta gets typed as heh at the end of a word, and a
tatweel stretches a letter for no reason. A search box or a duplicate check that compares raw
strings misses every one of those. This library folds them to one shape and builds the key you
compare, store or dedupe on. It never changes the text it is given.

```python
>>> from shamy_huruf import fold, same, search_key, dedupe
>>> fold("أحمد")
'احمد'
>>> fold("مُحَمَّد")
'محمد'
>>> same("إبراهيم", "ابراهيم")
True
>>> search_key("  محمدٌ   علي  ")
'محمد علي'
>>> dedupe(["محمد", "أحمد", "مُحَمَّد", "علي"])
['محمد', 'أحمد', 'علي']
```

Pure Python, no dependencies, no network. Python 3.8 and up.

## Install

```
pip install shamy-huruf
```

The other libraries in this family: shamy-arabic-nlp (normalization and Arabizi), shamy-huruf (spelling folding), shamy-tashkeel (vowel marks), shamy-tashih (typo repair), shamy-tarqim (punctuation), shamy-taqsim (clitics), shamy-arqam (digits and numbers), shamy-hijri (Umm al-Qura dates), shamy-waqt (relative time), shamy-jadwal (tables).

## What it does

`fold(text)` reduces every letter to the shape a reader hears: the alef forms (`أ إ آ ٱ`) to a
bare alef, alef maqsura and hamza on yeh to yeh, hamza on waw to waw, ta marbuta to heh, the
ligatures spelled out, the diacritics and the tatweel removed, and the Arabic and Persian
digits written as ASCII. Two flags keep a distinction you may need: `ta_marbuta_to_ha=False`
and `hamza_to_alef=False`.

`remove_diacritics(text)` does only the marks and the tatweel, leaving the letters as written.

`search_key(text)` folds, lowercases, turns everything that is not a letter or a digit into a
space and squeezes the spaces. That is the string to index or compare.
`search_key(text, keep_spaces=False)` gives one run of characters, for comparing a single word.

`same(a, b)` compares two keys. `dedupe(items)` drops later items whose key repeats an earlier
one and keeps the first spelling, so the order a reader saw survives. `duplicates(items)`
returns the `(kept, repeated)` pairs instead, which is the report of what a dedupe would throw
away.

`collapse_whitespace(text)` and `has_arabic(text)` are the small helpers you end up needing.

`fold`, `remove_diacritics`, `collapse_whitespace` and `search_key` require `str` input.
Other types, including `bytes`, raise `TypeError` naming the function and the received type.

## What it does not do

- **Folding is lossy and that is the point.** `مدرسة` and `مدرسه` fold together, and so do
  words that genuinely differ in a hamza a reader would notice. If the distinction matters,
  keep it with the flags, or compare the original text as well as the key.
- **It does not stem or find roots.** `كتاب` and `كتب` stay different. Root extraction is a
  different job with its own dictionaries.
- **It does not transliterate.** Arabizi (`3aref`, `7aga`) is a separate problem; nothing here
  reads Latin letters as Arabic sounds.

## Command line

```
shamy-huruf "أحمد"                  # fold the letters
shamy-huruf --key "أحمد علي"         # the search key
shamy-huruf --same "أحمد" "احمد"     # exit 0 when they fold alike, 1 when they do not
shamy-huruf --strip "مُحَمَّد"        # marks and tatweel only
shamy-huruf --keep-ta-marbuta "مدرسة"
shamy-huruf --keep-hamza "أحمد"
shamy-huruf --dedupe < names.txt    # one line per key
shamy-huruf --duplicates < names.txt
echo "أحمد" | shamy-huruf
```

## Contributing

Good first issues are labelled in the tracker. Tests are plain pytest, no network:

```
pip install -e .[test]
pytest
```

## License

MIT.
