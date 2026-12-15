"""Prepare only the two public result files used by the dashboard."""
from pathlib import Path
from shutil import copyfile

root = Path(__file__).resolve().parent
for name in ('curves.json', 'shortlist.json'):
    copyfile(root / 'results' / name, root / 'dashboard' / name)
