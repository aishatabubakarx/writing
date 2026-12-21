"""Python 3.10+. Run with no arguments or supply a UTF-8 JSON Lines file."""
import json
import sys
from io import StringIO

DEMO = """{"id":"a","type":"sale","cents":5000}
{"id":"b","type":"sale","cents":5000}
{"id":"a","type":"sale","cents":5000}
{"id":"c","type":"refund","cents":1250}
{"id":"d","type":"sale","cents":"5000"}
{"id":"b","type":"sale","cents":9000}"""

def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("repeated JSON key")
    return obj

def reconcile(lines):
    seen, conflicts, rejected = {}, set(), []
    repeats = 0
    signs = {"sale": 1, "refund": -1}
    for line_no, line in enumerate(lines, 1):
        try:
            event = json.loads(line, object_pairs_hook=unique_keys)
            if not isinstance(event, dict) or set(event) != {"id","type","cents"}:
                raise ValueError("unexpected fields")
            key, kind, amount = event["id"], event["type"], event["cents"]
            if not isinstance(key, str) or not key.strip():
                raise ValueError("missing ID")
            if not isinstance(kind, str) or kind not in signs:
                raise ValueError("unknown type")
            if type(amount) is not int or amount <= 0:
                raise ValueError("expected positive integer cents")
        except ValueError as exc:
            rejected.append((line_no, str(exc)))
            continue
        value = signs[kind] * amount
        if key not in seen:
            seen[key] = value
        elif seen[key] == value:
            repeats += 1
        else:
            conflicts.add(key)
    return {"net_cents": sum(v for k,v in seen.items() if k not in conflicts),
            "conflicts": sorted(conflicts), "repeats": repeats, "rejected": rejected}

if __name__ == "__main__":
    source = open(sys.argv[1], encoding="utf8") if len(sys.argv)>1 else StringIO(DEMO)
    with source:
        print(json.dumps(reconcile(source), indent=2))

