"""Volume 2: look and interactive tools."""
import json
COLORS = {"The plan": ["#ffcf24"], "Foundations": ["#0b7a75", "#08625e"], "Supervised models": ["#d93a22", "#b92f1c", "#d2492f", "#a02616"], "Beyond labels": ["#6a45d8", "#5633b8", "#7552dc"],
          "Getting it right": ["#2563eb", "#1d4bb8", "#2f72df", "#173f9e"], "Production": ["#1c1c1c", "#3a3a3a"], "Get hired": ["#f59322", "#f7a840", "#ffcf24"]}
bars = lambda hs: "".join(f'<path d="M{12+i*15} 62V{62-h}" stroke-width="9" stroke-linecap="butt"/>' for i, h in enumerate(hs))
dots = lambda ps, r=3: "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor" stroke="none"/>' for x, y in ps)
MOTIF = {
"start": '<path d="M8 62L36 34l16 12L90 10M76 10h14v14"/>' + dots([(18, 44), (30, 52), (46, 34), (60, 46), (72, 22)]),
"statistics": bars([6, 16, 34, 52, 34, 16]),
"data": '<rect x="12" y="8" width="76" height="54"/><path d="M12 22h76M12 36h76M12 49h76M37 8v54M62 8v54"/><path d="M37 22h25v14H37z" fill="currentColor"/>',
"linear": '<path d="M8 60L92 12"/>' + dots([(16, 46), (26, 56), (36, 36), (48, 44), (56, 26), (68, 34), (78, 14), (86, 24)]),
"trees": '<path d="M50 10L26 34M50 10L74 34M26 34L14 58M26 34L38 58M74 34L62 58M74 34L86 58"/>' + dots([(50, 10), (26, 34), (74, 34), (14, 58), (38, 58), (62, 58), (86, 58)], 5),
"boosting": '<path d="M8 14h20v16h18v12h16v9h14v6h16"/><path d="M8 62h84" stroke-dasharray="4 4"/>',
"margins": '<path d="M14 62L72 6"/><path d="M4 50L54 2M34 68L90 16" stroke-dasharray="4 4"/>' + dots([(14, 20), (26, 12), (20, 32), (70, 52), (82, 40), (80, 60)], 4),
"unsupervised": '<circle cx="28" cy="24" r="17"/><circle cx="72" cy="22" r="14"/><circle cx="54" cy="53" r="14"/>' + dots([(22, 20), (32, 18), (28, 31), (68, 18), (76, 26), (49, 50), (59, 56)]),
"validation": "".join(f'<rect x="{10+c*16}" y="{8+r*12}" width="14" height="8" {"fill=\'currentColor\'" if r == c else ""}/>' for r in range(5) for c in range(5)),
"metrics": '<path d="M10 62V8M10 62h82M10 62C12 22 30 12 90 10"/><path d="M10 62L90 10" stroke-dasharray="4 4"/>',
"imbalance": "".join(f'<circle cx="{14+c*12}" cy="{11+r*12}" r="3.4" {"fill=\'currentColor\' stroke-width=\'5\'" if (r, c) == (2, 4) else "stroke-width=\'1.4\'"}/>' for r in range(5) for c in range(7)),
"time": '<path d="M6 42C14 8 22 8 30 36S46 62 54 32 68 8 74 26"/><path d="M74 26c6 18 12 20 20 4M74 26c6 30 12 34 20 24" stroke-dasharray="3 4"/>',
"recommenders": '<path d="M50 8l9 18 20 3-15 14 4 20-18-10-18 10 4-20L21 29l20-3z"/>',
"explain": '<path d="M40 8v56"/><path d="M40 16h46M40 30h26M40 44H20M40 57h10" stroke-width="8" stroke-linecap="butt"/>',
"production": '<circle cx="36" cy="38" r="14"/><circle cx="72" cy="26" r="10"/><path d="M36 18v6M36 52v6M16 38h6M50 38h6M22 24l4 4M50 52l-4-4M22 52l4-4M72 10v6M72 36v6M56 26h6M82 26h6"/>',
"design": '<rect x="6" y="24" width="22" height="22"/><path d="M50 14l18 21-18 21-18-21z" /><circle cx="84" cy="35" r="10"/><path d="M28 35h4M68 35h6"/>',
"coding": '<path d="M34 14L12 35l22 21M66 14l22 21-22 21M58 8L42 62"/>',
"interviews": '<path d="M8 10h48v26H30L20 46V36H8zM92 28H64v26h12l8 9v-9h8z"/>',
"sources": '<path d="M14 8h12v56H14zM30 14h10v50H30zM44 8h14v56H44zM64 14l11-3 13 50-11 3z"/>'}
WID = {"threshold": '''<div class="tool" id="thr"><div class="f"><label for="t-miss">Cost of a missed fraud ($)</label><input id="t-miss" type="number" inputmode="decimal" min="0" value="120"></div><div class="f"><label for="t-alarm">Cost of a false alarm ($)</label><input id="t-alarm" type="number" inputmode="decimal" min="0" value="3"></div>
<div class="f full"><label for="t-cut">Flag payments scoring above <b id="t-cv"></b></label><input id="t-cut" type="range" min="0" max="60" step="1" value="38"></div><div id="t-bars" class="full"></div><output id="t-out" for="t-miss t-alarm t-cut"></output></div>'''}
JS = "const TH=" + json.dumps(J("thresh")).replace(" ", "") + r''';
const th=()=>{const i=+$('t-cut').value,q=TH.q[i],M=Math.max(0,+$('t-miss').value||0),A=Math.max(0,+$('t-alarm').value||0),c=k=>{const tp=TH.f.filter(v=>v>=TH.q[k]).length;return[tp,TH.h[k],(TH.f.length-tp)*M+TH.h[k]*A]},[tp,fp,cost]=c(i),pr=tp+fp?100*tp/(tp+fp):0,re=100*tp/TH.f.length;let b=0;TH.q.forEach((_,k)=>{if(c(k)[2]<c(b)[2])b=k});$('t-cv').textContent=q.toFixed(3);
$('t-bars').innerHTML=[['Precision',pr],['Recall',re]].map(([n,v])=>`<div class="r"><span>${n}</span><i style="width:${v}%"></i><span>${v.toFixed(0)}%</span></div>`).join('');$('t-out').innerHTML=`<b>$${cost.toLocaleString('en-US')}</b> lost: ${TH.f.length-tp} frauds missed, ${fp.toLocaleString('en-US')} false alarms<br>Cheapest cut-off on this data: ${TH.q[b].toFixed(3)}, costing $${c(b)[2].toLocaleString('en-US')}`};$('thr').addEventListener('input',th);th();
'''
META = dict(TITLE="Machine learning playbook", H1="The machine learning playbook", KEY="playbook-quiz-ml", PH="Search, e.g. leakage",
  INTRO="Volume 2. Nineteen folders on learning from data, tested on real card fraud, house prices, census and weather records. In a hurry? Read Linear models, Gradient boosting, Validation and Metrics.",
  SEARCH="A machine learning handbook shown as a shelf of coloured folders. Covers statistics, data preparation, linear models, trees, boosting, clustering, validation, metrics, rare events, forecasting, recommenders, causality, production, design cases and NumPy coding questions, with measured charts and tested code. Includes a fraud threshold calculator and a flashcard quiz. Also: ML study guide, interview prep, textbook.")
