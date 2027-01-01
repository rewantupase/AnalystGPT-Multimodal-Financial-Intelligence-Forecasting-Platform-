# Graph networks
part: Beyond images
blurb: When the connections carry the information. And why adding layers makes it worse.

Friends, roads, molecules, payments between accounts. Sometimes *who is connected to whom* matters more than any single row.

**The idea: gossip.** Every node collects its neighbours' vectors, mixes them with its own, and repeats. After two rounds, you know about friends of friends.

{{code:graph.py#gcn}}

**Why balance by degree?** Without it, a node with 1,000 friends has huge values and drowns everyone else.

## An experiment

I made 1,200 nodes in four groups. Each node's own features are noisy. Links are seven times likelier inside a group. Only 80 nodes have labels.

{{fig:gnn|Up to four layers, the graph adds a lot. By eight, every node has mixed with everybody, and they all look the same.}}

| | Accuracy |
|---|---|
| Features only, no graph | 35% |
| 1 graph layer | 47% |
| 2 layers | 66% |
| 4 layers | **76%** |
| 8 layers | 23%, guessing |

That collapse is **over-smoothing**. Each round averages, and averaging enough times erases all difference. With eight plain layers, ordinary training trouble adds to it. Fixes: stay at 2 to 4 layers, add skip connections, or combine the outputs of all layers.

## The family

| Model | How neighbours are mixed |
|---|---|
| GCN | Average, balanced by degree |
| GraphSAGE | Sample a few neighbours; works for *new* nodes |
| GAT | Attention decides which neighbours matter |
| GIN | Sum, then a small network; best at telling structures apart |
| Graph transformer | Everyone sees everyone, with structure added as a hint |

A transformer *is* a graph network where every word is linked to every other.

## Three kinds of task

- **Node**: is this account fraudulent?
- **Edge**: will these two connect? Is this drug linked to that protein?
- **Whole graph**: is this molecule toxic? Pool all the nodes, then classify.

> [!trap] Leaking through the links
> For link prediction, remove the test links from the graph the model *reads*. Otherwise the answer is sitting in the input. For fraud, split by time and build the graph only from links that existed then.

## Should you?

Often a few hand-made graph features (number of links, share of fraudulent neighbours, shared device count) fed to LightGBM get most of the gain with far less trouble. Try that first, and say so in the interview.

> [!say] "A huge graph does not fit in memory."
> Train on samples. Pick a batch of nodes and a fixed number of neighbours per hop, say 15 then 10, so cost per node is bounded. Popular nodes need a cap. At serving time I'd precompute vectors every night and refresh active nodes, because walking the graph live is slow.
