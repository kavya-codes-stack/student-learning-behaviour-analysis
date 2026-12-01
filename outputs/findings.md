# Findings

Based on **320 sessions** from **40 students**.

## H1: Breaking a concept into smaller explanations improves comprehension  ✅ Supported
Sessions explained in smaller steps gained 19.5 points on average vs 14.0 for all-at-once explanations (a +5.4 point difference, p < 0.001, large effect).

*Teaching tip:* Where a topic is hard, split it into 2-4 short steps and check understanding after each one.

![H1](figures/h1_chunking.png)

## H2: More confident students ask more questions  ✅ Supported
Confidence and number of questions asked show a strong positive link (rho = 0.73, p < 0.001). Low-confidence students tend to stay quiet, so they may need questions invited gently.

*Teaching tip:* Invite questions in low-pressure ways (written, 'what would you ask a friend?') for quieter students.

![H2](figures/h2_confidence_questions.png)

## H3: More practice is associated with higher performance  ✅ Supported
More practice time goes with bigger score gains (r = 0.35, p < 0.001, moderate). Each extra 10 minutes is linked to about +2.0 points of improvement. Association is not proof of cause: the students who practise more may also be more motivated.

*Teaching tip:* Short, regular practice beats one long block; aim for steady practice rather than cramming.

![H3](figures/h3_practice.png)

## H4: Immediate feedback helps students identify their mistakes  ✅ Supported
With immediate feedback students spotted 76% of their own mistakes vs 50% with delayed feedback (p < 0.001, large effect).

*Teaching tip:* Correct work while the student is still thinking about the problem, then ask them to find the error first.

![H4](figures/h4_feedback.png)

## Which factors matter most overall?
A combined model explains about 62% of the variation in improvement.

                      factor  effect_on_improvement  std_error  p_value
         Chunked explanation                  5.383      0.451    0.000
          Immediate feedback                  0.825      0.455    0.071
   Practice minutes (per 10)                  1.891      0.199    0.000
      Confidence (per point)                 -0.293      0.262    0.265
Topic difficulty (per level)                 -2.594      0.164    0.000

![drivers](figures/regression_drivers.png)

> **Caution:** these are associations, not proof of cause. See the README for limits.