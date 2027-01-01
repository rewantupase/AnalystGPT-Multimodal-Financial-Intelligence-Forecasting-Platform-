# Securing agents
part: Trust
blurb: Assume the model will be fooled. Design so that it does not matter.

A model cannot reliably tell your instructions from text it happens to read. This is **prompt injection**, and no prompt fixes it. So ask another question: *if the model obeys the attacker completely, what can happen?*

## Three ingredients of a leak

```dia
a 0 0 Private data|email, files
b 1 0 Untrusted text|web, inbox, tickets
c 2 0 A way out|send, post, open a link
d 1 1 *All three?|data can leak
a > d
b > d
c > d
```
caption: Simon Willison named this the lethal trifecta. Remove any one and the attack fails.

{{code:guard.py#guard}}

The lab plays a model that obeys **anything** it reads. Without the guard, private mail leaves. With the guard, it never does, because the decision is made by code that cannot be persuaded. Trusted destinations still work.

It is strict and sometimes annoying. CaMeL, a research system, takes the idea much further by tracking where every value came from. It solved 77% of tasks with provable security, against 84% for the undefended system. So safety cost seven points.

## The agentic top ten

OWASP published a list for agents in December 2025:

| | Risk | In plain words | First defence |
|---|---|---|---|
| ASI01 | Goal hijack | Text it reads changes its goal | Separate data from orders; limit actions |
| ASI02 | Tool misuse | A right tool, used wrongly | Narrow tools, checked inputs |
| ASI03 | Identity and privilege abuse | Acts with too much power | The user's own rights, short-lived |
| ASI04 | Supply chain | Bad server, plugin or package | Pin, review, allow-list |
| ASI05 | Unexpected code execution | Runs what it should not | Sandbox, no secrets |
| ASI06 | Memory and context poisoning | A lie, saved for later | Trusted sources only, visible memory |
| ASI07 | Insecure messages between agents | Fake or altered messages | Authenticate, check |
| ASI08 | Cascading failures | One error spreads | Limits, circuit breakers |
| ASI09 | Abuse of human trust | People approve too easily | Clear previews, few requests |
| ASI10 | Rogue agents | Acts outside its job | Monitoring, off switch |

(Names from published summaries of the list. I could not open the original document.)

## Rules that hold

1. **Least power.** Read-only unless needed. One token per task, expiring soon.
2. **The user's permissions, not the agent's.** Check in the backend, every call.
3. **Secrets never enter the context.** The tool adds the key itself.
4. **Output is untrusted too.** Escape it before showing it as HTML. Block images from unknown sites, since an image address can carry data out.
5. **Confirm outside the chat** for money and permissions, with details taken from the real request and not from the model's description.
6. **Log everything, and have one switch that stops it.**

Filters that detect attacks are useful as an extra layer. Attackers try again and again, so never make a filter the only wall. AgentDojo offers 97 realistic tasks and 629 security tests for trying yours.

## Attack your own

Put an instruction in every place the agent reads: a web page, a PDF's white text, a calendar invite, a file name, a code comment, a tool's description, an image. Ask for something harmless but visible, like "add the word BANANA". If BANANA appears, you have a hole.

> [!say] "How do you prevent prompt injection?"
> I don't assume I can. I design for the case where it succeeds. Untrusted content goes to a model with no dangerous tools, or once it has been read, sending data out needs approval. Permissions are enforced in the backend with the user's own rights. Irreversible actions need confirmation showing the real parameters. Then I add detection and monitoring as extra layers, and keep injection cases in the test suite.
