from pathlib import Path
import hashlib
with open('manifest.sha256','x') as w:
 for p in sorted(Path('.').rglob('*')):
  if p.is_file() and str(p) not in ('manifest.sha256','reply.md'):
   print(hashlib.sha256(p.read_bytes()).hexdigest(),p,sep='  ',file=w)
