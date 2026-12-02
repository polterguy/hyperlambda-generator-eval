import json, sys
# Python-comparable score: passes on the 277 portable tests (py-eval/split.json) for one run folder.
keep = set(json.load(open("/home/ubuntu/hl/geneval4/portable-277.json")))
r = json.load(open("runs/%s/_results.json" % sys.argv[1]))
print("%s: %d of %d Python-comparable tests passed" % (sys.argv[1], sum(1 for k in keep if r.get(k, {}).get("pass")), len(keep)))
