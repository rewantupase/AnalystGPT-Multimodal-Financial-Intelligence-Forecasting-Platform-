"""Shared chart style. Text and axes are tagged so the site can recolour them per theme."""
import json, pathlib, re, sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = pathlib.Path(sys.argv[0]).resolve().parent / "out"; OUT.mkdir(exist_ok=True)
B, O, A = "#257de0", "#f47230", "#00a888"          # blue, orange, aqua
INK, MUTE = "#101010", "#808080"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 12,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTE,
    "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.grid": True, "grid.color": MUTE, "grid.alpha": .22, "axes.axisbelow": True,
    "lines.linewidth": 2.2, "figure.figsize": (6.2, 3.7), "savefig.transparent": True})
def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / f"{name}.svg"); plt.close(fig)
    s = (OUT / f"{name}.svg").read_text()
    s = s[s.index("<svg"):].replace(INK, "currentColor")
    s = re.sub(r'<svg [^>]*?viewBox="([^"]+)"[^>]*>', r'<svg viewBox="\1" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img">', s, count=1)
    s = re.sub(r"<metadata>.*?</metadata>", "", s, flags=re.S)
    s = re.sub(r"font: ([\d.]+)px [^;\"]+", r"font-size: \1px; font-family: inherit", s)
    ids = set(re.findall(r'id="([^"]+)"', s))         # make ids unique across inlined figures
    s = re.sub(r'id="([^"]+)"', lambda m: f'id="{name}-{m[1]}"', s)
    s = re.sub(r'(url\(#|href="#)([^")]+)', lambda m: f"{m[1]}{name}-{m[2]}", s)
    (OUT / f"{name}.svg").write_text(s)
def record(name, **kw):
    (OUT / f"{name}.json").write_text(json.dumps(kw, indent=1)); print(name, json.dumps(kw)[:1500])
