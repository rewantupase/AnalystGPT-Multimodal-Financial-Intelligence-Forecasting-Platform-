"""Volume 1: look, numbers and interactive tools."""
import html
COLORS = {"The plan": ["#ffcf24"], "Foundations": ["#2563eb", "#2f72df", "#1d4bb8"], "Language models": ["#d93a22", "#c9321d", "#d2492f", "#a82a1a", "#d93f2a"],
          "AI engineering": ["#6a45d8", "#7552dc", "#5633b8", "#7650e0", "#4b2ba3", "#7a58d8"], "Software": ["#0b7a75", "#0d7f79", "#08625e", "#0f8580"], "Get hired": ["#f59322", "#f7a840", "#ffcf24"]}
MOTIF = {  # 100 x 70 line art, one per chapter
"start": '<path d="M8 60C30 60 22 36 44 36S62 12 92 10"/><circle cx="8" cy="60" r="4"/><circle cx="44" cy="36" r="4"/><path d="M80 6l13 3-8 11"/>',
"maths": '<path d="M12 62V8M6 56h88M12 56L70 20M12 56L84 44"/><path d="M62 18l9 2-5 8M76 40l9 4-8 5"/><path d="M36 41a28 28 0 0 1 5 10"/>',
"classical": '<path d="M6 60C26 58 30 16 50 16S74 58 94 60M50 8v56" /><path d="M6 64h88M66 60V40M74 62V52M34 60V40M26 62V52"/>',
"deep-learning": ''.join(f'<path d="M14 {a}L50 {b}M50 {b}L86 {c}"/>' for a in (18, 52) for b in (10, 35, 60) for c in (22, 48)) + ''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="currentColor"/>' for x, y in ((14,18),(14,52),(50,10),(50,35),(50,60),(86,22),(86,48))),
"transformers": ''.join(f'<path d="M{x} 58C{x} {58-(86-x)*.62:.0f} 86 {58-(86-x)*.62:.0f} 86 58"/>' for x in (14, 32, 50, 68)) + ''.join(f'<rect x="{x-6}" y="58" width="12" height="7" fill="currentColor"/>' for x in (14, 32, 50, 68, 86)),
"training": '<path d="M8 8C14 48 34 58 92 60"/><path d="M8 20C18 40 40 46 92 48" stroke-dasharray="4 4"/><circle cx="92" cy="60" r="4" fill="currentColor"/>',
"rl-robotics": '<path d="M18 64V50L42 22L72 30M8 64h22M72 30l10-7M72 30l9 9"/><circle cx="18" cy="50" r="5"/><circle cx="42" cy="22" r="5"/><circle cx="72" cy="30" r="4"/><rect x="82" y="50" width="12" height="14"/>',
"inference": ''.join(f'<path d="M8 {y}h{w}" stroke-width="6"/>' for y, w in ((12, 84), (26, 52), (40, 70), (54, 30))),
"multimodal": ''.join(f'<rect x="{10+c*21}" y="{6+r*16}" width="17" height="12" fill="currentColor" fill-opacity="{.12+((c*3+r*2)%5)*.2:.2f}" stroke="none"/>' for r in range(4) for c in range(4)),
"prompts": '<path d="M10 12h80v36H44L30 62V48H10z"/><path d="M22 25h54M22 35h34"/>',
"rag": '<rect x="10" y="10" width="26" height="36"/><rect x="18" y="16" width="26" height="36" /><circle cx="66" cy="34" r="15"/><path d="M77 45l14 16M24 26h14M24 34h14"/>',
"agents": '<path d="M74 20A28 26 0 1 0 78 44"/><path d="M78 8l-3 13-13-3"/><circle cx="50" cy="35" r="7" fill="currentColor"/>',
"evals": '<path d="M12 18l6 6 10-12M12 40l6 6 10-12M14 56l12 10M26 56L14 66M40 18h50M40 40h36M40 61h44"/>',
"security": '<path d="M50 5l32 10v20c0 16-14 26-32 31-18-5-32-15-32-31V15z"/><path d="M50 26v14M43 26a7 7 0 1 1 14 0"/>',
"operations": '<path d="M4 38h22l7-22 12 44 9-34 6 12h34"/>',
"coding": '<path d="M34 14L12 35l22 21M66 14l22 21-22 21M58 8L42 62"/>',
"backend": '<ellipse cx="50" cy="14" rx="30" ry="8"/><path d="M20 14v42c0 5 13 8 30 8s30-3 30-8V14M20 28c0 5 13 8 30 8s30-3 30-8M20 42c0 5 13 8 30 8s30-3 30-8"/>',
"system-design": '<rect x="6" y="27" width="20" height="16"/><rect x="40" y="6" width="20" height="16"/><rect x="40" y="48" width="20" height="16"/><rect x="74" y="27" width="20" height="16"/><path d="M26 35h7V14h7M33 35v21h7M60 14h7v21h7M60 56h7V35"/>',
"ai-design": '<path d="M8 8h84L62 36v26H38V36z"/><path d="M24 22h52"/>',
"projects": '<path d="M10 62h80M18 62V40h16v22M42 62V26h16v36M66 62V10h16v52"/>',
"interviews": '<path d="M8 10h48v26H30L20 46V36H8zM92 28H64v26h12l8 9v-9h8z"/>',
"sources": '<path d="M14 8h12v56H14zM30 14h10v50H30zM44 8h14v56H44zM64 14l11-3 13 50-11 3z"/>'}

gpt, rl = J("gpt"), J("rl"); q = gpt["quant"]
SUB = {"gpt_params": f'{gpt["params"]:,}', "gpt_minutes": f'{gpt["train_seconds"]/60:.1f}', "arm1": f'{rl["angles"][0]:.0f}', "arm2": f'{rl["angles"][1]:.0f}',
 "quant_text": f'Loss was {q["32"]:.3f} at full precision, {q["8"]:.3f} at 8 bits, {q["4"]:.3f} at 4 bits, and {q["2"]:.2f} at 2 bits, where the model falls apart.',
 "samples": '<div class="samples">' + "".join(f'<div><b>After {s} steps</b><pre>{html.escape(t)}</pre></div>' for s, t in gpt["samples"].items()) + "</div>"}
WID = {"vram": '''<div class="tool" id="vram"><div class="f"><label for="v-size">Parameters (billions)</label><input id="v-size" type="number" inputmode="decimal" min="0.1" step="any" value="8"></div>
<div class="f"><label for="v-bits">Weight precision</label><select id="v-bits"><option value="16">16-bit</option><option value="8">8-bit</option><option value="4">4-bit</option></select></div>
<div class="f"><label for="v-layers">Layers</label><input id="v-layers" type="number" inputmode="numeric" min="1" value="32"></div><div class="f"><label for="v-kv">KV heads × head size</label><input id="v-kv" type="number" inputmode="numeric" min="1" value="1024"></div>
<div class="f"><label for="v-ctx">Tokens per user</label><input id="v-ctx" type="number" inputmode="numeric" min="1" value="8192"></div><div class="f"><label for="v-users">Users at once</label><input id="v-users" type="number" inputmode="numeric" min="1" value="16"></div><output id="v-out" for="v-size v-bits v-layers v-kv v-ctx v-users"></output></div>''',
"sampling": '''<div class="tool" id="samp"><p class="full">Next word after “The market reacted with”. Example scores, made up for illustration.</p><div class="f"><label for="s-t">Temperature <b id="s-tv"></b></label><input id="s-t" type="range" min="0.1" max="2" step="0.05" value="0.8"></div>
<div class="f"><label for="s-p">Top-p <b id="s-pv"></b></label><input id="s-p" type="range" min="0.1" max="1" step="0.05" value="0.9"></div><div id="s-bars" class="full"></div></div>'''}

META = dict(TITLE="AI engineer playbook", H1="The AI engineer playbook", KEY="playbook-quiz", PH="Search, e.g. KV cache",
  INTRO='22 folders, from first principles to the job offer. The charts come from running the code that sits beside them. Short on time? Read Transformers, RAG, Agents and Evals, then take the quiz.',
  SEARCH='A handbook for becoming an AI engineer, shown as a shelf of coloured folders. Chapters cover maths, machine learning, transformers, training, inference, RAG, agents, evals, security, system design, coding and interviews, with diagrams, measured charts and tested code. Includes a GPU memory calculator, a sampling playground and a flashcard quiz. Also: study guide, interview prep, textbook, cheat sheet.')
JS = r"""const vr=()=>{const n=i=>Math.max(0,+$(i).value||0),w=n('v-size')*n('v-bits')/8,per=2*n('v-layers')*n('v-kv')*2,k=per*n('v-ctx')*n('v-users')/1e9,t=(w+k)*1.1;$('v-out').innerHTML=`<b>${t.toFixed(1)} GB</b> with 10% overhead<br>Weights ${w.toFixed(1)} GB, KV cache ${k.toFixed(1)} GB (${(per/1024).toFixed(0)} KB per token at 16-bit)`};$('vram').addEventListener('input',vr);vr();
const W=[['caution',3.2],['relief',2.9],['surprise',2.4],['a',1.9],['optimism',1.7],['fear',1.1],['joy',.2],['bananas',-1.6]];
const sp=()=>{const t=+$('s-t').value,p=+$('s-p').value,z=W.map(w=>Math.exp(w[1]/t)),s=z.reduce((a,b)=>a+b);let c=0;$('s-tv').textContent=t.toFixed(2);$('s-pv').textContent=p.toFixed(2);const keep=z.map(v=>{const k=c<p-1e-9;c+=v/s;return k}),ks=z.reduce((a,v,i)=>a+(keep[i]?v:0),0);$('s-bars').innerHTML=W.map((w,i)=>{const v=keep[i]?100*z[i]/ks:0;return`<div class="r${keep[i]?'':' off'}"><span>${w[0]}</span><i style="width:${v}%"></i><span>${keep[i]?v.toFixed(v<1?1:0)+'%':'cut'}</span></div>`}).join('')};$('samp').addEventListener('input',sp);sp();
"""
