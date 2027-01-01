# Neighbours, margins and Bayes
part: Supervised models
blurb: kNN, SVM and naive Bayes. Less used now, still asked about.

{{fig:boundaries|The same 260 points, six models. Percentages are accuracy on 5,000 fresh points. The shape of each boundary tells you how the model thinks.}}

Learn to read these. Straight edge: linear. Boxes: tree. Smooth curves: distance-based. Interviewers sometimes draw one and ask which model made it.

## k nearest neighbours

Find the k most similar examples and let them vote. There is no training, and all the cost comes at prediction time. Small k follows noise, large k blurs everything.

It lives on today: **vector search is nearest neighbours**, with a neural network making the vectors.

### The curse of dimensionality

{{fig:curse|1,000 random points. With 500 random features, the nearest neighbour is 93% as far away as the average point. "Nearest" has stopped meaning anything.}}

Real data is not random and usually has far fewer true dimensions than columns, which is why distance still works on embeddings. But adding junk columns truly hurts.

## Support vector machines

Many lines may separate two groups. SVM picks the one with the **widest empty street** between them. Only the points at the edge of the street, the **support vectors**, matter. Delete the others and nothing changes.

Real data overlaps, so a setting **C** sets the price of points on the wrong side. High C: narrow street, few errors, risk of overfitting. Low C: wide and relaxed.

**The kernel trick.** Groups that cannot be split by a line in 2D may be split by a plane in a higher dimension. A kernel computes the dot product *as if* you had gone there, without going. The RBF kernel is a similarity that fades with distance; γ sets how quickly.

Training a kernel SVM grows roughly with the square of the rows or worse, so it suits thousands of rows, not millions.

## Naive Bayes

Use Bayes' rule, and pretend that features are independent given the class:

$$P(spam | words) ∝ P(spam) × P(word<sub>1</sub>|spam) × P(word<sub>2</sub>|spam) × …$$

The independence is plainly false ("New" and "York"), yet the *ranking* is often good, because it only needs the right class to score highest. The probabilities, though, are badly overconfident, as the Metrics chapter shows.

**Laplace smoothing**: add 1 to each count, or a single unseen word makes the entire product zero.

It trains in one pass, which makes it a good first text classifier.

| | Trains | Predicts | Best at |
|---|---|---|---|
| kNN | Instantly | Slow | Small data, similarity search |
| SVM | Slow on big data | Fast if few support vectors | Mid-sized, many features |
| Naive Bayes | One pass | Very fast | Text, tiny datasets |

**Generative or discriminative?** Naive Bayes models how each class *produces* data, then flips it with Bayes' rule. Logistic regression models the boundary directly. The first often does better with very little data, the second with plenty.
