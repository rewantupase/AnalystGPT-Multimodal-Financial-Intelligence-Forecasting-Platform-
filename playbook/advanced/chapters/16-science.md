# AI for science
part: Beyond text
blurb: Build the laws of physics into training, and avoid the traps of impressive results.

Science has little data, exact laws and a high price for being wrong. So methods differ.

## Teach it the law, not the answer

Heat spreads along a rod, and physics gives the equation. A **physics-informed network** is trained to *obey the equation* at random points. It never sees a solution.

{{code:science.py#pinn}}

{{fig:heat|Lines: the network. Dots: the exact answer, which it was never shown.}}

The largest error is 0.003, on a temperature scale of 0 to 1, with no example solution shown.

**But be honest.** For this simple problem, an ordinary numerical solver is faster *and* more accurate. Physics-informed networks earn their place when data is patchy and the law partly unknown, for example finding a hidden property from a few sensors. They can also fail badly on sharp changes and turbulence.

## Four ways AI helps

| Way | Example |
|---|---|
| **Predict a structure** | AlphaFold: a protein's shape from its sequence |
| **Replace a slow simulation** | Weather models that forecast in minutes |
| **Suggest candidates** | New materials, drug molecules |
| **Search for proofs or programs** | A model proposes, a checker verifies |

The last pattern matters most, and you have seen it before: **generate freely, verify strictly**. It works where checking is cheap and exact.

## Build in what you know

Turn a molecule around and its energy is the same. You could show every rotation, or build a network for which it is *impossible* to answer differently. That is an **equivariant** network, and it needs far less data. CNNs do this for shifts, and graph networks for order.

On the other hand, several recent systems dropped the strict version for plain transformers with augmented data. With enough data, flexibility can win.

## Traps

- **Leakage through likeness.** Two nearly identical proteins in train and test. Split by *family*, not at random.
- **Weak baselines.** One review of papers on machine learning for fluid equations found most compared with a poor solver. Compare at *equal accuracy*.
- **Predicted is not made.** "A million new materials" means a million *predictions*.
- **Averages hide extremes.** A weather model may score well and smooth away the storm.

> [!say] "How would you work with domain scientists?"
> I'd begin by asking what decision they'd change with a better prediction, and how they check results today. Then I'd build the simplest baseline they already trust and compare fairly with it. Splits must match how it'll be used, such as new molecules and not new measurements of old ones. I'd report doubt with each prediction, as they'll spend real lab money on it.
