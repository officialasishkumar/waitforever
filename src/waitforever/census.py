import json, re, sys, warnings, zipfile
from multiprocessing import Pool
from pathlib import Path
from . import scan
warnings.simplefilter("ignore")
SKIP = re.compile(r"(^|/)(tests?|testing|examples?|docs?|benchmarks?|_vendor|vendor|vendored|third_party|_vendored)(/|$)|(^|/)(test_[^/]*|conftest)\.py$|_test\.py$")

NEEDLE = re.compile(rb"import[^\n]*(requests|urllib|http|socket|smtplib|ftplib|poplib|telnetlib)|from\s+(requests|urllib|http|socket|smtplib|ftplib|poplib|telnetlib)")


def one(row):
    p = Path(sys.argv[1]) / "wheels" / (row["name"] + ".whl")
    if not p.exists(): return None
    o = {"rank": row["rank"], "name": row["name"], "version": row["version"], "downloads": row["downloads"], "py": 0, "calls": []}
    try: z = zipfile.ZipFile(p)
    except Exception: return None
    for n in z.namelist():
        if n.endswith(".py") and not SKIP.search(n):
            o["py"] += 1
            src = z.read(n)
            if not NEEDLE.search(src): continue      # same answer as parsing: scan() needs one of these imports
            try: o["calls"] += [(n, *c) for c in scan(src)]
            except (SyntaxError, ValueError, RecursionError): o["unparsed"] = o.get("unparsed", 0) + 1
    return o


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(sys.argv[1] + "/wheels.jsonl")]
    with Pool(8) as p, open("results/raw/calls.jsonl", "w") as f:
        for r in p.imap(one, rows, chunksize=20):
            if r: f.write(json.dumps(r) + "\n")
