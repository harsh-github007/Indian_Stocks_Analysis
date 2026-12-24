"""Moves to work/rounding_retest/: these scripts share px.pkl and deliv.pkl with rounding_retest."""
import os,sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
from paths import DATA,outdir
if os.environ.get('NIFTY_DAILY'): os.environ['NIFTY_DAILY']=os.path.abspath(os.path.expanduser(os.environ['NIFTY_DAILY']))
outdir('rounding_retest','charts'); os.chdir(outdir('rounding_retest'))
