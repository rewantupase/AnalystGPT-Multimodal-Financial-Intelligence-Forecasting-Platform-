# Context engineering
part: Foundations
blurb: Deciding what the model sees at each step. The skill that replaced prompt tricks.

A model knows two things: its training, and what is in front of it right now. You control only the second.

Every token competes for attention. Anthropic's engineering guide puts the goal as finding "the smallest set of high-signal tokens that maximize the likelihood of your desired outcome". And the "Lost in the Middle" study showed models using information at the start and end of a long input better than in the middle.

## What fills the window

```dia
a 0 0 Fixed|instructions, tools
b 1 0 Fetched|documents, memory
c 2 0 History|messages, tool output
d 1 1 *Context window
e 1 2 Next action
a > d
b > d
c > d
d > e
```
caption: After each action, its result joins the history. In a long run, old tool output is usually the largest part, and the least useful.

## What goes wrong

| Failure | Looks like | Fix |
|---|---|---|
| **Overflow** | Early instructions forgotten | Compact, clear |
| **Distraction** | Repeats past actions and stops planning | Shorten history |
| **Confusion** | Picks the wrong one of 60 tools | Fewer tools, loaded when needed |
| **Conflict** | Two documents disagree | Dates, source priority |
| **Poisoning** | One early mistake is repeated as fact | Check before saving; restart clean |

## Five moves

1. **Write it down.** Keep a notes file or plan outside the window. Re-read it when needed.
2. **Fetch when needed.** Hold links, file names and IDs. Load the content only at the moment of use.
3. **Clear.** Drop old tool output. It can be fetched again. This is the safest cut.
4. **Compact.** Near the limit, summarise and restart. Keep decisions, open problems, exact names and numbers. Tune the summary to miss nothing first, then make it shorter.
5. **Separate.** A helper with its own window reads 50 pages and returns half a page.

## The money

Every step re-sends the whole conversation. So without caching, cost grows with the *square* of the steps.

{{code:context.py#cost}}

{{fig:ctxcost|One run with 8,000 fixed tokens and 2,500 tokens of tool output per step. The prices are ratios: check your provider.}}

| 100 steps | Cost in input tokens | Largest window |
|---|---|---|
| No caching | 14.8 million | 285,000 |
| Caching | 1.9 million | 285,000 |
| Caching + clearing | **1.2 million** | **73,000** |

**Caching works on an exact prefix.** One changed character near the top throws away everything after it. So:

- Fixed things first: instructions, tools, then documents, then the conversation.
- No clock or random ID at the top. Put the time at the end.
- Keep tools in a fixed order and add, do not edit.
- Clear in **batches**, because each clearing breaks the cache. At 50 steps, clearing saved only 16%. At 100, it saved 39%.

Anthropic's documentation lists short cache writes at 1.25 times normal input and reads at 0.1 times or less, depending on the model.

## Instructions at the right height

Too low: forty if-then rules, which break on the first new case. Too high: "be helpful". Aim for clear goals, the reasons behind rules, and a few varied examples. Start short, watch it fail, and add only what fixes a failure you saw.

> [!say] "The agent gets worse after 40 steps."
> I'd read a few full transcripts and see what fills the window. Usually it's old tool output. I'd clear results that can be fetched again, keep a running plan and decisions in a file, and move heavy reading to a helper. Then I'd test at the same step counts, since cutting too much makes it forget. I'd also ask whether 40 steps is right, or whether better tools would make it 10.
