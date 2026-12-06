"""Regenerate nice_time_display.json.gz from the legacy dates_<lang> writers.

Run from a tree where nice_time(speech=False) still calls the legacy writer.
"""
import gzip
import json
import re
from datetime import datetime
from pathlib import Path

import ovos_date_parser as odp

COMBOS = [(h24, ampm) for h24 in (False, True) for ampm in (False, True)]


def codes():
    src = Path(odp.__file__).read_text()
    body = src[src.index("def nice_time("):src.index("def nice_relative_time")]
    return sorted(set(re.findall(r'code == "(\w+)"', body)) | {"hr", "bs"})


def table(write):
    out = {}
    for code in codes():
        rows = []
        for h24, ampm in COMBOS:
            rows.append([write(datetime(2024, 1, 1, m // 60, m % 60), code,
                               h24, ampm) for m in range(1440)])
        out[code] = rows
    return out


if __name__ == "__main__":
    legacy = table(lambda dt, code, h24, ampm: odp.nice_time(
        dt, code, speech=False, use_24hour=h24, use_ampm=ampm))
    path = Path(__file__).with_name("nice_time_display.json.gz")
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=9) as f:
        json.dump(legacy, f, ensure_ascii=False, separators=(",", ":"))
    print(len(legacy), "languages", path.stat().st_size, "bytes")
