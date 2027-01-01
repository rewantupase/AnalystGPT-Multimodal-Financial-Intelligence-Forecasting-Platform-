# Voice and documents
part: Generative media
blurb: Conversation at human speed, and reading pages the way people do.

## Two ways to build a voice agent

```dia
a 0 0 Speech
b 1 0 Speech|to text
c 2 0 *Language|model
d 3 0 Text|to speech
e 4 0 Reply
a > b
b > c
c > d
d > e
```
caption: The cascade. Each arrow is text, so you can log it, check it and change it.

| | Cascade | Speech-to-speech |
|---|---|---|
| Hears tone, laughter | Lost in the text | Yes |
| Can inspect and filter | **At every step** | Harder |
| Swap one part | Yes | No |
| Speed | Good if streamed well | Often good |

Vendor guides in 2026 still describe the cascade as the usual production choice, mainly because you can add checks and retrieval between the steps.

## Where the time goes

People answer one another in a few hundred milliseconds. A long gap feels broken. An *example* budget, to replace with your own measurements:

| Step | Milliseconds |
|---|---|
| Network in and out | 100 |
| Deciding you have finished | 250 |
| Final words of the transcript | 100 |
| First words from the model | 300 |
| First sound of speech | 120 |
| **Until you hear something** | **870** |

Phone lines add more. Averages mislead here: one developer's published test had a middle value of 1.4 seconds, and 3.4 at the 95th percentile.

**Make it feel fast**: stream every stage, so speech starts at the first full phrase. Say something useful before slow tools ("Let me look at that order"). Use a small model for easy turns. Keep answers short.

## Knowing when to speak

The hardest part of voice. Too quick, and you interrupt someone who is thinking. Too slow, and it feels dead. Silence alone is a poor signal: "My number is nine eight…" is not finished. Use a model that reads the words and the tune of the voice.

**Being interrupted**: stop at once, and record only *what was actually heard*. Otherwise the model believes it said things that it never did.

## Speaking to everyone

- Test **your** users: accents, traffic noise, cheap phones, Hindi and English in one sentence.
- **Word error rate** = (wrong + missing + added words) / words spoken. Measure names, numbers and addresses separately. "15" heard as "50" is one error and a disaster.
- Repeat back anything that matters.
- Say that it is an AI. Get consent for recording, and for cloning a voice.

Whisper, trained on 680,000 hours of audio, made good transcription free for everyone. It can also invent sentences during silence, so detect speech first.

## Documents

A PDF is not text. It has tables, columns, stamps and handwriting.

| Approach | Good for |
|---|---|
| Extract the text layer | Digital PDFs. Fast, exact |
| OCR + layout | Scans at high volume |
| **Vision model on the page** | Tables, forms, charts. Costs more, and can misread digits |
| Both, compared | Money and medicine |

Ask for the page and position of each value, so a person can check with one look. Send pages at enough resolution: small print vanishes when shrunk.

> [!say] "Our voice bot talks over people."
> I'd pull calls where both spoke at once and sort them: turn end called too early, echo of its own voice, or background noise. For early calls, I'd use a turn model that reads meaning and not only silence, and wait longer after digits or "um". Then I'd track interruptions per call along with response time, because fixing one usually hurts the other.
