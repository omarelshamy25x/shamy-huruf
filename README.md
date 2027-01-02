# shamy-huruf

[![PyPI version](https://img.shields.io/pypi/v/shamy-huruf.svg)](https://pypi.org/project/shamy-huruf/)
[![Python versions](https://img.shields.io/pypi/pyversions/shamy-huruf.svg)](https://pypi.org/project/shamy-huruf/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![tests](https://github.com/omarelshamy25x/shamy-huruf/actions/workflows/tests.yml/badge.svg)](https://github.com/omarelshamy25x/shamy-huruf/actions/workflows/tests.yml)
[![API reference](https://img.shields.io/badge/docs-API%20reference-d7613c)](https://omarelshamy25x.github.io/shamy-huruf/)
[![family hub](https://img.shields.io/badge/docs-family%20hub-555)](https://omarelshamy25x.github.io/shamy/)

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

The other libraries in this family: shamy-arabic-nlp (normalization and Arabizi), shamy-tashkeel (vowel marks), shamy-tashih (typo repair), shamy-tarqim (punctuation), shamy-taqsim (clitics), shamy-arqam (digits and numbers), shamy-hijri (Umm al-Qura dates), shamy-waqt (relative time), shamy-jadwal (tables).

## What it does

`fold(text)` reduces every letter to the shape a reader hears: the alef forms (`أ إ آ ٱ`) to a
bare alef, alef maqsura and hamza on yeh to yeh, hamza on waw to waw, ta marbuta to heh, the
ligatures spelled out, the diacritics and the tatweel removed, and the Arabic and Persian
digits written as ASCII. Two flags keep a distinction you may need: `ta_marbuta_to_ha=False`
and `hamza_to_alef=False`.

`fold` also drops common zero-width and bidirectional controls anywhere in the text.
Keep the original for display if you rely on those controls.

`remove_diacritics(text)` does only the marks and the tatweel, leaving the letters as written.

`search_key(text)` folds the letters, lowercases, turns everything that is not a letter or a
digit into a space and squeezes the spaces. An invisible control between words still becomes
a space. Use this key to index or compare.
`search_key(text, keep_spaces=False)` gives one run of characters, for comparing a single word.

`same(a, b)` compares two keys. `dedupe(items)` drops later items whose key repeats an earlier
one and keeps the first spelling, so the order a reader saw survives. `duplicates(items)`
returns the `(kept, repeated)` pairs instead, which is the report of what a dedupe would throw
away.

`collapse_whitespace(text)` and `has_arabic(text)` are the small helpers you end up needing.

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
shamy-huruf --keep-digits "١٢٣"      # keep the Arabic-Indic digits as written
shamy-huruf --dedupe < names.txt    # one line per key
shamy-huruf --duplicates < names.txt
echo "أحمد" | shamy-huruf
```

Use `--keep-hamza`, `--keep-ta-marbuta` and `--keep-digits` for plain folding. The CLI rejects
any of them with `--key`, `--same`, `--dedupe`, or `--duplicates`, because those modes build a key
or compare keys and cannot honour the flag.

## Examples

Runnable scripts live in [`examples/`](examples/):

- `dedupe_names.py` — one name written four ways, and what `dedupe()` keeps.
- `search_ignoring_spelling.py` — find titles with a query typed without the hamza or the ta marbuta.

Run any of them with `python examples/dedupe_names.py` from the repo root.

## How it compares

`benchmarks/compare.py` measures `fold()` against the closest single call in
[pyarabic](https://github.com/linuxscout/pyarabic), `normalize_hamza(strip_tashkeel(text))`:

| task | shamy-huruf | pyarabic | ratio |
| --- | ---: | ---: | ---: |
| fold a spelling | 103,000/s | 310,000/s | 0.33x |

Measured on a shared container on 2026-12-10; rerun the script for your own, and it prints the
version of pyarabic it measured against, so a rerun on a newer release says what changed. The comparison is not
like for like: `fold()` also folds the Persian and Urdu letters, the ligatures, the marks and the
digits. If hamza folding is all you need, pyarabic's `normalize_hamza` is faster and older.
If you need one key to store, index and dedupe on, `search_key()` does that in one call,
with no dependencies.

## Contributing

Good first issues are labelled in the tracker, and [CONTRIBUTING.md](CONTRIBUTING.md) has
the details. One account can hold up to three claimed issues at a time; the rest stay open
until those are done. Tests are plain pytest, no network:

```
pip install -e .[test]
pytest
```

The suite covers every line of the package, the command line included (the CLI tests run it
as a subprocess). `pytest --cov` enforces that: it fails under 98%.

## License

MIT.
