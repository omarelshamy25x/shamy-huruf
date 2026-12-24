"""shamy-huruf against the closest pyarabic call, on the same text.

    python -m pip install pyarabic
    python benchmarks/compare.py

`fold` does more than the pyarabic call it is compared with: it also folds the Persian and
Urdu letters, the ligatures and the digits. Read the ratio as the cost of that extra work,
not as a like-for-like race. Each number is strings per second, best of five runs.
"""

import sys
import time
from importlib.metadata import version

import pyarabic.araby as araby

from shamy_huruf import fold

SENTENCES = [
    "أَهْلاً بِكُم ١٢٣ جداااا؟",
    "اللَّهُ أَكْبَرُ، وَالْحَمْدُ لِلَّهِ",
    "مُحَمَّدٌ عَلِيٌّ إِبْرَاهِيمُ آمنَ",
    "مدرسة الأطفال كبيرة جداً ٢٠٢٤",
    "عَلَى مَبْدَأِ ٱلتَّعَاوُنِ",
] * 400


def rate(func, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        for sentence in SENTENCES:
            func(sentence)
        best = min(best, time.perf_counter() - start)
    return len(SENTENCES) / best


def main():
    ours = rate(fold)
    theirs = rate(lambda s: araby.normalize_hamza(araby.strip_tashkeel(s)))
    print("| task | shamy-huruf | pyarabic | ratio |")
    print("| --- | ---: | ---: | ---: |")
    print(f"| fold a spelling | {ours:,.0f}/s | {theirs:,.0f}/s | {ours / theirs:.2f}x |")
    print("\nMeasured against pyarabic %s." % version("pyarabic"))


if __name__ == "__main__":
    sys.exit(main())
