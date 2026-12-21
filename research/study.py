"""Run python study.py to generate a labelled JSONL corpus and CSV scores."""
import csv
import json
from pathlib import Path
from ledger import unique_keys

def cases():
    for i in range(1,101):
        e = dict(id=f"p{i}", type="refund" if i%2 else "sale", cents=i*10)
        raw = json.dumps(e)
        yield "valid", raw
        yield "truncated", raw[:-1]
        yield "duplicate_key", '{"cents": 999, '+raw[1:]
        yield "missing_id", json.dumps({k:v for k,v in e.items() if k!="id"})
        for tag, change in [("blank_id",dict(id=" ")),("numeric_string",dict(cents=str(i*10))),
                            ("boolean",dict(cents=True)),("zero",dict(cents=0)),
                            ("unknown_type",dict(type="transfer")),("extra_key",dict(currency="USD"))]:
            yield tag, json.dumps(e | change)

def accepts(raw, stage):
    try:
        obj = json.loads(raw, object_pairs_hook=unique_keys if stage==2 else None)
    except ValueError:
        return False
    if stage==0:
        return True
    return (isinstance(obj, dict) and set(obj)=={"id","type","cents"}
            and isinstance(obj["id"],str) and bool(obj["id"].strip())
            and obj["type"] in ("sale","refund")
            and type(obj["cents"]) is int and obj["cents"]>0)

def run():
    rows=list(cases())
    with Path("cases.jsonl").open("w",encoding="utf8") as f:
        for tag, raw in rows:
            print(json.dumps(dict(label=tag,payload=raw)),file=f)
    with open("scores.csv","w",newline="") as f:
        out=csv.writer(f)
        out.writerow(["stage","caught","missed","valid_rejected","valid_accepted"])
        for stage,name in enumerate(["parse","contract","pair_check_and_contract"]):
            caught=sum(not accepts(s,stage) for tag,s in rows if tag!="valid")
            fp=sum(not accepts(s,stage) for tag,s in rows if tag=="valid")
            result=[name,caught,900-caught,fp,100-fp]
            print(*result)
            out.writerow(result)
            assert (caught,fp)==[(100,0),(800,0),(900,0)][stage]
if __name__=="__main__":
    run()
