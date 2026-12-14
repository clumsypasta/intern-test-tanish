# Should we put this in front of learners?

Numbers marked *(assumption)* are estimates I made, not measurements.

## 1. Who is it for?

Learners in company programmes who keep asking the same admin questions: when access ends, how the certificate arrives, what happens after a failed quiz. They get an answer at 11 pm instead of waiting up to 2 working days for the forum. Our customers, the L&D and HR managers who buy the programmes, get fewer support tickets and fewer learners who miss a deadline because nobody answered in time.

## 2. Is it good enough?

Not yet. Before real learners use it, I'd want two results:

- at least 95% correct on 100 or more real, anonymised past learner questions *(assumption: that set exists in the support inbox)*, and
- zero wrong answers on deadlines, certificates and pass marks.

The mistake that matters most is a confident wrong answer. A learner told "you still have access" when they don't loses the course. An unnecessary decline costs them a forum post. So I would track the wrong-answer rate and the decline rate as separate numbers, and only accept a higher decline rate when it buys a lower wrong-answer rate.

## 3. What does it cost?

- One answer is about 700 tokens *(assumption)* at about $0.50 per million tokens *(assumption)*, so roughly $0.00035, or Rs 0.03 at Rs 90 per dollar *(assumption)*.
- A person answering takes about 3 minutes *(assumption)* at a loaded cost of Rs 300 an hour *(assumption)*, so roughly Rs 15.

That makes the assistant several hundred times cheaper per answer. It still needs people: someone has to keep the guide current and spot-check answers every week.

## 4. What happens when it is wrong?

We find out from four places: the gap log of declined questions, a weekly spot-check of about 5% of answers *(assumption)*, learner complaints, and (next step) a "was this right?" button under each answer.

When an answer is wrong, the question goes into `tests.json`, we fix the prompt or the guide, and the full evaluation runs again before release. Every answer already cites its section and every decline points to the forum or the Help button, so a learner can check us. We keep a kill switch that turns the assistant off and leaves the forum.

## 5. What next?

First, run it on real anonymised support questions, because the biggest unknown is how learners actually phrase things; our 19 tests are written by us. Then add the feedback button and a weekly gap report, so the course team knows which questions to add to the guide.
