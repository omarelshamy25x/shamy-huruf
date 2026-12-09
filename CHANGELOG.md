# Changelog

## Unreleased

- `fold`, `remove_diacritics` and `collapse_whitespace` reject non-string inputs with a
  `TypeError` naming the public function and received type, matching `search_key`.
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
