"""Volume 3: look and interactive tools."""
COLORS = {"The plan": ["#ffcf24"], "Foundations": ["#2563eb", "#1d4bb8", "#2f72df", "#173f9e", "#2563eb", "#1d4bb8"], "Vision": ["#d93a22", "#b92f1c"], "Sequences": ["#0b7a75", "#08625e"],
          "Generating": ["#6a45d8", "#5633b8", "#7552dc"], "Beyond images": ["#b3246b", "#951a57"], "Practice": ["#35536f", "#284159", "#35536f"], "Get hired": ["#f59322", "#ffcf24"]}
dots = lambda ps, r=3: "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor" stroke="none"/>' for x, y in ps)
L = [(14, [14, 35, 56]), (50, [8, 26, 44, 62]), (86, [24, 46])]
net = "".join(f'<path d="M{a} {y}L{b} {z}" stroke-width="1.3"/>' for (a, p), (b, q) in zip(L, L[1:]) for y in p for z in q) + dots([(x, y) for x, p in L for y in p], 5)
sq = lambda x, y, s, f=0: f'<rect x="{x}" y="{y}" width="{s}" height="{s}"' + (' fill="currentColor"' if f else "") + '/>'
MOTIF = {
"start": '<path d="M50 8L88 24 50 40 12 24zM12 35l38 16 38-16M12 46l38 16 38-16"/>',
"tensors": net,
"autograd": '<path d="M8 20h70M68 10l12 10-12 10M92 50H22M32 40L20 50l12 10" /><path d="M8 20h70" stroke-width="5"/>',
"signals": '<path d="M6 35c6-34 12-34 18 0s12 34 18 0 12-34 18 0 12 34 18 0 8-24 16-22"/><path d="M6 62c30 0 58 0 88 0" stroke-dasharray="4 4"/>',
"optimisers": '<path d="M8 8c6 62 78 62 84 0"/><path d="M17 30l16 18 14-3" />' + dots([(17, 30), (33, 48), (47, 45)], 4),
"overfitting": '<path d="M6 52C14 4 22 70 32 30S44 4 52 40 64 62 72 22 86 30 94 12"/>' + dots([(13, 32), (26, 44), (41, 18), (56, 50), (73, 21), (88, 22)], 4),
"convolution": "".join(sq(14 + 12 * c, 5 + 12 * r, 12, (r, c) in ((1, 1), (1, 2), (2, 1), (2, 2))) for r in range(5) for c in range(6)),
"vision": '<path d="M6 35c20-30 68-30 88 0-20 30-68 30-88 0z"/><circle cx="50" cy="35" r="14"/><circle cx="50" cy="35" r="5" fill="currentColor"/>',
"sequences": "".join(f'<rect x="{6+c*32}" y="26" width="20" height="20"/>' for c in range(3)) + '<path d="M26 36h12M58 36h12M90 36h6M16 62V46M48 62V46M80 62V46M16 26V12M48 26V12M80 26V12"/>',
"attention": "".join(f'<path d="M{12+i*19} 58L50 14" stroke-width="{w}"/>' for i, w in enumerate((1, 6, 2, 4, 1))) + dots([(12 + i * 19, 60) for i in range(5)] + [(50, 12)], 5),
"autoencoders": '<path d="M8 8l32 18v18L8 62zM92 8L60 26v18l32 18z"/><path d="M50 27v16" stroke-width="7"/>',
"gans": '<circle cx="42" cy="30" r="21"/><path d="M57 45l24 21" stroke-width="6"/><path d="M33 30q9-12 18 0q-9 12-18 0z"/>',
"flow": "".join(f'<path d="M8 {y}C40 {y} 50 {35+(y-35)*.3} 88 {35+(y-35)*.2}"/>' for y in (8, 22, 35, 48, 62)) + '<path d="M80 26l12 9-12 9"/>',
"self-supervised": "".join(sq(20 + 20 * c, 5 + 20 * r, 20, (r + c) % 2) for r in range(3) for c in range(3)),
"graphs": '<path d="M20 20L50 10 80 22 64 44 84 60M50 10L64 44 30 58 20 20M30 58L64 44"/>' + dots([(20, 20), (50, 10), (80, 22), (64, 44), (84, 60), (30, 58)], 6),
"practice": '<rect x="28" y="13" width="44" height="44"/><rect x="40" y="25" width="20" height="20" fill="currentColor"/><path d="M36 13V4M50 13V4M64 13V4M36 66v-9M50 66v-9M64 66v-9M28 21h-9M28 35h-9M28 49h-9M72 21h9M72 35h9M72 49h9"/>',
"debugging": '<ellipse cx="50" cy="40" rx="15" ry="21"/><path d="M50 19v42M35 32L18 22M35 42H14M36 52L20 62M65 32l17-10M65 42h21M64 52l16 10M43 20l-7-12M57 20l7-12"/>',
"compression": '<path d="M10 35h22M24 26l9 9-9 9M90 35H68M76 26l-9 9 9 9"/><rect x="40" y="25" width="20" height="20" fill="currentColor"/>',
"interviews": '<path d="M8 10h48v26H30L20 46V36H8zM92 28H64v26h12l8 9v-9h8z"/>',
"sources": '<path d="M14 8h12v56H14zM30 14h10v50H30zM44 8h14v56H44zM64 14l11-3 13 50-11 3z"/>'}
f = lambda i, l, v: f'<div class="f"><label for="{i}">{l}</label><input id="{i}" type="number" inputmode="numeric" min="0" value="{v}"></div>'
WID = {"conv": '<div class="tool" id="cv">' + f("c-in", "Input size (pixels)", 224) + f("c-k", "Window size", 7) + f("c-s", "Stride", 2) + f("c-p", "Padding", 3) + f("c-ci", "Channels in", 3) + f("c-co", "Channels out", 64) + '<output id="c-out"></output></div>'}
JS = r'''const cv=()=>{const g=i=>Math.max(0,Math.floor(+$(i).value||0)),n=g('c-in'),k=g('c-k'),s=Math.max(1,g('c-s')),p=g('c-p'),a=g('c-ci'),b=g('c-co'),o=Math.floor((n+2*p-k)/s)+1,w=k*k*a*b+b,F=x=>x.toLocaleString('en-US');$('c-out').innerHTML=o<1||k<1?'<b>Does not fit</b> The window is larger than the padded picture.':`<b>${F(o)} × ${F(o)}</b> with ${F(b)} channels<br>${F(w)} weights, ${F(k*k*a*b*o*o)} multiplications per picture<br>A dense layer doing the same would need ${(n*n*a*o*o*b).toExponential(1).replace('e+',' × 10^')} weights`};$('cv').addEventListener('input',cv);cv();
'''
META = dict(TITLE="Deep learning playbook", H1="The deep learning playbook", KEY="playbook-quiz-dl", PH="Search, e.g. skip connection",
  INTRO="Volume 3. Twenty folders on neural networks, from a hand-built gradient engine to image generators, every experiment run on a laptop-sized CPU. In a hurry? Read Keeping signals alive, Attention and Debugging networks.",
  SEARCH="A deep learning handbook shown as a shelf of coloured folders. Covers tensors, backpropagation, initialisation, optimisers, overfitting, convolutions, vision, RNNs, attention, VAEs, GANs, flow matching, self-supervised learning, graph networks, PyTorch practice, debugging and compression, with measured charts and tested code. Includes a convolution calculator and a flashcard quiz. Also: neural network study guide, PyTorch interview prep, textbook.")
