"""Fold one name written several ways into a single entry.

Run: python examples/dedupe_names.py
"""
import os
import sys

# Let the example run straight from a clone, without installing the package first.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from shamy_huruf import dedupe, duplicates, fold  # noqa: E402

names = ["أحمد", "احمد", "إبراهيم", "ابراهيم", "محمد", "محمّد", "فاطمة", "فاطمه", "سارة"]
print("rows:", len(names))

kept = dedupe(names)
print("after dedupe:", len(kept))
print(kept)

for kept_spelling, repeated in duplicates(names):
    print(f"  {repeated} repeats {kept_spelling}")

print("fold('محمّد') ->", fold("محمّد"))
