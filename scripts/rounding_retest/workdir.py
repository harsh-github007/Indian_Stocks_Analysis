"""Moves to work/rounding_retest/, so every bare file name in these scripts lives there.

scripts/ is appended to sys.path, not inserted: this folder has its own bt.py and bt3.py.
"""
import os,sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
from paths import DATA,DATASET,outdir
if os.environ.get('NIFTY_DAILY'): os.environ['NIFTY_DAILY']=os.path.abspath(os.path.expanduser(os.environ['NIFTY_DAILY']))
outdir('rounding_retest','charts','strict'); os.chdir(outdir('rounding_retest'))
