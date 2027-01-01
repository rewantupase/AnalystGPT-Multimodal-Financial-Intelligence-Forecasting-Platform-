"""Builds one volume. Usage: python build.py ai|ml|dl|genai|advanced"""
import base64, html, importlib.util, json, pathlib, re, sys
import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
R = pathlib.Path(__file__).parent; J = lambda n: json.loads((OUT / f"{n}.json").read_text())
esc = html.escape
B = R / (sys.argv[1] if len(sys.argv) > 1 else "ai"); OUT = B / "labs/out"
spec = importlib.util.spec_from_file_location("book", B / "book.py"); book = importlib.util.module_from_spec(spec); book.J = J; spec.loader.exec_module(book)
COLORS, MOTIF, SUB, WID, JS, META = book.COLORS, book.MOTIF, getattr(book, "SUB", {}), getattr(book, "WID", {}), getattr(book, "JS", ""), book.META
def region(ref):
    f, r = ref.split("#"); s = (B / "labs" / f).read_text()
    m = re.search(rf"^([ \t]*)# region {r}\n(.*?)^[ \t]*# endregion", s, re.S | re.M); assert m, ref
    body = re.sub(r"^[ \t]*# (end)?region.*\n", "", m[2], flags=re.M); n = len(m[1])
    return "\n".join(l[n:] if l[:n].isspace() else l for l in body.rstrip().split("\n")), f
def code(src, lang="python", name=""):
    h = highlight(src, get_lexer_by_name(lang), HtmlFormatter(nowrap=True))
    return f'<div class="code"><div class="bar"><span>{esc(name)}</span><button type="button" class="copy">Copy</button></div><pre tabindex="0"><code>{h}</code></pre></div>'

# ---- diagrams: "id col row [*]label|line2" and "a > b : label"; ">>" is a dashed return arrow
def layout(boxes, edges, tall, n):
    P = {k: ((r, c) if tall else (c, r)) for k, (c, r, *_ ) in boxes.items()}; T = {k: v[2] for k, v in boxes.items()}
    cols, rows = max(c for c, _ in P.values()) + 1, max(r for _, r in P.values()) + 1
    W = max(118, max(len(l) for t in T.values() for l in t) * 7.6 + 18); GX, GY = (26, 58) if tall else (46, 58)
    H = {r: max(len(T[k]) for k in P if P[k][1] == r) * 18 + 22 if any(P[k][1] == r for k in P) else 0 for r in range(rows)}
    over = any(b and P[a][1] == P[z][1] for a, z, b, _ in edges); side = any(b and P[a][0] == P[z][0] and abs(P[a][1] - P[z][1]) > 1 for a, z, b, _ in edges)
    top = 46 if over else 26; X = lambda c: 6 + c * (W + GX); Y = lambda r: top + sum(H[i] + GY for i in range(r))
    w, h = X(cols) - GX + 6 + (104 if side else 0), Y(rows) - GY + 8; g = []
    lab = lambda x, y, t, an="middle": ''.join(f'<text x="{x:.0f}" y="{y+i*15:.0f}" text-anchor="{an}" class="l">{esc(s)}</text>' for i, s in enumerate(t if isinstance(t, list) else [t]))
    def wrap(t, k=13):
        o = [""]
        for x in t.split(): o[-1:] = [(o[-1] + " " + x).strip()] if len(o[-1]) + len(x) < k else [o[-1], x]
        return [x for x in o if x]
    for a, z, back, t in edges:
        (c1, r1), (c2, r2) = P[a], P[z]; mx = lambda c: X(c) + W / 2; my = lambda r: Y(r) + H[r] / 2; L = ""
        if r1 == r2 and not back:
            s = 1 if c2 > c1 else -1; d = f"M{mx(c1)+s*W/2} {my(r1)}H{mx(c2)-s*(W/2+3)}"; L = lab((mx(c1) + mx(c2)) / 2, Y(r1) - 8, t)
        elif r1 == r2:
            d = f"M{mx(c1)} {Y(r1)}V{Y(r1)-26}H{mx(c2)}V{Y(r1)-3}"; L = lab((mx(c1) + mx(c2)) / 2, Y(r1) - 32, t)
        elif c1 == c2 and back and abs(r1 - r2) > 1:
            e = X(c1) + W; d = f"M{e} {my(r1)}h18V{my(r2)}H{e+3}"; ws = wrap(t); L = lab(e + 25, (my(r1) + my(r2)) / 2 - 6 * len(ws), ws, "start")
        else:
            s = 1 if r2 > r1 else -1; y1 = Y(r1) + (H[r1] if s > 0 else 0); y2 = Y(r2) + (-3 if s > 0 else H[r2] + 3); m = y1 + s * GY / 2; m2 = y2 - s * GY / 2
            q = 1 if c2 > c1 else -1; ex, en = mx(c1) + q * W / 2, mx(c2) - q * (W / 2 + 3); near = ex + q * GX / 2; mid = mx((c1 + c2) / 2)
            cands = [[(mx(c1), y1), (mx(c1), m), (mx(c2), m), (mx(c2), y2)], [(mx(c1), y1), (mx(c1), m2), (mx(c2), m2), (mx(c2), y2)], [(ex, my(r1)), (mid, my(r1)), (mid, my(r2)), (en, my(r2))], [(ex, my(r1)), (near, my(r1)), (near, my(r2)), (en, my(r2))]]
            def hits(pts): return sum(not (max(u[0], v[0]) <= X(c) or min(u[0], v[0]) >= X(c) + W or max(u[1], v[1]) <= Y(r) or min(u[1], v[1]) >= Y(r) + H[r]) for u, v in zip(pts, pts[1:]) for k, (c, r) in P.items() if k not in (a, z))
            pts = min(cands[:1] if c1 == c2 else cands, key=hits); d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
            if t and c1 == c2: ws = wrap(t, 16); L = lab(mx(c1) + 9, (m + 5 - 7 * (len(ws) - 1)) if len(ws) > 1 else y2 - s * 12 + (4 if s > 0 else 8), ws, "start"); w = max(w, mx(c1) + 14 + 7 * max(map(len, ws)))
            elif t: L = lab(mx(c2) + 9, y2 - s * 12 + (4 if s > 0 else 8), t, "start") if pts[-1][0] == mx(c2) else lab(pts[1][0] + 6, (pts[1][1] + pts[2][1]) / 2, t, "start")
        g.append(f'<path d="{d}" class="e"{" stroke-dasharray=\"5 4\"" if back else ""} marker-end="url(#ar{n})"/>' + (L if t else ""))
    for k, (c, r) in P.items():
        hot = boxes[k][3]; g.append(f'<rect x="{X(c):.0f}" y="{Y(r):.0f}" width="{W:.0f}" height="{H[r]}" rx="4" class="b{" hot" if hot else ""}"/>')
        y0 = Y(r) + H[r] / 2 - (len(T[k]) - 1) * 9 + 5
        g += [f'<text x="{X(c)+W/2:.0f}" y="{y0+i*18:.0f}" text-anchor="middle" class="t{" first" if not i else ""}{" on" if hot else ""}">{esc(s)}</text>' for i, s in enumerate(T[k])]
    return w, h, "".join(g)
NDIA = 0
def dia(src, cap):
    global NDIA; boxes, edges = {}, []
    for l in src.strip().split("\n"):
        if m := re.match(r"(\w+) (>>?) (\w+)(?: : (.*))?$", l): edges.append((m[1], m[3], m[2] == ">>", m[4] or ""))
        else:
            k, c, r, t = l.split(" ", 3); boxes[k] = (int(c), int(r), t.lstrip("*").split("|"), t.startswith("*"))
    o = ""
    for tall in (0, 1):
        NDIA += 1; w, h, g = layout(boxes, edges, tall, NDIA)
        o += f'<svg class="dia {"tall" if tall else "wide"}" viewBox="0 0 {w:.0f} {h:.0f}" style="max-width:{w:.0f}px" role="img" aria-label="{esc(cap)}"><defs><marker id="ar{NDIA}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="currentColor"/></marker></defs>{g}</svg>'
    return f"<figure>{o}<figcaption>{esc(cap)}</figcaption></figure>"

def render(md):
    keep = []
    def hold(h): keep.append(h); return f"\n\nHOLD{len(keep)-1}X\n\n"
    md = re.sub(r"```dia\n((?:(?!```).*\n)*)```\ncaption: (.*)", lambda m: hold(dia(m[1], m[2])), md)
    for k, v in SUB.items(): md = md.replace("{{%s}}" % k, hold(v) if v.startswith("<") else v)
    md = re.sub(r"\{\{code:(.*?)\}\}", lambda m: hold(code(region(m[1])[0], "python", region(m[1])[1])), md)
    md = re.sub(r"```(\w+)\n(.*?)```", lambda m: hold(code(m[2].rstrip(), m[1])), md, flags=re.S)
    def fig(m):
        s = (OUT / f"{m[1]}.svg").read_text().replace('role="img"', f'role="img" aria-label="{esc(m[2])}"', 1)
        return hold(f"<figure class='chart'>{s}<figcaption>{esc(m[2])}</figcaption></figure>")
    md = re.sub(r"\{\{fig:(\w+)\|(.*?)\}\}", fig, md)
    md = re.sub(r"\{\{img:([\w.]+)\|(.*?)\}\}", lambda m: hold(f'<figure><img alt="{esc(m[2])}" src="data:image/jpeg;base64,{base64.b64encode((OUT / m[1]).read_bytes()).decode()}"><figcaption>{esc(m[2])}</figcaption></figure>'), md)
    md = re.sub(r"\*\*Size it yourself:\*\* \{\{widget:vram\}\}", "### Size it yourself\n\n{{widget:vram}}", md)
    md = re.sub(r"\{\{widget:(\w+)\}\}", lambda m: hold(WID[m[1]]), md)
    md = re.sub(r"^\$\$(.*?)\$\$$", lambda m: hold(f'<p class="math">{m[1]}</p>'), md, flags=re.M)
    def call(m):
        body = re.sub(r"^> ?", "", m[3], flags=re.M); lead = {"say": "Say it like this", "trap": "Trap", "real": "In the real world"}[m[1]]
        return hold(f'<aside class="{m[1]}"><p class="k">{lead}</p><h4>{esc(m[2], False)}</h4>{markdown.markdown(body)}</aside>')
    md = re.sub(r"^> \[!(\w+)\] (.*)\n((?:>.*\n?)*)", call, md, flags=re.M)
    md = re.sub(r"(?m)^((?!- |\d+\. |\||\s|$).+)\n(?=- |1\. )", r"\1\n\n", md)
    h = markdown.markdown(md, extensions=["tables", "sane_lists"])
    def tab(m):
        rows = [re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S) for r in re.findall(r"<tr>(.*?)</tr>", m[0], re.S)]
        width = sum(max(len(re.sub("<.*?>", "", r[i])) for r in rows if i < len(r)) for i in range(len(rows[0])))
        return ('<div class="scroll">' + m[0] + "</div>") if len(rows[0]) < 4 or width < 62 else m[0].replace("<table>", '<table class="stack">')
    h = re.sub(r"<table>.*?</table>", tab, h, flags=re.S)
    for _ in range(3): h = re.sub(r"<p>HOLD(\d+)X</p>|HOLD(\d+)X", lambda m: keep[int(m[1] or m[2])], h)
    assert not re.search(r"HOLD\d+X", h)
    assert "{{" not in re.sub(r"<pre.*?</pre>", "", h, flags=re.S), re.search(r"\{\{.{40}", h)
    return h

chs, seen = [], {}
for f in sorted((B / "chapters").glob("*.md")):
    s = f.read_text(); t, part, blurb, body = re.match(r"# ([^\n]*)\npart: ([^\n]*)\nblurb: ([^\n]*)\n(.*)", s, re.S).groups(); i = seen.get(part, 0); seen[part] = i + 1
    chs.append(dict(id=f.stem[3:], title=t, part=part, blurb=blurb, body=render(body), color=COLORS[part][i % len(COLORS[part])], mins=max(3, round(len(body.split()) / 190))))
ink = lambda c: "#141414" if c in ("#ffcf24", "#f59322", "#f7a840") else "#fff"
svg = lambda i: f'<svg viewBox="0 0 100 70" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round">{MOTIF[i]}</svg>'
shelf = '<div class="shelf">'
for c in chs:
    shelf += f'<a class="folder" href="#{c["id"]}" style="--c:{c["color"]};--on:{ink(c["color"])}"><strong>{c["title"]}</strong>{svg(c["id"])}<span>{c["part"]}</span></a>'
shelf += "</div>"
arts = ""
for n, c in enumerate(chs):
    p, x = (chs[n - 1] if n else None), (chs[n + 1] if n + 1 < len(chs) else None)
    nav = '<nav class="pn" aria-label="Chapters">' + (f'<a href="#{p["id"]}">Back: {p["title"]}</a>' if p else "<span></span>") + (f'<a href="#{x["id"]}">Next: {x["title"]}</a>' if x else '<a href="#quiz">Next: Quiz</a>') + "</nav>"
    arts += f'<article id="{c["id"]}" data-t="{esc(c["title"])}" hidden><header style="--c:{c["color"]};--on:{ink(c["color"])}"><div><p>{c["part"]}</p><h1>{c["title"]}</h1><p class="bl">{c["blurb"]}</p></div>{svg(c["id"])}</header><div class="text">{c["body"]}{nav}</div></article>'
QA, sec = [], ""
for l in (B / "chapters/qa.txt").read_text().strip().split("\n"):
    if l[0] == "@": sec = l[2:]
    else: a, b = l.split("|"); QA.append([sec, a, b])
qa = "".join(f"<h3>{esc(s)}</h3>" + "".join(f"<details><summary>{esc(a)}</summary><p>{esc(b)}</p></details>" for t, a, b in QA if t == s) for s in dict.fromkeys(x[0] for x in QA))
page = (R / "template.html").read_text()
for k, v in {**META, "JS": JS, "SHELF": shelf, "ARTS": arts, "QALIST": qa, "NQ": str(len(QA)), "NCH": str(len(chs)), "QAJSON": json.dumps(QA, ensure_ascii=False).replace("<", "\\u003c")}.items(): page = page.replace(f"%%{k}%%", v)
(B / "site").mkdir(exist_ok=True); (B / "site/index.html").write_text(page); print(len(page) // 1024, "KB", len(chs), "chapters", len(QA), "questions")
