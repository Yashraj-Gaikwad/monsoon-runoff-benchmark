import sys,subprocess,os
from pathlib import Path
os.chdir(Path(__file__).parent)
jobs=[]
for args in [['simple'],['gru5','ct5'],['gru3','gru2'],['lstm5']]:
 jobs.append(subprocess.Popen([sys.executable,'-u','train.py',*args],stdout=open(args[0]+'.log','w'),stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='2')))
codes=[j.wait() for j in jobs];print(codes);assert not any(codes)
