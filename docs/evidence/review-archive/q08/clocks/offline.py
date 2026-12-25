from pathlib import Path
import sys
sys.path.insert(0,'copy')
import measure_clocks
dirs=sorted(p.parent for p in Path("runs").glob("*/*/record.json"))
assert len(dirs)==4
measure_clocks.analyze(dirs)
