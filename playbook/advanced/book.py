"""Volume 5: look and interactive tools."""
COLORS = {"The plan": ["#ffcf24"], "Big machines": ["#35536f", "#284159", "#35536f", "#284159"], "New designs": ["#2563eb", "#1d4bb8"], "Learning to think": ["#d93a22", "#b92f1c"],
          "Understanding": ["#6a45d8", "#5633b8", "#7552dc"], "Beyond text": ["#0b7a75", "#08625e", "#0b7a75", "#08625e", "#0b7a75"], "Get hired": ["#f59322", "#ffcf24"]}
dots = lambda ps, r=3: "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor" stroke="none"/>' for x, y in ps)
MOTIF = {
"start": '<path d="M6 62L34 18 48 40 62 8 94 62z"/><path d="M62 8v-4h12v7H62" fill="currentColor"/>',
"gpus": '<rect x="6" y="14" width="88" height="42"/><circle cx="32" cy="35" r="13"/><circle cx="68" cy="35" r="13"/><path d="M32 22v26M19 35h26M68 22v26M55 35h26M16 56v8M28 56v8M40 56v8"/>',
"distributed": '<circle cx="50" cy="35" r="27" stroke-dasharray="6 5"/>' + dots([(50, 8), (74, 22), (74, 48), (50, 62), (26, 48), (26, 22)], 7),
"scaling": '<path d="M10 6v56h84M16 12L90 54"/>' + dots([(22, 15), (40, 26), (58, 36), (76, 46)], 5),
"inference": '<path d="M58 4L26 40h22l-8 27 34-38H52z"/>',
"moe": "".join(f'<rect x="{10+c*22}" y="{12+r*26}" width="15" height="19"' + (' fill="currentColor"' if (r, c) in ((0, 2), (1, 0)) else "") + '/>' for r in range(2) for c in range(4)),
"architectures": '<path d="M6 35c8-36 16-36 22 0s14 36 22 0 14-36 22 0 14 36 22 0M6 35h88"/>',
"reasoning": '<path d="M50 62V46M50 46c-10 0-20-8-20-20a20 20 0 0 1 40 0c0 12-10 20-20 20zM40 62h20M50 46V28M42 24l8 6 8-6"/>',
"thinking-longer": '<circle cx="50" cy="35" r="28"/><path d="M50 16v19l14 9"/>',
"interpretability": '<circle cx="42" cy="30" r="22"/><path d="M58 46l24 20" stroke-width="6"/>' + dots([(36, 24), (48, 24), (42, 36)], 4) + '<path d="M36 24l12 0-6 12z"/>',
"safety": '<path d="M50 5l32 11v20c0 16-14 26-32 30C32 62 18 52 18 36V16z"/><path d="M50 20v20"/>' + dots([(50, 50)], 4),
"uncertainty": '<path d="M8 60C34 60 34 10 50 10s16 50 42 50M30 64V46M70 64V46"/>',
"worlds": '<circle cx="50" cy="35" r="28"/><path d="M22 35h56M50 7c-18 16-18 40 0 56M50 7c18 16 18 40 0 56"/>',
"robots": '<rect x="28" y="20" width="44" height="34"/><path d="M50 20V8M28 34H16v14M72 34h12v14M40 54v12M60 54v12"/>' + dots([(42, 35), (58, 35), (50, 7)], 4),
"three-d": '<path d="M50 5l32 15v30L50 65 18 50V20zM18 20l32 15 32-15M50 35v30"/>',
"science": '<path d="M40 6h20M44 6v20L20 62h60L56 26V6M30 48h40"/>' + dots([(44, 55), (57, 54)], 3),
"privacy": '<rect x="22" y="30" width="56" height="34"/><path d="M34 30V20a16 16 0 0 1 32 0v10M50 48v7"/>' + dots([(50, 45)], 5),
"interviews": '<path d="M8 10h48v26H30L20 46V36H8zM92 28H64v26h12l8 9v-9h8z"/>',
"sources": '<path d="M14 8h12v56H14zM30 14h10v50H30zM44 8h14v56H44zM64 14l11-3 13 50-11 3z"/>'}
f = lambda i, l, v: f'<div class="f"><label for="{i}">{l}</label><input id="{i}" type="number" inputmode="decimal" min="0" value="{v}"></div>'
WID = {"train": '<div class="tool" id="tr">' + f("t-n", "Parameters (billions)", 7) + f("t-d", "Training tokens (trillions)", 2) + f("t-g", "GPUs", 512) + f("t-f", "Speed of each (trillion operations/s)", 1000) + f("t-e", "Efficiency (%)", 40) + f("t-c", "Price per GPU-hour ($)", 2.5) + '<output id="t-out"></output></div>'}
JS = r'''const tr=()=>{const g=i=>Math.max(0,+$(i).value||0),n=g('t-n')*1e9,d=g('t-d')*1e12,u=g('t-g'),ops=6*n*d,s=ops/(u*g('t-f')*1e12*Math.min(100,g('t-e'))/100),h=s/3600*u,F=x=>x.toLocaleString('en-US',{maximumFractionDigits:x<10?1:0}),t=s<86400?F(s/3600)+' hours':F(s/86400)+' days';$('t-out').innerHTML=isFinite(s)&&s>0?`<b>${t}</b>, about $${F(h*g('t-c'))}<br>${ops.toExponential(1).replace('e+',' × 10^')} operations, ${F(h)} GPU-hours<br>${F(d/n)} tokens per parameter<br>Weights and Adam state in full precision: ${F(n*16/1e9)} GB, or ${F(n*16/1e9/u)} GB per GPU if spread evenly`:'<b>Fill in every box</b> All numbers must be above zero.'};$('tr').addEventListener('input',tr);tr();
'''
META = dict(TITLE="Advanced AI playbook", H1="The advanced AI playbook", KEY="playbook-quiz-advanced", PH="Search, e.g. speculative decoding",
  INTRO="Volume 5. Nineteen folders on what comes after the basics: giant training runs, fast inference, reasoning, looking inside models, robots, science and privacy. Skim all of it, then go deep in one. In a hurry? Read GPUs, Fast inference and Reasoning by reinforcement.",
  SEARCH="An advanced AI handbook shown as a shelf of coloured folders. Covers GPU performance, distributed training, scaling laws, inference, mixture of experts, state space models, reinforcement learning for reasoning, test-time compute, interpretability, alignment, uncertainty, world models, robotics, 3D vision, AI for science, federated learning and differential privacy, with tested code and charts. Includes a training-run calculator and a flashcard quiz. Also: ML systems, research engineer interview prep.")
