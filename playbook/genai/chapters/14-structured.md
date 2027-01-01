# Structured output
part: Trust
blurb: Getting valid JSON every time, and why valid is not the same as right.

Code needs exact shapes. Asking nicely gives you "Sure! Here is your JSON:" one time in fifty.

## How a guarantee works

At each step the model scores every possible token. Before choosing, **forbid the tokens that would break the format**. After `{"mood":` only `"good"` or `"bad"` are allowed.

{{code:grammar.py#grammar}}

| Model | Free | Constrained |
|---|---|---|
| Random scores, knows nothing | 0% valid | **100%** |
| Usually right, sometimes chatty | 24% valid | **100%** |

Random noise produced `{"mood":"good","score":0}`. Perfectly valid, and **completely meaningless**. That is the lesson: a schema guarantees shape, not truth.

Real systems turn a JSON Schema into a state machine and prepare the allowed tokens in advance, so it costs little. Most providers call it structured outputs or strict mode.

## Designing the shape

| Do | Why |
|---|---|
| Put reasoning **before** the answer field | It writes left to right. Afterwards, it is only an excuse |
| Allow "unknown" or null | Otherwise you force it to invent |
| Lists of allowed values | Free text will vary in spelling |
| Describe each field | The model reads the descriptions |
| Keep it flat and small | Deep nesting causes more mistakes |
| Ask for a quote from the source | You can check the quote in code |

## Then check the meaning

1. **Shape**: the schema.
2. **Rules**: total equals the sum of the lines; end is after start; the ID exists.
3. **Evidence**: the quoted text really is in the document.
4. **Repair**: return the specific error, once or twice. Then send it to a person.

## Watch for

- **Cut off.** Output hit the token limit, and the JSON is half finished. Check the stop reason.
- **Refusal.** It may not follow your shape. Handle it separately.
- **Streaming.** Partial JSON needs a tolerant parser.
- **Quality.** Very strict formats can hurt hard reasoning. Let it think freely first, then format in a second step.

> [!say] "Extract fields from 100,000 invoices."
> I'd define a small schema with nullable fields and a source quote for each value, and use strict output so parsing never fails. Code checks totals, dates and that quotes exist. Anything failing goes to a stronger model, then to a person. I'd label 200 invoices across suppliers and measure accuracy *per field*, because one average hides that tax IDs are at 80%. It's not urgent, so I'd use the batch API.
