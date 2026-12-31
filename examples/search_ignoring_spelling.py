"""Search Arabic text for a query typed without the hamza or the ta marbuta.

Run: python examples/search_ignoring_spelling.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from shamy_huruf import search_key  # noqa: E402

titles = ["إبراهيم الخليل", "الأهرام اليومي", "فاطمة الزهراء", "مدرسة الأمل"]

for query in ("ابراهيم", "فاطمه", "الاهرام"):
    key = search_key(query, keep_spaces=False)
    hits = [t for t in titles if key in [search_key(w, keep_spaces=False) for w in t.split()]]
    print(f"{query!r}: {hits}")
