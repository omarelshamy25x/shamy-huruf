"""Command line entry point.

    shamy-huruf "أحمد"                 fold the letters
    shamy-huruf --key "أحمد علي"        the search key
    shamy-huruf --same "أحمد" "احمد"    exit 0 when they fold alike
    shamy-huruf --strip "مُحَمَّد"       remove the marks only
    shamy-huruf --keep-digits "١٢٣"     keep the Arabic-Indic digits as written
    shamy-huruf --dedupe < names.txt   drop later spellings of the same name
    shamy-huruf --duplicates < names.txt
"""

from __future__ import annotations

import argparse
import sys

from . import __version__, dedupe, duplicates, fold, remove_diacritics, same, search_key


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="shamy_huruf",
        description="Fold Arabic spellings into one shape, and build search keys.",
    )
    parser.add_argument("text", nargs="*", help="text to work on; reads standard input when empty")
    parser.add_argument("--key", action="store_true", help="print the search key instead of the folded text")
    parser.add_argument("--same", action="store_true", help="compare the arguments; exit 0 when they fold alike")
    parser.add_argument("--strip", action="store_true", help="remove the marks and the tatweel only")
    parser.add_argument("--dedupe", action="store_true", help="read lines and print one line per key")
    parser.add_argument("--duplicates", action="store_true", help="read lines and print the ones that repeat")
    parser.add_argument("--keep-ta-marbuta", action="store_true", help="do not fold ta marbuta to heh")
    parser.add_argument("--keep-hamza", action="store_true", help="do not fold the hamza forms to bare alef")
    parser.add_argument("--keep-digits", action="store_true", help="do not write the Arabic-Indic digits as ASCII")
    parser.add_argument("--version", action="version", version="shamy-huruf " + __version__)
    args = parser.parse_args(argv)

    if args.dedupe and args.duplicates:
        parser.error("--dedupe and --duplicates cannot be combined")

    keep_flags = [
        flag
        for flag, enabled in (
            ("--keep-ta-marbuta", args.keep_ta_marbuta),
            ("--keep-hamza", args.keep_hamza),
            ("--keep-digits", args.keep_digits),
        )
        if enabled
    ]
    if keep_flags:
        for mode in ("dedupe", "duplicates", "same", "key"):
            if getattr(args, mode):
                parser.error(f"{', '.join(keep_flags)} cannot be used with --{mode}")

    options = {
        "ta_marbuta_to_ha": not args.keep_ta_marbuta,
        "hamza_to_alef": not args.keep_hamza,
        "digits_to_ascii": not args.keep_digits,
    }

    if args.dedupe or args.duplicates:
        lines = [line.rstrip("\n") for line in sys.stdin if line.strip()]
        if not lines:
            parser.error("nothing on standard input")
        if args.dedupe:
            for line in dedupe(lines):
                sys.stdout.write(line + "\n")
        else:
            for kept, repeated in duplicates(lines):
                sys.stdout.write("%s <- %s\n" % (kept, repeated))
        return 0

    if args.same:
        if len(args.text) != 2:
            parser.error("--same takes exactly two arguments")
        return 0 if same(*args.text) else 1

    text = " ".join(args.text) if args.text else sys.stdin.read()
    if not text.strip():
        parser.error("nothing to work on: pass text or pipe it in")

    if args.key:
        result = search_key(text)
    elif args.strip:
        result = remove_diacritics(text)
    else:
        result = fold(text, **options)
    sys.stdout.write(result if result.endswith("\n") else result + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
