import collections, json, random
R = [json.loads(l) for l in open("results/raw/calls.jsonl")]; C = collections.Counter
bad = lambda r: [c for c in r["calls"] if c[3] in ("missing", "none")]
net = [r for r in R if r["calls"]]; b = [r for r in net if bad(r)]
top = lambda n: [r for r in net if r["rank"] <= n]
s = {"packages_read": len(R), "py_files": sum(r["py"] for r in R), "with_calls": len(net), "calls": sum(len(r["calls"]) for r in net),
     "verdicts": C(c[3] for r in net for c in r["calls"]), "with_unbounded": len(b), "downloads_unbounded": sum(r["downloads"] for r in b),
     "top500": [sum(bool(bad(r)) for r in top(500)), len(top(500))], "top1000": [sum(bool(bad(r)) for r in top(1000)), len(top(1000))],
     "never_set": sum(all(c[3] in ("missing", "none") for c in r["calls"]) for r in net),
     "by_call": {k: [sum(c[3] in ("missing", "none") for r in net for c in r["calls"] if c[2] == k), sum(c[2] == k for r in net for c in r["calls"])] for k, _ in C(c[2] for r in net for c in r["calls"]).most_common(16)}}
json.dump(s, open("results/summary.json", "w"), indent=1); print(json.dumps(s))
random.seed(3); F = [(r["name"], *c) for r in b for c in bad(r)]
for f in random.sample(F, min(12, len(F))): print(f)
