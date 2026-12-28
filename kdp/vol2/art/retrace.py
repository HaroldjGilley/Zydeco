"""Trace every page from src/ (sNN-fitted.jpg where it exists, top 0) with POCKET=0.04.
Pages without close faces skip the eye-white protection."""
import json, os, subprocess, tempfile
THICK={'02':'3','12':'3','22':'4'}  # line growth for fitted pages that come out thinner
NOFACE={'01','04','05','07','08','13','15','28','W','G'}
tops=json.load(open('tops_final.json'))
with tempfile.TemporaryDirectory() as td:
    for n,t in tops.items():
        d=os.path.join(td,n); os.makedirs(d)
        f=f'src/s{n}-fitted.jpg'
        if os.path.exists(f): os.symlink(os.path.abspath(f),f'{d}/s{n}.jpg'); t=0
        else: os.symlink(os.path.abspath(f'src/s{n}.jpg'),f'{d}/s{n}.jpg')
        env=dict(os.environ,POCKET='0.04',DIL=THICK.get(n,'2'))
        if n in NOFACE: env['PMIN']='999999999'
        subprocess.run(['python3','bold3.py',d,'lineart',json.dumps({n:t})],env=env,check=True)
