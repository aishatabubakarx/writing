"""Run with Python 3.10+. Optional input: python growth.py cities.json"""
import json
import sys
from fractions import Fraction
from pathlib import Path

# US Census Bureau, Vintage 2019, Table 3, first five cities.
# https://www.census.gov/newsroom/press-releases/2020/south-west-fastest-growing.html
SAMPLE = """[
 {"city":"Phoenix","gain":234301,"total":1680992},
 {"city":"Houston","gain":224751,"total":2320268},
 {"city":"San Antonio","gain":221092,"total":1547253},
 {"city":"Los Angeles","gain":186437,"total":3979576},
 {"city":"Austin","gain":177079,"total":978908}
]"""

def rank(rows, relative=False):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of cities")
    scores = {}
    for row in rows:
        name, gain, total = (row[k] for k in ("city", "gain", "total"))
        if not isinstance(name, str) or not name.strip() or name in scores:
            raise ValueError(f"Missing or repeated city: {name!r}")
        if type(gain) is not int or type(total) is not int or total < 0 or total <= gain:
            raise ValueError(f"Check population counts for {name}")
        scores[name] = Fraction(gain, total - gain) if relative else gain
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))

if __name__ == "__main__":
    rows = json.loads(Path(sys.argv[1]).read_text(encoding="utf8") if len(sys.argv)>1 else SAMPLE)
    for relative in (False, True):
        print("Percentage growth" if relative else "Residents added")
        for name, score in rank(rows, relative):
            print(name, f"{float(score):.1%}" if relative else f"{score:,}")

