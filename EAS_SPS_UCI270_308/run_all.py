"""Run from any working directory. The raw data may be set with EAS_DATA."""
import argparse, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--part',choices=['all','308-signal','308-pinn','270','plots','check'],default='all')
    p.add_argument('--p3-epochs',type=int,default=1200)
    p.add_argument('--bonus-epochs',type=int,default=700)
    a=p.parse_args()
    env=os.environ.copy();env.setdefault('OMP_NUM_THREADS','1');env.setdefault('OPENBLAS_NUM_THREADS','1')
    commands={'308-signal':['src/uci308_signal.py'],'308-pinn':['src/uci308_pinn.py','--epochs',str(a.p3_epochs)],'270':['src/uci270_bonus.py','--epochs',str(a.bonus_epochs)],'plots':['src/make_plots.py'],'check':['src/check_outputs.py']}
    for part in (list(commands) if a.part=='all' else [a.part]):
        print(f'== {part} ==',flush=True); subprocess.run([sys.executable,*commands[part]],cwd=ROOT,env=env,check=True)
if __name__=='__main__':main()
