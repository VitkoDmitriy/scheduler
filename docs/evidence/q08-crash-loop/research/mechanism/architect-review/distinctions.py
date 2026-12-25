"""Derive one first-start violation using a second launch every 180 seconds. Print extra timing checks."""
from pathlib import Path
body=Path('arithmetic.py').read_text().split("if __name__")[0]
# Print time witnesses for Z only. This uses the local independent calendar.
exec(body.replace('records[-6:],jobs','deaths[:35],jobs'))
for fault in [1000,4600,6000]:
 print(fault,calc('Z','XH',fault=fault)[3])
for v in ('spq','sp',''):
 for order in ('XH','HX'):
  print(v,order,calc('Z',order,variant=v,fault=1000)[:3])
# Let X kill only on first tries across occurrences and set H duration=600. Z in code has a 60 s duration instead of 2 for successful X, so use 2+save.
src=body.replace("180000,60030","180000,2030").replace("4000000,3595030","4000000,600030").replace("case!='F'","case not in 'FZ'").replace("7*86400","750").replace("return len([d for d in deaths", "print('starts',[(i,j.launched[:6]) for i,j in jobs.items()]);return len([d for d in deaths")
exec(src)
print('Recurring',calc('Z','XH'))
