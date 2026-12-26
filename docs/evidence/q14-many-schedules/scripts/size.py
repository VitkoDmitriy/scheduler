from capacity import *
for value in sys.argv[2:]:
 n,a,b,limit=value.split(',')
 n=int(n)
 label=sys.argv[1]+'-'+value.replace(',','-')
 s.ev=root/label;s.ev.mkdir()
 s.load(n,1000)
 measure(label,float(a),float(b),int(limit),n=n)
