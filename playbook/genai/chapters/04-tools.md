# Tools a model can use
part: Foundations
blurb: Names, descriptions, errors and schemas. Interface design for a reader who cannot ask you questions.

The model sees a name, a description and a list of inputs. That *is* your interface. Most "the model is stupid" bugs are really unclear tools.

## Let the code write the schema

{{code:tools.py#tool}}

Given a bad call, `{"status": "lost", "limit": "5"}`, the model gets back:

```text
'customer' is missing; 'status' must be one of ['open', 'shipped', 'returned'];
'limit' must be integer, got "5". Fix and call again.
```

It can repair that in one step. "Error 400" teaches nothing.

## Ten rules

1. **Design for the task, not your API.** One `reschedule_meeting` beats `get_events`, `delete_event` and `create_event`.
2. **Few and distinct.** If *you* hesitate between two tools, so will the model.
3. **Say when to use it**, and when not.
4. **Plain names**: `search_orders`, not `ord_qry_v2`.
5. **Closed choices** wherever possible: lists of allowed values, not free text.
6. **Return little.** Ten useful lines, and a way to ask for more. Never 5,000 rows of JSON.
7. **Return names, not only IDs.** `"Priya S. (u_123)"` prevents mistakes.
8. **Errors explain the fix.**
9. **Safe to repeat.** Accept a request ID so that a retry does not pay twice.
10. **Show danger.** Separate reading from changing. Offer a preview mode.

## Make mistakes impossible

If an agent keeps confusing relative and absolute paths, do not write "please use absolute paths". Make the tool **refuse** relative ones. Designing so that errors cannot happen beats instructions, every time. The SWE-agent paper made this case for coding: a purpose-built interface for the model lifted results well above the same model with a plain shell.

## Let it write code

With 50 tools, the definitions fill the window and each result passes through the model. The alternative: give it a sandbox and let it **write code that calls the tools**. Filtering 10,000 rows happens in the sandbox, and only the answer comes back. The CodeAct paper found up to 30% fewer actions and up to 20% higher success than JSON tool calls in its tests. The price is that you now need a truly secure sandbox.

## Testing tools

Write 20 realistic requests. For each, log which tool was picked, whether inputs were valid, and how many tries it took. Read the failures, change *descriptions*, and run again. Improving tool text is often the cheapest gain in the whole project.

> [!say] "How would you expose a 200-endpoint internal API to an agent?"
> Not as 200 tools. I'd look at the tasks people actually do and build perhaps ten task-shaped tools. For the long tail, a search tool that finds an endpoint's description, plus one generic call with strict permissions, or code execution against a typed client. Read and write get separate credentials, and every write takes an idempotency key.
