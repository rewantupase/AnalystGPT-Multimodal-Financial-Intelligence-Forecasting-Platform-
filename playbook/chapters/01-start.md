# Start here
part: The plan
blurb: What the job is, what interviews test, and a 12-week route through this book.

An AI engineer takes a model that is right most of the time and builds a product people can rely on all of the time. Training the model is usually someone else's job. Yours is everything around it: getting the right information in, checking what comes out, keeping it fast and affordable, and proving that a change made it better.

That means you need three kinds of skill, and most candidates only have one.

```dia
a 0 0 Know the models|transformers, training,|inference, failure modes
b 1 0 Engineer the system|RAG, agents, evals,|security, cost
c 2 0 Ship software|Python, SQL, APIs,|system design
d 1 1 *Hireable AI engineer
a > d
b > d
c > d
```
caption: The model layer gets you respect, the software layer gets you through the coding round, and the middle layer is what you are hired for.

## What employers ask for

Published analyses of 2026 job posts use different samples, so treat these as direction rather than precise truth.

| Signal | Share | Sample |
|---|---|---|
| Python | about 71% | 3,449 AI engineer posts, May 2026 |
| LLM experience | about 66% | same |
| RAG by name | about 40% | same |
| RAG by name | about 36% | separate study of 1,000+ descriptions |

One skill is easy to miss from job posts: **evaluation**. Some write-ups note that it is rarely listed by name, yet interview reports say you will be asked how you test your system. Most portfolios lack it. If you take one idea from this chapter: **a project with an honest eval beats three projects without one.**

I found no reliable breakdown for India specifically, so check 30 live posts for your target city and count the skills yourself. It takes an hour and it will be more accurate than any article.

## What the interview loop looks like

Candidate reports from 2026 describe four or five rounds, and usually only one is a classic algorithms round.

| Round | What they are really checking | Chapters |
|---|---|---|
| Recruiter screen | Can you explain your work simply? | Projects, Interviews |
| Coding | Clean working code while talking | Coding patterns, Backend |
| LLM depth | Do you know why things work and break? | Transformers to Agents |
| Take-home or live build | Small RAG system or agent, with evals | RAG, Agents, Evals |
| System design | Trade-offs, numbers, failure handling | System design, AI design cases |
| Behavioural | Ownership when things were unclear | Interviews |

## The 12-week plan

Two hours on weekdays and five at the weekend is about 15 hours a week. If you already know an area, take its quiz in the **Quiz** tab first and skip what you can answer aloud.

| Weeks | Read | Build | You are done when |
|---|---|---|---|
| 1 | Maths, Classical ML | Run `backprop.py`, then rewrite it from memory | You can derive "prediction minus truth" on paper |
| 2 | Deep learning, Transformers | Run `gpt.py`; change heads and layers | You can code attention in 15 minutes |
| 3 | Training, RL | Fine-tune a small open model with LoRA | You can say when *not* to fine-tune |
| 4 | Inference | Serve that model; measure time to first token | You can size a GPU on a whiteboard |
| 5 and 6 | Prompts, RAG | RAG over real documents with 50 graded questions | You know your recall@5 and why it fails |
| 7 | Agents, Security | Give it two tools and a step budget | Your loop has tests that need no LLM |
| 8 | Evals, Operations | Add a judge, check it against your own labels | A bad prompt change fails your CI |
| 9 | Backend, System design | Deploy: API, auth, rate limit, traces | A stranger can use it from a URL |
| 10 | AI design cases | Two mock designs a week, aloud, timed | You reach numbers within 10 minutes |
| 11 | Coding patterns | 5 problems a day by pattern | A medium takes you under 25 minutes |
| 12 | Projects, Interviews | Mock interviews, applications | You are interviewing |

Start applying in week 9, not week 12. Early interviews are the best practice you will get.

> [!trap] Watching instead of building
> Reading this book makes you *recognise* answers. Interviews need you to *produce* them. After each chapter, close it and explain the main idea aloud in two minutes. Wherever you get stuck is what you study next.

## How to trust this book

Every code block marked with a file name is cut from a program in the `labs` folder that was run while writing. Every chart comes from those runs, including the ones where the fashionable method lost. Diagrams are drawn by hand. Facts about papers were checked against the papers, and sources are listed at the end.
