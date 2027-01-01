"""Volume 4: look and interactive tools."""
COLORS = {"The plan": ["#ffcf24"], "Foundations": ["#d93a22", "#b92f1c", "#d2492f", "#a02616"], "Building agents": ["#6a45d8", "#5633b8", "#7552dc", "#4a2aa8", "#6a45d8", "#5633b8"],
          "Trust": ["#0b7a75", "#08625e", "#0b7a75", "#08625e"], "Generative media": ["#b3246b", "#951a57"], "Ship it": ["#f59322", "#f7a840", "#f59322", "#ffcf24"]}
dots = lambda ps, r=3: "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor" stroke="none"/>' for x, y in ps)
MOTIF = {
"start": '<path d="M76 22A32 27 0 1 0 82 40"/><path d="M80 6v18H62"/>' + dots([(50, 35)], 7),
"choose": '<path d="M50 62V42L20 14M50 42L80 14M12 24V12h12M88 24V12H76" />',
"context": '<rect x="18" y="5" width="64" height="60"/><path d="M26 15h48M26 25h48M26 35h30" /><path d="M26 50h48" stroke-width="9"/>',
"tools": '<path d="M62 10a16 16 0 0 0-4 20L24 58l8 8 32-32a16 16 0 0 0 21-20l-10 9-10-3-2-9z"/>',
"mcp": '<path d="M6 35h22M28 20v30h12a15 15 0 0 0 0-30zM72 18h14v34H72zM54 27h18M54 43h18M86 35h8"/>',
"harness": '<rect x="24" y="17" width="52" height="36"/><circle cx="50" cy="35" r="9" fill="currentColor"/><path d="M24 17L8 6M76 17L92 6M24 53L8 64M76 53l16 11"/>',
"planning": '<path d="M12 12h12v12H12zM12 30h12v12H12zM12 48h12v12H12zM34 18h54M34 36h54M34 54h34M14 17l4 5 8-11M14 35l4 5 8-11"/>',
"memory": '<path d="M16 16c0-14 68-14 68 0v38c0 14-68 14-68 0zM16 16c0 14 68 14 68 0M16 35c0 14 68 14 68 0"/>',
"agentic-retrieval": '<circle cx="24" cy="24" r="14"/><path d="M34 34l10 10"/><circle cx="66" cy="42" r="18"/><path d="M79 55l12 11"/>',
"multi-agent": '<path d="M50 20L18 50M50 20v30M50 20l32 30"/>' + dots([(50, 14)], 10) + dots([(18, 54), (50, 54), (82, 54)], 7),
"acting": '<rect x="8" y="6" width="84" height="56"/><path d="M8 18h84M46 28l24 12-11 3 7 12-6 3-7-12-7 8z"/>',
"evals": '<path d="M10 62h82M18 62V46M34 62V34M50 62V40M66 62V22M82 62V12" stroke-width="7" stroke-linecap="butt"/>',
"security": '<path d="M50 5l32 11v20c0 16-14 26-32 30C32 62 18 52 18 36V16z"/><path d="M37 35l10 10 18-21"/>',
"structured": '<path d="M32 6c-14 0-8 29-20 29 12 0 6 29 20 29M68 6c14 0 8 29 20 29-12 0-6 29-20 29"/>' + dots([(40, 35), (50, 35), (60, 35)], 4),
"prompts": '<path d="M8 8h84v40H46L30 62V48H8zM20 22h60M20 34h38"/>',
"images": '<rect x="8" y="6" width="84" height="58"/><circle cx="68" cy="22" r="7" fill="currentColor"/><path d="M8 54l26-26 20 20 12-12 26 22"/>',
"voice": "".join(f'<path d="M{10+i*10} {35-h}V{35+h}" stroke-width="5"/>' for i, h in enumerate((5, 14, 26, 12, 30, 20, 9, 16, 4))),
"operations": '<path d="M10 58a40 40 0 1 1 80 0M50 58L70 26"/>' + dots([(50, 58)], 6),
"design": '<rect x="6" y="24" width="22" height="22"/><path d="M50 14l18 21-18 21-18-21z"/><circle cx="84" cy="35" r="10"/><path d="M28 35h4M68 35h6"/>',
"interviews": '<path d="M8 10h48v26H30L20 46V36H8zM92 28H64v26h12l8 9v-9h8z"/>',
"sources": '<path d="M14 8h12v56H14zM30 14h10v50H30zM44 8h14v56H44zM64 14l11-3 13 50-11 3z"/>'}
f = lambda i, l, v, m: f'<div class="f"><label for="{i}">{l}</label><input id="{i}" type="number" inputmode="decimal" min="0" max="{m}" value="{v}"></div>'
WID = {"odds": '<div class="tool" id="od">' + f("o-p", "Each step right (%)", 95, 100) + f("o-n", "Steps in the task", 20, 1000) + f("o-c", "Bad steps the checker catches (%)", 50, 100) + f("o-t", "Tries allowed per step", 3, 20) + '<div id="o-bars" class="full"></div><output id="o-out"></output></div>'}
JS = r'''const od=()=>{const g=(i,m)=>Math.min(m,Math.max(0,+$(i).value||0)),p=g('o-p',100)/100,n=Math.round(g('o-n',1000)),c=g('o-c',100)/100,t=Math.max(1,Math.round(g('o-t',20))),q=(1-p)*c;let s=0;for(let i=0;i<t;i++)s+=q**i;const a=100*p**n,b=100*(p*s)**n,r=x=>x>0&&x<1?'under 1%':Math.round(x)+'%';$('o-bars').innerHTML=[['No checker',a],['With checker',b]].map(([l,v])=>`<div class="r"><span>${l}</span><i style="width:${v}%"></i><span>${r(v)}</span></div>`).join('');$('o-out').innerHTML=`<b>${r(b)}</b> of ${n}-step tasks finish correctly<br>Three customers in a row all served well: ${r(b**3/1e4)}`};$('od').addEventListener('input',od);od();
'''
META = dict(TITLE="Agentic and GenAI playbook", H1="The agentic and GenAI playbook", KEY="playbook-quiz-genai", PH="Search, e.g. prompt injection",
  INTRO="Volume 4. Twenty-one folders on building agents and generative products that hold up: context, tools, memory, evals, security, images and voice. In a hurry? Read Context engineering, The harness, Evaluating agents and Securing agents.",
  SEARCH="A handbook on agentic and generative AI shown as a shelf of coloured folders. Covers workflows and agents, context engineering, tools, the 2026 MCP specification, durable harnesses, planning, memory, agentic retrieval, multi-agent systems, coding and computer agents, evals, security, structured output, image and video generation, voice, operations and design cases, with tested code. Includes a reliability calculator and a flashcard quiz. Also: AI agent study guide, LLM engineering interview prep.")
