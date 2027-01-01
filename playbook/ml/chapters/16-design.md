# Design cases
part: Production
blurb: A seven-step method for ML system design, with four worked answers.

## The method

1. **Goal.** What decision, for whom? What is the business metric?
2. **Frame it.** Input, output, label. Is it classification, ranking or regression?
3. **Data.** Where do labels come from? How late, how biased?
4. **Features.** With the time each becomes available.
5. **Model.** Baseline, then the next step, and why.
6. **Evaluate.** Offline split and metric, then the online test.
7. **Serve and watch.** Speed, drift, fallback, retraining.

Spend a third of your time on 1 to 3. Weak candidates start at 5.

## Case 1: card fraud, decided in 100 ms

- **Label**: confirmed disputes, arriving up to 60 or more days late. Recent "fine" payments are not confirmed yet.
- **Features**: amount against this card's normal, payments in the last minute, hour and day, distance from the previous payment, merchant's recent fraud rate. The short windows need a **streaming** counter store.
- **Model**: LightGBM. Rules beside it, so analysts can react to a new attack within the hour.
- **Decision**: three outcomes, not two: allow, ask for a code, block. Set cut-offs by cost.
- **Evaluate**: split by time. Dollars caught at a fixed false-alarm rate.
- **Watch**: attackers adapt, so retrain often and keep a small allowed sample to learn from.
- **Fallback**: if the model is slow, use the rules.

## Case 2: delivery time

- **Frame**: regression, but late hurts more than early. Predict a quantile, or two numbers and show a range.
- **Break it up**: preparation + wait for courier + travel. Each part has its own data and can be fixed separately.
- **Features**: restaurant's recent speed, open orders, free couriers nearby, hour, rain, map distance.
- **Trap**: using the actual route or courier, which is unknown when you show the estimate.
- **Evaluate**: share of orders within the promise, by city and hour. Then test: does a longer honest estimate lose orders?

## Case 3: ad click prediction

- **Frame**: probability of a click. It is multiplied by the bid, so **calibration matters as much as ranking**.
- **Features**: user, ad, context and their combinations; millions of categories, so hash or embed them.
- **Model**: logistic regression with hashed features is the classic baseline. Then boosted trees, then wide-and-deep networks.
- **Data**: clicks are rare. Drop negatives, then correct probabilities. Clicks arrive late, so wait for a short window.
- **Evaluate**: log loss and calibration offline, revenue *and* hidden ads online.
- **Freshness**: updated many times a day, as new ads have no history.

## Case 4: churn for a subscription app

- **Define it first.** "Cancelled" is easy. "Stopped using" needs a rule, such as 30 days of silence.
- **Timeline**: features up to day 0, a **gap** of a week to act, then the label window.
- **Model**: boosted trees. Explain the top reasons to the support team.
- **Evaluate**: precision among as many people as you can contact.
- **Better question**: who stays *because* we act? Some would stay anyway and a few leave when reminded. Run a randomised offer and model the difference (uplift).

> [!trap] Saying "I'd use a deep neural network" in minute two
> The interviewer hears that you skipped the problem. Name a baseline, say what it will get wrong, and let that failure justify the next model.

## Small questions with good answers

| They ask | Say |
|---|---|
| No labels? | Rules to make weak labels, have people label the uncertain ones, or use a proxy |
| Too slow? | Cache, fewer features, smaller model, two stages |
| New city? | Global model plus city features, fall back to averages |
| How often to retrain? | Plot how accuracy decays with model age, then choose |
