# Clusters and maps
part: Beyond labels
blurb: k-means, DBSCAN, PCA and t-SNE. Finding structure when nobody gave you answers.

## k-means

Pick k centres. Every point joins its nearest centre. Each centre moves to the middle of its points. Repeat until nothing moves.

{{code:cluster.py#kmeans}}

It always stops, but maybe at a poor answer, so run it several times from different starts. **k-means++** spreads the starting centres out, which helps a lot.

**It assumes round groups of similar size.** When that is false, it fails with confidence:

{{fig:dbscan|k-means has no idea that the crescents exist. DBSCAN groups points that are densely connected.}}

| Method | Idea | Strength | Weakness |
|---|---|---|---|
| k-means | Nearest centre | Fast, simple | Must choose k; round groups only |
| DBSCAN | Dense regions | Any shape, marks outliers | Struggles if density varies |
| Hierarchical | Merge the closest pair, repeat | A tree at all levels | Slow on large data |
| Gaussian mixture | Soft k-means with ovals | Gives probabilities | Can settle on a poor answer |

**Choosing k.** The silhouette score compares distance to your own group against the next nearest. On data I made with four groups:

| k | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| Silhouette | 0.64 | 0.61 | **0.73** | 0.62 | 0.52 |

It found four. Real data is rarely so clear. The better question is whether someone would *do something different* for each group. If not, you have too many.

> [!trap] Clustering always returns clusters
> Feed k-means pure noise and it will cheerfully return five "customer segments". Check that groups survive when you resample the data, and that they differ on something you did not cluster on.

## PCA: keep the directions that vary most

Rotate the data so the first axis captures the most spread, the second the most of what remains, and so on. Keep the first few.

{{img:pcadigits.jpg|Handwritten digits. Top row: original, 784 numbers each. Then rebuilt from 100, 30 and 5 numbers. 100 keep 92% of the variation, 30 keep 73%, 5 keep 33%.}}

Uses: compress, speed up, remove noise, fix correlated features. Centre the data first, and scale it if units differ.

Variance is not importance. The direction that separates your classes may be one with little variation, and PCA never looks at labels.

## Maps: t-SNE and UMAP

{{fig:digits2d|1,797 digit images of 64 pixels each, squeezed to two dimensions. Four digits are coloured. Neither method saw the labels.}}

t-SNE keeps close neighbours close and lets everything else go. It is beautiful and easy to misread:

- **Distances between clusters mean little.**
- **Cluster sizes mean little.**
- Changing the perplexity setting changes the picture.

Use these for looking and for finding mislabelled points, not as input features. UMAP is similar and usually quicker on large data.

## Anomaly detection

**Isolation forest**: cut the data at random. Odd points are separated after few cuts.

I tried it on real card fraud with no labels. ROC AUC was 0.94, which sounds wonderful. But PR AUC was only **0.03**, against 0.80 for a model with labels. *Unusual* is not the same as *fraudulent*. Use anomaly scores when you have no labels, to choose what people should check. Those checks become labels, and then you train a supervised model.

> [!say] "How would you segment our customers?"
> First, what will you do differently for each segment? That decides the features. I'd build behaviour features such as recency, frequency and spend, log and scale them, try k-means for a few values of k, and check that groups are stable under resampling. Then I'd describe each in plain words and see whether your team recognises them. If a simple rule gives nearly the same groups, I'd ship the rule.
