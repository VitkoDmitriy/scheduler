from paper67 import calc,short
from search import show
if __name__=='__main__':
 for v in ['g','gs','gp','gsp','g3','g1','g2','gspq']:
  short(v)
 for v in ['g','']:
  for f in (6000,15000,300000):
   show('XYH',[f]*2,variant=v)
   show('XYZH',[f]*3,variant=v)
