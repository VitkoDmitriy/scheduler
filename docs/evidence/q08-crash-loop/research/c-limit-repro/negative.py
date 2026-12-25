# Select the already implemented rejected order only. No changes to the observer or service.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv.pop(1))))
import record
run=record.run_case
def negative(i, mode, k, anchor):
    assert mode=='unprotected' and k=='C'
    return run(i,'x-started-first',k,anchor)
record.run_case=negative
record.main()
