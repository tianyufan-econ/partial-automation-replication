"""Shared paths, style and helpers for the measurement exhibits.

Every exhibit script starts with `import style`. The module

  - finds the package root by walking up to its `.package-root` marker and
    sets the package paths (data/raw/, output/results/measurement/, the
    baseline's measurement files in measure/models/<baseline>/, with the
    baseline set in code/baseline_model.txt and read by code/baseline.py);
  - sets the figure style: seaborn `deep` colours (core blue, peripheral
    orange, grey otherwise), with text set by LaTeX in the paper's fonts
    (`newpxtext`, `newpxmath`) so figure text matches the paper;
  - provides helpers that save a figure into `figures/` and write a LaTeX
    tabular into `tables/`.

Scripts read only from the package and write only to output/results/measurement/.
"""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import seaborn as sns  # noqa: E402
from matplotlib import font_manager  # noqa: E402


# --- roots ---------------------------------------------------------------------
def _walk_up(start: Path, test) -> Path:
    for cand in (start, *start.parents):
        hit = test(cand)
        if hit is not None:
            return hit
    raise RuntimeError(f"marker not found above {start}")


_HERE = Path(__file__).resolve()
# Package paths: the package root holds `.package-root`; raw inputs are in data/raw/, every output of
# code/measurement/ goes to output/results/measurement/ (figures in its figures/ subfolder).
PKG = _walk_up(_HERE, lambda p: p if (p / ".package-root").exists() else None)
CODE = PKG / "code" / "measurement"
RAW = PKG / "data" / "raw"
RESULTS = PKG / "output" / "results" / "measurement"
OUTPUT = PKG / "output"
DATA = PKG / "data"

FIGURES = PKG / "output" / "figures"      # the paper's figures, written once
TABLES = RESULTS

# Measurement behind every exhibit: the baseline (code/baseline.py).
sys.path.insert(0, str(PKG / "code"))
import baseline  # noqa: E402

BASELINE = baseline.BASELINE
BASELINE_LABEL = baseline.LABEL
RELEASE_ID = baseline.RELEASE_ID
tasks = baseline.tasks                  # the baseline's task measures (code/baseline.py)
TASKS = baseline.TASK_MEASURES          # its file, cited as a source of the exhibits
MEASUREMENT = PKG / "measure" / "models" / RELEASE_ID

# --- colours -------------------------------------------------------------------
_DEEP = sns.color_palette("deep").as_hex()
CORE = _DEEP[0]       # #4c72b0
PERIPHERAL = _DEEP[1]  # #dd8452
GREY = _DEEP[7]       # #8c8c8c
INK = "#262626"

# --- type ----------------------------------------------------------------------
FONT = "TeX Gyre Pagella"
TEXTWIDTH_IN = 7.2  # text width, inches


def _pagella_files() -> list[str]:
    """Locate the TeX Gyre Pagella OpenType files shipped with TeX Live."""
    kpse = shutil.which("kpsewhich") or "/Library/TeX/texbin/kpsewhich"
    try:
        regular = subprocess.run([kpse, "texgyrepagella-regular.otf"], capture_output=True,
                                 text=True, check=True).stdout.strip()
        if regular:
            return sorted(glob.glob(str(Path(regular).parent / "texgyrepagella-*.otf")))
    except (OSError, subprocess.CalledProcessError):
        pass
    return sorted(glob.glob("/usr/local/texlive/*/texmf-dist/fonts/opentype/public/tex-gyre/"
                            "texgyrepagella-*.otf"))


LATEX_PREAMBLE = r"\usepackage[T1]{fontenc}\usepackage{newpxtext,newpxmath}"


def _latex_available() -> bool:
    if shutil.which("latex") is None and Path("/Library/TeX/texbin/latex").exists():
        os.environ["PATH"] = "/Library/TeX/texbin" + os.pathsep + os.environ.get("PATH", "")
    return shutil.which("latex") is not None and shutil.which("kpsewhich") is not None


def setup() -> None:
    """Apply the figure style. Called on import.

    Text is set by LaTeX with the paper's own fonts (newpxtext, newpxmath), so
    the PDF embeds the same Type 1 fonts as the paper. Without a TeX
    installation it falls back to TeX Gyre Pagella through mathtext.
    """
    if _latex_available():
        fonts = {"text.usetex": True, "text.latex.preamble": LATEX_PREAMBLE,
                 "font.family": "serif"}
    else:
        files = _pagella_files()
        for f in files:
            font_manager.fontManager.addfont(f)
        serif = [FONT] if files else ["Palatino", "DejaVu Serif"]
        fonts = {"text.usetex": False, "font.family": "serif", "font.serif": serif,
                 "mathtext.fontset": "custom", "mathtext.rm": serif[0],
                 "mathtext.it": f"{serif[0]}:italic", "pdf.fonttype": 3}
    plt.rcParams.update(fonts)
    plt.rcParams.update({
        "font.size": 10,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.edgecolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "savefig.dpi": 300,
    })


setup()


# --- output helpers ------------------------------------------------------------
def save_figure(fig, name: str, sources: list[Path], tight: bool = True) -> Path:
    """Write figures/<name>.pdf; the sources go into the PDF metadata.

    tight=False keeps the figure's own size and margins, so that panels shown side by side,
    drawn with the same figsize and subplots_adjust, have their axes in the same place."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / f"{name}.pdf"
    fig.savefig(path, bbox_inches="tight" if tight else None, pad_inches=0.02,
                metadata={"Title": name,
                          "Subject": f"release {RELEASE_ID}; sources: "
                                     + "; ".join(str(_rel(s)) for s in sources)})
    plt.close(fig)
    print(f"wrote {_rel(path)}")
    return path


def write_tabular(name: str, tabular: str, sources: list[Path], script: str) -> Path:
    """Write tables/<name>.tex: a comment header, then the tabular alone.

    Caption and notes live in the section file, so wording can change without
    rerunning code.
    """
    TABLES.mkdir(parents=True, exist_ok=True)
    path = TABLES / f"{name}.tex"
    head = [f"% Generated by code/measurement/{script}; do not edit by hand.",
            f"% Measurement release: {RELEASE_ID}"]
    head += [f"% Source: {_rel(s).as_posix()}" for s in sources]
    path.write_text("\n".join(head) + "\n" + tabular.rstrip() + "\n", newline="\n")
    print(f"wrote {_rel(path)}")
    return path


def _rel(p: Path) -> Path:
    p = Path(p)
    for root in (RESULTS, PKG):
        try:
            return p.relative_to(root)
        except ValueError:
            continue
    return p


# --- number formatting ---------------------------------------------------------
def num(x: float, digits: int = 3) -> str:
    """A number for a LaTeX table cell, with a typeset minus sign."""
    s = f"{x:.{digits}f}"
    return f"$-${s[1:]}" if s.startswith("-") else s


def count(n: int) -> str:
    return f"{int(n):,}"


# --- weighted moments ----------------------------------------------------------
def wmean(x, w) -> float:
    return float(np.average(x, weights=w))


def wsd(x, w) -> float:
    m = np.average(x, weights=w)
    return float(np.sqrt(np.average((np.asarray(x) - m) ** 2, weights=w)))


def wcorr(x, y, w) -> float:
    x, y = np.asarray(x, float), np.asarray(y, float)
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    return float(cov / np.sqrt(np.average((x - mx) ** 2, weights=w)
                               * np.average((y - my) ** 2, weights=w)))
