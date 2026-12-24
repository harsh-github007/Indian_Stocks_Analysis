"""File locations shared by every research script.

Committed inputs live in data/ and dataset/. Anything a script generates goes to
the working directory, which Git ignores, so a rerun never overwrites the
published files.

NSE_WORK      working directory (default: work/ in the repository root)
NIFTY_DAILY   Nifty 50 daily file, a JSON list of [date, open, high, low, close, ...]
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DATASET = ROOT / 'dataset'
RESULTS = ROOT / 'results'
WORK = Path(os.environ.get('NSE_WORK', ROOT / 'work')).expanduser().resolve()


def out(*parts):
    """Path for a generated file. Creates the parent directory."""
    path = WORK.joinpath(*parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    return str(path)


def outdir(*parts):
    """Path for a generated directory. Creates it."""
    path = WORK.joinpath(*parts)
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def find(name):
    """A regenerated file from the working directory, else the committed copy in data/."""
    fresh = WORK / name
    return str(fresh if fresh.exists() else DATA / name)


def need(*parts, made_by):
    """Path for a generated input. Stops with the command that creates it if absent."""
    path = WORK.joinpath(*parts)
    if not path.exists():
        raise SystemExit(f'Missing {path}\nCreate it with: {made_by}')
    return str(path)


def fund_dir():
    """Company results: a fresh download if present, else data/fundamentals/."""
    fresh = WORK / 'fund'
    return str(fresh if fresh.is_dir() else DATA / 'fundamentals')


ARR = ('bt', 'arr.npz')
BSE = ('bt', 'bse.npz')
