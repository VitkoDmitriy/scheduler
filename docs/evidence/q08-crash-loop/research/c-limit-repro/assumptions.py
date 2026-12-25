# Recheck precisely the assumptions of the earlier conditional two-boundary argument.
import sys, json, importlib.util, pathlib
spec=importlib.util.spec_from_file_location("assumptions_old",sys.argv[1]+"/bounds.py")
sys.path.insert(0,sys.argv[1])
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def current():
    for f in sorted(pathlib.Path("observations").glob("C-repeat[0-9]*/out.jsonl")):
        yield f.parent.name,json.load(open(f))
m.read_cases=current
m.check()
