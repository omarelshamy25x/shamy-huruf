# Changelog

## Unreleased

### Added

- Two runnable examples in `examples/`: folding one name written four ways into a single entry,
  and searching Arabic titles with a query typed without the hamza or the ta marbuta. They run
  from a clone without installing anything, and the sdist now carries them.

### Packaging

- The sdist now carries the tests, the benchmark, the changelog, CONTRIBUTING and CITATION.cff,
  so a reader who builds from source can run the suite and read what changed. The build backend
  is `uv_build`, the same one the other libraries in the family use, which is what makes the
  include list possible. This needs the next release to reach PyPI.
- Tested on Python 3.14 and 3.15. Both are in the CI matrix and in the classifiers, so the
  PyPI sidebar and the badge list stop claiming 3.13 is the newest version this runs on.
  The suite passes on both unchanged.

## 0.2.0 - 2026-12-17

### Added

- The command line takes `--keep-digits`, which exposes the `fold(digits_to_ascii=False)` the
  library already had: `shamy-huruf --keep-digits "١٢٣"` prints `١٢٣`, where the default prints
  `123`. It is rejected with `--key`, `--same`, `--dedupe` and `--duplicates` like the other keep
  flags, because those modes build or compare keys and cannot honour it (issue #3).

### Fixed

- `fold` drops zero-width and bidirectional controls even inside a word. `search_key` still
  treats them as separators (#22).


## 0.1.2 - 2026-12-11

- Building from the sdist no longer asks for setuptools 77, which does not run on Python 3.8.
  The build requirement is setuptools 61 again and the license is the classic field plus the MIT
  classifier, so a Python 3.8 machine can build this release from source; 0.1.1 could not.
- The API reference is published at https://omarelshamy25x.github.io/shamy-huruf/ and rebuilt on
  every push and every release.
- The examples in the README run as doctests in CI, on every supported Python.
- The suite covers every line of the package, the command line included, and the build fails
  under 98%.

## 0.1.1 - 2026-12-10

- The package ships `py.typed`, so a type checker reads the annotations instead of ignoring them,
  and CI runs `mypy` on the package (one missing annotation fixed on the way).
- `benchmarks/compare.py` measures `fold()` against the closest pyarabic call, and the README
  section "How it compares" reports what it printed.
- The PyPI page now carries the full trove classifiers (development status, Python 3.8 to 3.13,
  `Typing :: Typed`, Arabic, text processing, console), a PEP 639 `MIT` license expression, and
  Documentation, Changelog and Issues links.

- The CLI rejects `--keep-hamza` and `--keep-ta-marbuta` with `--key`, `--same`,
  `--dedupe`, or `--duplicates` (#17).
- `has_arabic` now agrees with `fold` about what an Arabic letter is: it says no to marks
  that fold away (tatweel, harakat, Quranic marks, presentation forms of marks) and yes to
  Arabic Supplement and Arabic Extended-A letters that survive folding (#15).
- `fold` also folds the Arabic Presentation Forms-A and -B blocks to the normal letters (#9). The CLI rejects `--dedupe` together with `--duplicates` (#10).
- `fold` now folds the Persian and Urdu kaf, heh goal, yeh barree and noon ghunna to the
  Arabic kaf, heh, yeh and noon, so a word typed on a Persian keyboard matches the same word
  typed on an Arabic one. Peh, tcheh, jeh and gaf stay distinct, because folding them would
  match different words (#1).

## 0.1.0

- `fold` reduces the alef forms, alef maqsura, the hamza seats, ta marbuta, the ligatures, the
  diacritics, the tatweel and the Arabic and Persian digits to one shape, with flags for the
  two distinctions worth keeping.
- `remove_diacritics` strips the marks and the tatweel only.
- `search_key` builds the key to index or compare on, `same` compares two of them.
- `dedupe` keeps the first spelling of each key in order; `duplicates` reports the pairs it
  would drop.
- `collapse_whitespace` and `has_arabic` helpers.
- A command line for all of it.
