---
title: "Experimentation and A/B Testing"
chapter: "Test many metrics and variants at once"
chapter_id: test-many-metrics-and-variants
book: experimentation-and-ab-testing
edition: 2027.01.3
verified: 2027-01-01
edition_code: V4T2-Q9YD
canonical: https://rollingedition.com/experimentation-and-ab-testing/test-many-metrics-and-variants
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Test many metrics and variants at once,” chapter 8 of Experimentation and A/B Testing, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/experimentation-and-ab-testing/test-many-metrics-and-variants. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Test many metrics and variants at once

The analyst's readout for one test now lists twenty metrics, and the design team wants two home-screen banners tried against the current screen in the same weeks. [Chapter 1](#what-is-still-rough) read one metric. This chapter keeps false wins down across metrics, variants and segments, reads the guardrails that [chapter 1's readout](#what-the-first-readout-shows) left unread and records its decision, and says when a bandit is the right design.

That readout will also cover the sessions and baskets the button moves and the cancellations it might raise. Each extra comparison is another chance for a result to pass by luck, so the team has to decide how it will count wins before it reads any of them.

## Twenty metrics give false wins {#twenty-metrics-give-false-wins}

Guess before you run the example. Suppose a test reads twenty metrics and only two of them have a real effect. How often, among tests drawn from one run, would at least one of the other eighteen come out significant at 5%? A reader who answers "about one in twenty" is thinking of one metric.

The test here is `twenty-metric-readout`, a planned test of 40,000 users over 14 days. Two of its metrics have planted effects: notifications opened per user, and favourites added per user. The other eighteen are null, which means the simulator gives them no effect. The family, the set of comparisons that one decision reports, is all twenty. The family-wise error rate is the chance of at least one false positive among a group of significance tests that are read together. Unless each test is made stricter, it usually grows as more tests are read. For eighteen independent null tests at 5% each it is one minus 0.95 to the power eighteen, 60.3%, which is far above 5%. The metrics in this test are not independent, since they share users and activity, so the example measures what happens to this run's metrics rather than applying that formula.

Example `twenty-metrics` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Twenty metrics read on one simulated test, uncorrected and corrected, over 500 resampled tests of that one run.

Two metrics have planted effects (+6% and +5%) and eighteen are null. The 500 tests resample each arm's users with
replacement from the one run (chapter 4's simulated-tests method at the full arm size); nothing is simulated again.
The point rests on the uncorrected share of resampled tests with a false win among the null metrics, and on the
corrected shares beside it.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import corrections as c, plans, world

RUNS = 500
METHODS = (("uncorrected", "none"), ("Bonferroni", "bonferroni"), ("Holm", "holm"), ("Benjamini-Hochberg", "bh"))

readout = c.twenty_metric_readout(world.stream("example/twenty-metrics"))
c.split_check(readout.labels, c.ARMS, c.SHARES)  # the split gate comes before any estimate
print(f"metrics read: {len(c.NAMES)}, planted: {len(c.PLANTED_NAMES)}")
null_count = len(c.NAMES) - len(c.PLANTED_NAMES)
print(f"false-win chance for {null_count} independent null tests at 5% (formula): {1 - 0.95 ** null_count:.1%}")

# The planted effects in the one run: relative to control's mean, with the interval and n, beside the truth.
estimates = dict(zip(c.NAMES, c.readout_estimates(readout)))
truths = plans.load_truth(c.EXPERIMENT)["truth"]
for name in c.PLANTED_NAMES:
    est = estimates[name]
    control_mean = readout.num[c.ARMS[0]][:, c.NAMES.index(name)].mean()  # every planted metric is a per-user mean
    relative = est.diff / control_mean
    # relative interval: the absolute interval over control's mean, its error ignored
    assert abs(truths[name]["relative"] - c.planted_truths()[name]) < 1e-12  # the plan's truth is the multiplier
    print(f"{name}, relative: {relative:+.1%} [{est.low / control_mean:+.1%}, {est.high / control_mean:+.1%}], "
          f"n {est.n_a:,} and {est.n_b:,}")
    print(f"true effect (simulator), {name}: {truths[name]['relative']:+.1%}")

# The same test read 500 times: which metrics are significant, uncorrected and after each correction.
p = c.resampled_p_values(readout, RUNS, world.stream("example/twenty-metrics/resamples"))
null = np.array([name not in c.PLANTED_NAMES for name in c.NAMES])
for label, method in METHODS:
    rejected = c.reject(p, method)
    print(c.share_line(f"{label}, false wins (any null metric) in {RUNS} tests", rejected[:, null].any(axis=1)))
    for name in c.PLANTED_NAMES:
        j = c.NAMES.index(name)
        print(c.share_line(f"{label}, true wins {name} in {RUNS} tests", rejected[:, j]))
```

Output:

```text
users per arm: control 20,122, treatment 19,878
split check (SRM), p: 0.222
metrics read: 20, planted: 2
false-win chance for 18 independent null tests at 5% (formula): 60.3%
notifications_opened_per_user, relative: +5.5% [+3.8%, +7.1%], n 20,122 and 19,878
true effect (simulator), notifications_opened_per_user: +6.0%
favourites_added_per_user, relative: +4.8% [+2.9%, +6.7%], n 20,122 and 19,878
true effect (simulator), favourites_added_per_user: +5.0%
uncorrected, false wins (any null metric) in 500 tests: 205 of 500 (41.0%, [36.8%, 45.4%])
uncorrected, true wins notifications_opened_per_user in 500 tests: 500 of 500 (100.0%, [99.2%, 100.0%])
uncorrected, true wins favourites_added_per_user in 500 tests: 499 of 500 (99.8%, [98.9%, 100.0%])
Bonferroni, false wins (any null metric) in 500 tests: 22 of 500 (4.4%, [2.9%, 6.6%])
Bonferroni, true wins notifications_opened_per_user in 500 tests: 500 of 500 (100.0%, [99.2%, 100.0%])
Bonferroni, true wins favourites_added_per_user in 500 tests: 482 of 500 (96.4%, [94.4%, 97.7%])
Holm, false wins (any null metric) in 500 tests: 23 of 500 (4.6%, [3.1%, 6.8%])
Holm, true wins notifications_opened_per_user in 500 tests: 500 of 500 (100.0%, [99.2%, 100.0%])
Holm, true wins favourites_added_per_user in 500 tests: 482 of 500 (96.4%, [94.4%, 97.7%])
Benjamini-Hochberg, false wins (any null metric) in 500 tests: 50 of 500 (10.0%, [7.7%, 12.9%])
Benjamini-Hochberg, true wins notifications_opened_per_user in 500 tests: 500 of 500 (100.0%, [99.2%, 100.0%])
Benjamini-Hochberg, true wins favourites_added_per_user in 500 tests: 490 of 500 (98.0%, [96.4%, 98.9%])
```

Rather than simulate a test each time, the code draws each arm's users with replacement from the one run, the way [chapter 4](#power-by-simulating-the-app) draws its simulated tests from a pool, and reads each resample on all twenty metrics. For each null metric, the resampled difference is centred on the run's own difference, so that the metric is null in every resample. Without that centring, each resampled difference would scatter around this run's own chance difference instead of zero, so a null metric that came out near significance here would come out significant in many resamples, and the shares would measure this run's chance differences, not false wins. The planted metrics are not shifted, because their effects are real.

The split check, for a sample-ratio mismatch (SRM), comes first, as in [chapter 3](#check-the-split), and passes at p 0.222.

Both planted estimates land near their truths, and both intervals contain them. Notifications opened reads +5.5% [+3.8%, +7.1%], n 20,122 and 19,878, against a planted +6.0%. Favourites added reads +4.8% [+2.9%, +6.7%], n 20,122 and 19,878, against a planted +5.0%. Both estimates carry their own n.

The resampled shares are the point of the example. Read without any correction, the resampled tests had a false win among the null metrics in 205 of 500 (41.0%, [36.8%, 45.4%]). The planted metrics were significant in nearly every resample: 500 of 500 (100.0%, [99.2%, 100.0%]) for notifications, and 499 of 500 (99.8%, [98.9%, 100.0%]) for favourites. A team that reports every significant metric from the twenty will report a false win in the share of tests shown above, and it will report its real wins too. That share is lower than the formula's, because the metrics share users and activity and so are correlated. The table alone cannot tell the two apart, which is why the next section corrects the comparisons.

These shares describe this run's users and this run's metrics, drawn from one simulated test with one pattern of true effects. They are not a rate for every test that reads twenty metrics.

## Correcting for many tests {#correcting-for-many-tests}

Three corrections are common, and each answers a different question. The Bonferroni correction is an adjustment for running several significance tests at once: divide the significance threshold by the number of tests, or multiply each p-value by it. It keeps the chance of any false positive across all the tests within the chosen level. That chance is the family-wise error rate, which this chapter keeps at 5%, so a metric passes only when its p-value is under 0.05 divided by twenty.

Holm also controls the family-wise error rate, but it steps down. It sorts the p-values, multiplies the p-value at each rank by the number of tests from that rank on (m minus the rank plus one), and keeps each adjusted value no lower than the one before. Its adjusted values are never larger than Bonferroni's, so it finds at least as many wins.

Benjamini–Hochberg targets a different quantity. The false discovery rate is the expected share of false positives among all the results called significant. When many tests are run, holding it at 5% means that at most about one in twenty of the declared findings is expected to be false. The declared findings are this chapter's wins, so Benjamini–Hochberg controls the share of false wins among them. Because it does not aim at the chance of any false win, when some effects are real, as in this test, it does not keep that chance at 5%. In the resampled tests of [the twenty-metric test](#twenty-metrics-give-false-wins), a false win among the null metrics occurs in 22 of 500 (4.4%, [2.9%, 6.6%]) under Bonferroni, 23 of 500 (4.6%, [3.1%, 6.8%]) under Holm and 50 of 500 (10.0%, [7.7%, 12.9%]) under Benjamini–Hochberg. The Bonferroni and Holm intervals contain 5%, and Benjamini–Hochberg's lies above it.

Each correction is written out by hand, on the sorted p-values, and checked against the library versions: scipy's `false_discovery_control` and statsmodels' `multipletests`, along with the lib module's own functions. The code asserts that the by-hand, lib and library numbers agree for each method, so a difference would fail the run.

Example `correction-checks` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""The twenty p-values of one simulated readout, adjusted by hand and checked against scipy and statsmodels.

Bonferroni, Holm and Benjamini-Hochberg are each written out here for the sorted p-values, then unsorted; the lib
versions, scipy's false_discovery_control and statsmodels' multipletests must give the same numbers. The figure
draws the sorted p-values beside each correction's threshold.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np
from scipy import stats as sps
from statsmodels.stats.multitest import multipletests

from lib import corrections as c, world
from lib.figures import ACCENT, INK, MUTED, new_figure, save

ALPHA = 0.05
readout = c.twenty_metric_readout(world.stream("example/correction-checks"))
c.split_check(readout.labels, c.ARMS, c.SHARES)
p = np.array([est.p for est in c.readout_estimates(readout)])
m = len(p)

# By hand, on the sorted p-values: Bonferroni multiplies by m; Holm and BH take running extremes of the scaled values.
order = np.argsort(p)
ps, ranks = p[order], np.arange(1, m + 1)
bonf = np.minimum(1, m * ps)
holm_hand = np.minimum(1, np.maximum.accumulate((m - ranks + 1) * ps))
bh_hand = np.minimum(1, np.minimum.accumulate(((m / ranks) * ps)[::-1])[::-1])
lib_version = {"bonferroni": c.bonferroni, "holm": c.holm, "bh": c.benjamini_hochberg}
by_hand = {}
for name, adjusted in (("bonferroni", bonf), ("holm", holm_hand), ("bh", bh_hand)):
    by_hand[name] = np.empty(m)
    by_hand[name][order] = adjusted
    assert np.allclose(by_hand[name], lib_version[name](p))  # the same numbers from lib
assert np.allclose(by_hand["bh"], sps.false_discovery_control(p, method="bh"))
assert np.allclose(by_hand["bonferroni"], multipletests(p, method="bonferroni")[1])
assert np.allclose(by_hand["holm"], multipletests(p, method="holm")[1])
print(f"metrics: {m}, smallest p-value on: {c.NAMES[int(np.argmin(p))]}")
print("checks: by hand = lib = scipy/statsmodels for Bonferroni, Holm and Benjamini-Hochberg")
for name, label in (("none", "uncorrected"), ("bonferroni", "Bonferroni"), ("holm", "Holm"), ("bh", "BH")):
    print(f"significant at {ALPHA:.0%}, {label}: {int(c.reject(p, name, ALPHA).sum())} of {m}")

# The figure: sorted p-values against each method's threshold for the rank (Bonferroni flat, Holm stepped, BH a line).
fig, ax = new_figure()
ax.plot(ranks, ps, "o", color=INK, label="p-value, sorted")
ax.axhline(ALPHA / m, color=MUTED, linestyle="--", linewidth=1, label="Bonferroni: 0.05 / m")
ax.plot(ranks, ALPHA / (m - ranks + 1), color=ACCENT, linewidth=1.5, label="Holm: 0.05 / (m - rank + 1)")
ax.plot(ranks, ALPHA * ranks / m, color=MUTED, linestyle=":", linewidth=1.5, label="BH: 0.05 × rank / m")
ax.set(xlabel="rank of the p-value", ylabel="p-value", yscale="log", ylim=(1e-11, 1), xticks=ranks[::2])
ax.legend(loc="lower right", fontsize=8)
save(fig, "p-values-against-thresholds")
```

Output:

```text
users per arm: control 20,122, treatment 19,878
split check (SRM), p: 0.222
metrics: 20, smallest p-value on: notifications_opened_per_user
checks: by hand = lib = scipy/statsmodels for Bonferroni, Holm and Benjamini-Hochberg
significant at 5%, uncorrected: 2 of 20
significant at 5%, Bonferroni: 2 of 20
significant at 5%, Holm: 2 of 20
significant at 5%, BH: 2 of 20
figure: figures/p-values-against-thresholds.svg
```

The split check on this run passed at p 0.222. The four methods agree on this run, each finding the same count, so its counts do not show the difference between them. The uncorrected count is 2 of 20, and Holm's is 2 of 20; the output also gives Bonferroni's and Benjamini–Hochberg's counts. The difference between the methods shows in [the resampled shares](#twenty-metrics-give-false-wins).

The figure draws this run's twenty p-values, sorted, against each method's threshold for its rank.

*Figure 8.1. The twenty sorted p-values against the Bonferroni, Holm and Benjamini–Hochberg thresholds for each rank.*

![Twenty sorted p-values as dots, with one flat threshold line and two that rise with rank; the two smallest sit under every line and the third is above all of them](https://rollingedition.ai/books/experimentation-and-ab-testing/2027.01.3/figures/p-values-against-thresholds.svg)

Figure 8.1 has one flat line, for Bonferroni, at 0.05 divided by the number of metrics. Holm's line steps up with rank, and Benjamini–Hochberg's line rises in proportion to rank. Under Bonferroni a dot passes when it is under the line. Holm reads from the smallest p-value up and stops at the first dot above its line; Benjamini–Hochberg finds the largest rank whose dot is under its line and passes every dot up to it. The two smallest p-values lie under every line, and the third lies above all of them, which is why each method's count is two.

The Evaluating LLM Applications book sets the same kind of level for the intervals of one metric: each of m comparisons at 1 minus 0.05 divided by m, as [its section on many comparisons](https://rollingedition.com/evaluating-llm-applications/s/many-comparisons) states. The rest of this chapter uses that count for a family of tests, and it uses Bonferroni intervals beside Holm-adjusted p-values where a test reads a family of intervals.

## Guardrails as non-inferiority {#guardrails-as-non-inferiority}

[Chapter 1's readout](#what-the-first-readout-shows) found the primary's interval above zero and left the decision waiting. The decision rule needs each guardrail too, and chapter 1 read only orders per user. A guardrail metric is one that must not get worse by more than its margin. [Chapter 5](#one-primary-metric-decided-first) fixed each margin in the plan before the data: a margin is how far a guardrail may move the wrong way before the team treats the change as harm, so the guardrail can be read against it without a second decision about where to draw the line.

A guardrail is tested differently from a primary metric. A non-inferiority test checks that a change isn't worse than the current version by more than a small margin agreed beforehand. It passes when the confidence interval rules out any harm larger than that margin. Here the margin is the guardrail's, from the plan. The question is not whether the change moved the guardrail at all, so a pass means the bad end of the interval is inside the margin, not that nothing changed. Delivery minutes per order and cancellation rate are both metrics where higher is worse, so the bad end is the upper end of the interval for treatment minus control. The upper end of each guardrail's two-sided 95% interval is compared with the plan's margin, which makes this a one-sided test at 2.5%, the same interval that the rule reads for the primary.

Example `guardrail-non-inferiority` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Chapter 1's reorder-button test read against its two guardrails, by non-inferiority at the plan's margins.

Each guardrail passes when the upper end of its 95% interval for treatment minus control sits below the margin fixed in
the plan: a one-sided test at 2.5%. The primary's condition is chapter 1's readout (its interval excludes zero). The
decision is the plan's rule as written, applied to this run; the example also asserts that a clear primary with a
failed guardrail gives stop.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

from lib import corrections as c, metrics, plans, stats, world

plan = plans.load_plan("reorder-button")
arms = ("control", "treatment")
run = world.run_experiment("reorder-button")
window = metrics.window(run.observed, run.days >= 0)  # the 14 test days; the history days are dropped
c.split_check(run.observed.arm, arms, plan["shares"])  # the split gate comes before any estimate

# The primary, as chapter 1 read it: the difference in orders per user and whether its interval excludes zero.
orders = metrics.orders_per_user(window, arms)
primary = stats.difference(orders["control"], orders["treatment"])
primary_clear = primary.low > 0
print(f"primary, orders per user: {primary.diff:+.3f} [{primary.low:+.3f}, {primary.high:+.3f}], "
      f"n {primary.n_a:,} and {primary.n_b:,}")
print(f"primary interval above zero: {'yes' if primary_clear else 'no'}")
print(f"true effect (simulator), orders_per_user: {world.expected_difference('reorder-button', 'orders_per_user'):+.3f}"
      " orders per user")

# Each guardrail: its estimate and interval from the delta method, its truth, its margin, and its upper end against it.
guardrails_pass = []
for name in plan["guardrail_metrics"]:
    unit = metrics.METRICS[name].unit
    num, den = metrics.metric_sums(window, metrics.METRICS[name], arms)
    est = metrics.ratio(num, den, arms)
    margin = plan["guardrail_margins"][name]
    passes = est.high < margin
    guardrails_pass.append(passes)
    print(f"{name}: {est.diff:+.4f} [{est.low:+.4f}, {est.high:+.4f}], n {est.n_a:,} and {est.n_b:,}")
    truth = world.expected_difference("reorder-button", name)
    print(f"{name}, true effect (simulator): {truth:+.4f} {unit}")
    print(f"{name}, margin (plan): {margin:.4f} {unit}")
    print(f"{name}, upper end of 95% interval (one-sided 2.5% test): {est.high:+.4f} {unit}")
    print(f"{name}, passes non-inferiority: {'yes' if passes else 'no'}")

# The plan's rule as written, in corrections.decision_rule; a clear primary with a failed guardrail falls to stop.
decision = c.decision_rule(primary.diff, primary_clear, guardrails_pass)
print(f"decision by the plan's rule: {decision}")
failed = c.decision_rule(primary.diff, True, [False])
assert failed == "stop"
print(f"decision if the primary is clear and a guardrail fails: {failed}")
```

Output:

```text
users per arm: control 19,912, treatment 20,088
split check (SRM), p: 0.379
primary, orders per user: +0.033 [+0.010, +0.056], n 19,912 and 20,088
primary interval above zero: yes
true effect (simulator), orders_per_user: +0.030 orders per user
delivery_minutes_per_order: +0.0029 [-0.0755, +0.0813], n 19,912 and 20,088
delivery_minutes_per_order, true effect (simulator): -0.0000 minutes per order
delivery_minutes_per_order, margin (plan): 1.0000 minutes per order
delivery_minutes_per_order, upper end of 95% interval (one-sided 2.5% test): +0.0813 minutes per order
delivery_minutes_per_order, passes non-inferiority: yes
cancellation_rate: -0.0012 [-0.0046, +0.0021], n 19,912 and 20,088
cancellation_rate, true effect (simulator): +0.0000 share of placed orders
cancellation_rate, margin (plan): 0.0050 share of placed orders
cancellation_rate, upper end of 95% interval (one-sided 2.5% test): +0.0021 share of placed orders
cancellation_rate, passes non-inferiority: yes
decision by the plan's rule: ship
decision if the primary is clear and a guardrail fails: stop
```

Here the `reorder-button` test's own users are read again. The code recomputes the primary's interval from chapter 1's users, only to apply the rule's first condition, and it matches [chapter 1's comparison](#compare-the-two-arms). The split gate passes at p 0.379.

Delivery minutes per order has a true effect of -0.0000 minutes per order. Its upper end, +0.0813 minutes per order, is inside the plan's margin of 1.0000 minutes per order.

Cancellation rate has a true effect of +0.0000 share of placed orders. Its upper end, +0.0021 share of placed orders, is inside the plan's margin of 0.0050 share of placed orders. Both upper ends are under their margins, so both guardrails pass, and the rule's middle condition holds.

The rule as written gives ship. That word is the rule's output on this run, and this chapter records it, because chapter 1 said the decision waited for the guardrails. It is not a launch. The test is a simulation, and the simulator builds the button's effect as a change in the order rate alone, so this section says what the rule gives on these users and nothing about the app.

**Working rule:** Write each guardrail and its margin into the plan before the test starts, and read the test once, at its end. A guardrail that fails does not bring a new rule; the rule as written gives the outcome, and [the decision rule](#a-decision-rule-for-many-metrics) shows which line a failure falls to.

## Three variants at once {#three-variants-at-once}

A variant is one of the versions compared in an experiment, such as a page with a new button colour. It usually means a changed version, set against the unchanged one, the control, though some tools count the control as a variant too. In this book it is any changed arm of a test with more than one. A test with a control and two banners has two variants, and each is compared with the same control. Two comparisons from one test form a family, so each needs the correction from [the corrections section](#correcting-for-many-tests). [Chapter 4's formula](#sample-size-by-formula) sizes a test of this kind at half the level for each comparison, so that the two comparisons together stay within the book's 5%. The test had 93,000 users, planned that way. We use Bonferroni here, as for the other families in this chapter, and a reader comparing several variants with one control may also look up Dunnett's procedure, which scipy implements as a test of several means against a control group ([scipy reference for `dunnett`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.dunnett.html)).

The three arms are three bucket ranges on one salt. That is the way [chapter 3's layers](#who-counts-as-in-the-test) keep experiments apart, applied here to the arms of one test.

Holm's rule for two comparisons is short. It sorts the two p-values, multiplies the smaller by two, and keeps the larger no lower than that. Each comparison is decided by its Holm-adjusted p-value. The intervals are Bonferroni intervals at 97.5%. The Bonferroni method sets each of g intervals at 1 minus 0.05 divided by g, and the overall confidence coefficient is then at least 95% ([NIST handbook, Bonferroni's method](https://www.itl.nist.gov/div898/handbook/prc/section4/prc473.htm)). That is the same half level that the test was sized at. Holm can reject a comparison whose Bonferroni interval still includes zero; when that happens, report both.

Example `three-variants` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""A test of three arms: banner_a and banner_b each against control, with Holm-adjusted p-values and Bonferroni intervals.

The three arms are equal shares of the users, the book's assumption for a test of this kind; the plan's shares say
so, and the split check below tests them. Each variant's Holm-adjusted p-value is the decision. Each interval is a
Bonferroni interval at 97.5%, the level of one comparison in a family of two, and it is printed beside the decision.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

from lib import corrections as c, metrics, plans, stats, world

plan = plans.load_plan("three-variants")
arms = tuple(plan["arms"])
run = world.run_experiment("three-variants")
window = metrics.window(run.observed, run.days >= 0)  # the 14 test days
c.split_check(run.observed.arm, arms, plan["shares"])  # the split gate, over three arms

per_user = metrics.orders_per_user(window, arms)
variants = ("banner_a", "banner_b")
estimates = [stats.difference(per_user["control"], per_user[v]) for v in variants]  # variant minus control
adjusted_p = c.holm([e.p for e in estimates])  # Holm's adjusted p-values, one per comparison
low, high = c.bonferroni_interval([e.diff for e in estimates], [e.se for e in estimates], m=len(variants))
for i, (variant, est) in enumerate(zip(variants, estimates)):
    truth = world.expected_difference("three-variants", "orders_per_user", arm=variant)
    print(f"{variant} minus control, orders per user: {est.diff:+.3f} [{low[i]:+.3f}, {high[i]:+.3f}] "
          f"(97.5% Bonferroni interval), n {est.n_a:,} and {est.n_b:,}")
    p = adjusted_p[i]
    print(f"{variant}, Holm-adjusted p: {p:.3f}" if p >= 0.001 else f"{variant}, Holm-adjusted p: < 0.001")
    print(f"true effect (simulator), {variant} minus control: {truth:+.3f} orders per user")
```

Output:

```text
users per arm: control 31,017, banner_a 30,993, banner_b 30,990
split check (SRM), p: 0.993
banner_a minus control, orders per user: +0.027 [+0.006, +0.048] (97.5% Bonferroni interval), n 31,017 and 30,993
banner_a, Holm-adjusted p: 0.007
true effect (simulator), banner_a minus control: +0.036 orders per user
banner_b minus control, orders per user: +0.006 [-0.014, +0.027] (97.5% Bonferroni interval), n 31,017 and 30,990
banner_b, Holm-adjusted p: 0.494
true effect (simulator), banner_b minus control: +0.000 orders per user
```

Three arms are read, their split checked, and each banner printed against control with its 97.5% Bonferroni interval and its Holm-adjusted p-value beside the simulator's true effect. The split check passes at p 0.993, and the users per arm are control 31,017, banner_a 30,993, banner_b 30,990.

Holm separates `banner_a` from control, and it does not separate `banner_b`. `banner_a` against control reads, in orders per user, +0.027 [+0.006, +0.048] (97.5% Bonferroni interval), n 31,017 and 30,993. Its Holm-adjusted p-value is 0.007, under 0.05, and its 97.5% interval excludes zero, so it is the one variant that this test separates from control. The simulator's true effect is +0.036 orders per user.

`banner_b` against control reads, in orders per user, +0.006 [-0.014, +0.027] (97.5% Bonferroni interval), n 31,017 and 30,990, with Holm-adjusted p 0.494. Its interval includes zero, and the simulator's true effect for it is +0.000 orders per user.

For `banner_b`, this test shows no difference that Holm can separate from chance. It does not show that the two banners are the same. Write it that way in the readout, with its interval beside it.

## Bandits against a fixed split {#bandits-against-a-fixed-split}

A multi-armed bandit, in product testing, is a method that shifts users toward whichever version looks best so far, as results arrive. The aim is to lose less during the test than a fixed split would, but the final estimate is harder to trust. Thompson sampling is a bandit that picks each user's arm by drawing from each arm's posterior.

Regret is the total outcome that a test loses by giving some users worse options, compared with giving everyone the best one from the start. Tests that shift users toward the better option as they learn aim to keep it low. This section counts it in orders, for a bandit and for a fixed split.

The code runs batched Thompson sampling, which updates the posteriors once a day. The bandit builds each arm's posterior with the same function as [chapter 7](#reading-the-odds), `beta_posterior`, from a uniform prior, so each arm's posterior is Beta with one plus its completed orders and one plus its users without an order.

The tutorial by Russo and colleagues defines the algorithm for Bernoulli arms ([arXiv 1707.02038](https://arxiv.org/abs/1707.02038)). Each round it draws every arm's success probability from that arm's posterior and plays the arm with the larger draw. The draw is of the success probability, not of the next user's outcome, which is a common misreading. The code updates the posteriors once a day, which is batched Thompson sampling. Each user that day would get one draw from the day's posteriors. The code draws the day's count for treatment at once, as a binomial draw with the day's users and the probability that treatment's rate is the larger, estimated from 1,000 posterior draws. A binomial counts the successes in N trials at one fixed probability ([NIST handbook, binomial distribution](https://www.itl.nist.gov/div898/handbook/eda/section3/eda366i.htm)), so the count is the one that a draw per user at that probability would give.

Example `bandit-vs-fixed` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Batched Thompson sampling against a fixed 50/50 split: 20 daily batches of 2,000 users, 1,000 repetitions of each
schedule, with the true rates and with no effect.

The rates are an ordering rate on each arm, with treatment ten per cent higher; the no-effect scenario gives both arms
the control rate. The schedules are simulated from the binomial counts of each day's batch, not from one user at a time.
The bandit's interval is the naive (Wald) one, read after its adaptive allocation. The Open Bandit Dataset is cited in
the text and is not shipped here.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

from lib import bandits, corrections as c, world

RATES = (0.200, 0.220)  # control, treatment: the true ordering rate on each arm
RATES_NULL = (0.200, 0.200)  # no effect: both arms at the control rate
REPS = 1_000
TRUE_DIFF = RATES[1] - RATES[0]
THOMPSON = "batched Thompson sampling"
print(f"true effect (simulator), treatment minus control, rate: {TRUE_DIFF:+.3f}")
print(f"true rates: control {RATES[0]:.3f}, treatment {RATES[1]:.3f}")

designs = {
    THOMPSON: bandits.thompson_batches(RATES, world.stream("example/bandit-vs-fixed/thompson"), REPS),
    "fixed split": bandits.fixed_split(RATES, world.stream("example/bandit-vs-fixed/fixed"), REPS),
}
null = {  # the same two designs with no effect, on their own streams
    THOMPSON: bandits.thompson_batches(RATES_NULL, world.stream("example/bandit-vs-fixed/thompson-null"), REPS),
    "fixed split": bandits.fixed_split(RATES_NULL, world.stream("example/bandit-vs-fixed/fixed-null"), REPS),
}
assert all(d["users"].min() == d["users"].max() == 40_000 for d in designs.values())  # the same users under each
for design, result in designs.items():
    for key, label, fmt, unit in (("lost", "orders lost against the better arm", "{:.1f}", " orders"),
                                  ("bias", "bias of the final estimate", "{:.4f}", " (rate)"),
                                  ("width", "width of its naive (Wald) 95% interval", "{:.4f}", " (rate)"),
                                  ("share_b", "share of users on treatment", "{:.1%}", "")):
        mean, low, high = c.mean_interval(result[key])
        print(f"{design}, {label}: {fmt.format(mean)}{unit} (95% interval {fmt.format(low)} to {fmt.format(high)}, "
              f"{REPS:,} repetitions)")
bias_share = c.mean_interval(designs[THOMPSON]["bias"] / TRUE_DIFF)  # the bias as a share of the true difference
print(f"{THOMPSON}, bias as share of the true difference: {bias_share[0]:.1%} (95% interval {bias_share[1]:.1%} to "
      f"{bias_share[2]:.1%}, {REPS:,} repetitions)")
print(c.share_line(f"{THOMPSON}, no effect, naive interval excludes zero in {REPS:,} repetitions",
                   null[THOMPSON]["excludes"]))
print(c.share_line(f"fixed split, no effect, interval excludes zero in {REPS:,} repetitions",
                   null["fixed split"]["excludes"]))
```

Output:

```text
true effect (simulator), treatment minus control, rate: +0.020
true rates: control 0.200, treatment 0.220
batched Thompson sampling, orders lost against the better arm: 54.6 orders (95% interval 52.6 to 56.6, 1,000 repetitions)
batched Thompson sampling, bias of the final estimate: 0.0040 (rate) (95% interval 0.0035 to 0.0046, 1,000 repetitions)
batched Thompson sampling, width of its naive (Wald) 95% interval: 0.0342 (rate) (95% interval 0.0337 to 0.0347, 1,000 repetitions)
batched Thompson sampling, share of users on treatment: 93.2% (95% interval 92.9% to 93.4%, 1,000 repetitions)
fixed split, orders lost against the better arm: 400.0 orders (95% interval 400.0 to 400.0, 1,000 repetitions)
fixed split, bias of the final estimate: -0.0000 (rate) (95% interval -0.0003 to 0.0002, 1,000 repetitions)
fixed split, width of its naive (Wald) 95% interval: 0.0160 (rate) (95% interval 0.0160 to 0.0160, 1,000 repetitions)
fixed split, share of users on treatment: 50.0% (95% interval 50.0% to 50.0%, 1,000 repetitions)
batched Thompson sampling, bias as share of the true difference: 20.2% (95% interval 17.3% to 23.1%, 1,000 repetitions)
batched Thompson sampling, no effect, naive interval excludes zero in 1,000 repetitions: 114 of 1000 (11.4%, [9.6%, 13.5%])
fixed split, no effect, interval excludes zero in 1,000 repetitions: 42 of 1000 (4.2%, [3.1%, 5.6%])
```

One thousand repetitions of a test with 20 daily batches of 2,000 users are run, and the same schedule is run again with a fixed 50/50 split. The true ordering rates are control 0.200, treatment 0.220, so treatment's rate is 10% above control's. The designs are compared on regret, here the orders lost: the expected orders lost against always showing the better arm, computed from the true rates. Bias, width and the no-effect rate describe the estimate each design leaves. The bias is the final estimate minus the true difference. The width is the width of the final estimate's 95% interval. The no-effect rate is how often that interval excludes zero when the two arms are the same.

Batched Thompson sampling loses 54.6 orders (95% interval 52.6 to 56.6, 1,000 repetitions) over the test, and the fixed split loses 400.0 orders (95% interval 400.0 to 400.0, 1,000 repetitions). The fixed split's loss does not vary from repetition to repetition, because half of every batch sees the worse arm however the test goes.

The bandit's final estimate has a bias of 0.0040 (rate) (95% interval 0.0035 to 0.0046, 1,000 repetitions), and the fixed split's is -0.0000 (rate) (95% interval -0.0003 to 0.0002, 1,000 repetitions).

The bandit's interval is wider, at 0.0342 (rate) (95% interval 0.0337 to 0.0347, 1,000 repetitions) against 0.0160 (rate) (95% interval 0.0160 to 0.0160, 1,000 repetitions) for the fixed split, because the bandit sent 93.2% (95% interval 92.9% to 93.4%, 1,000 repetitions) of users to treatment and left control with far fewer.

The interval printed for the bandit is the usual one, and after adaptive allocation it is naive. With no effect at all, it excludes zero in 114 of 1000 (11.4%, [9.6%, 13.5%]), against 42 of 1000 (4.2%, [3.1%, 5.6%]) for the fixed split.

The bias is the figure to read carefully. Shin and colleagues show that a sample mean taken after adaptive allocation is biased, and that the bias can be positive or negative ([arXiv 1902.00746](https://arxiv.org/abs/1902.00746)). In this setup the bias is positive, 20.2% (95% interval 17.3% to 23.1%, 1,000 repetitions) of the true difference. It does not show which sign another setup would give, so the run supports no general claim about the sign or the size.

The Open Bandit Dataset is a public log from a fashion platform. Its paper says that its logs came from Bernoulli Thompson sampling and from a uniform random policy, and that the dataset is licensed under CC BY 4.0 ([arXiv 2008.07146](https://arxiv.org/abs/2008.07146)). This chapter cites it and does not ship it.

Use a fixed split when the team must defend the estimate with its bias and its interval, as [the decision rule](#a-decision-rule-for-many-metrics) requires. Use a bandit when the orders lost during the test are the cost that matters and the decision can be revisited with a later test. A bandit's final estimate is not the estimate a fixed split gives, and a readout that reports one as the other misstates it. A bandit's own estimate needs care before its interval is read. Adaptive experiment designs complicate statistical inference, and Hadad and colleagues present estimators for adaptive trials that ensure asymptotically correct coverage ([arXiv 1911.02768](https://arxiv.org/abs/1911.02768)). This book does not cover those methods.

## Effects in segments {#effects-in-segments}

A heterogeneous treatment effect is an effect that isn't the same for everyone, such as a change that helps new users and does nothing for returning ones. A single average over all users hides it. A team that looks for such groups after the test has run is searching, and a search across many groups finds some by chance, the way a search across many metrics does.

The code takes the one A/A run of `aa-split`, where both arms run the same app, so no segment has a real effect. It takes random splits of that run's users, each user placed by a fair coin, and reads fifteen user segments on each split. The segments are groups such as the cities, the platforms, new or returning users, office or other users, and activity levels. One segment, new users, is named before the data, so it is tested once at 5%. The search covers all fifteen, uncorrected and with Holm.

Example `segment-search` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Effects in segments of one A/A run, over 500 random splits of its users: one segment named before the data
against a search through fifteen segments, uncorrected and with Holm.

The run's two arms are the same in distribution, so every segment is null. Each split is a fair coin per user
(metrics.random_user_splits); the outcome of every user is the run's own, so no outcome is simulated again.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import corrections as c, metrics, segments, world

SPLITS = 500
run = world.run_experiment("aa-split")
c.split_check(run.observed.arm, ("control", "treatment"), (0.5, 0.5))  # the split gate on the run's own arms
orders = metrics.window(run.observed, run.days >= 0).orders.sum(axis=1)  # per-user orders over the 14 test days

names, membership = segments.standard_segments(run.population.users)
pre = names.index("new users")  # named before the data, so tested once at 5%
splits = np.array(list(metrics.random_user_splits(len(orders), SPLITS, world.stream("example/segment-search"))))
found = segments.search_findings(orders, splits, membership, pre)
print(f"segments searched: {len(names)}; named before the data: {names[pre]}")
print("true effect (simulator): none in any segment (A/A run)")
print(c.share_line(f"named segment significant at 5%, {SPLITS} splits", found["pre"]))
print(c.share_line(f"any of {len(names)} segments significant, uncorrected, {SPLITS} splits", found["raw"]))
print(c.share_line(f"any of {len(names)} segments significant, Holm, {SPLITS} splits", found["holm"]))
```

Output:

```text
users per arm: control 19,962, treatment 20,038
split check (SRM), p: 0.704
segments searched: 15; named before the data: new users
true effect (simulator): none in any segment (A/A run)
named segment significant at 5%, 500 splits: 27 of 500 (5.4%, [3.7%, 7.7%])
any of 15 segments significant, uncorrected, 500 splits: 221 of 500 (44.2%, [39.9%, 48.6%])
any of 15 segments significant, Holm, 500 splits: 15 of 500 (3.0%, [1.8%, 4.9%])
```

The split check on the A/A run passes at p 0.704. The named segment is significant at 5% in 27 of 500 (5.4%, [3.7%, 7.7%]), and its interval contains 5%. Search across all fifteen without a correction finds at least one significant segment in 221 of 500 (44.2%, [39.9%, 48.6%]). With Holm across the fifteen, the share is 15 of 500 (3.0%, [1.8%, 4.9%]).

The three shares say what a segment search does. Naming a segment before the data keeps its false finding near the level, and searching across segments without a correction makes a false finding in nearly half of the splits. The splits reuse one run's outcomes, so these shares describe that run's users and not every A/A test. For a wider treatment of subgroup effects, see [Causal Inference for Data Scientists](https://rollingedition.com/causal-inference-for-data-scientists/s/why-one-average-hides-who-gains), which this chapter names and does not cite for any result.

Name the segments in the plan before the data arrive, and test each one at the level the plan sets. A segment found by a search is a hypothesis, and the next test, with the segment written into its plan, shows whether it holds.

## A decision rule for many metrics {#a-decision-rule-for-many-metrics}

The plan's decision rule for `reorder-button`, which [chapter 1](#what-the-first-readout-shows) quoted, reads: ship if the primary's interval is above zero and each guardrail is within its margin; iterate if the primary is positive but the interval includes zero; stop otherwise. It was written for one primary metric and its guardrails.

Extended to many metrics, the rule keeps one primary metric, on which the decision rests, and each guardrail, which passes by non-inferiority at a margin fixed before the data. The other metrics inform the team. They can suggest the next test, but they are not a second decision, so reading them does not change the rule's lines. The rule ships only when the primary and every guardrail pass, so they are read together as one decision. If a team later uses one of them to decide, it joins the family and needs a correction from [the corrections section](#correcting-for-many-tests).

The rule as written has a case a team should settle before the test. A primary whose interval is above zero, with a guardrail that fails its margin, fits neither "ship", which needs every guardrail inside its margin, nor "iterate", which needs an interval that includes zero. The rule therefore gives stop, and the guardrail example asserts that case. Chapter 1 made the same point for a readout with its guardrails unread. A team that wants a different line for that case must write it into the plan before the data arrive, and not choose it after seeing the result. [Chapter 10](#ship-iterate-or-stop) applies the rule to a full readout.

**Working rule:** Name one primary metric, its guardrails and their margins in the plan before the test starts. Read the test once, and apply the rule's lines in order. Read the other metrics as the reason for the next test, and correct for them if any of them is later used to decide.

## When many readings mislead {#when-many-readings-mislead}

The usual failure in production is not one bad test. A team reads a dashboard with dozens of metrics, sees that a few moved, and reports those. The metrics that moved include any that moved for a real reason and any that passed by luck, and a report that lists only the movers cannot separate them. The twenty-metric run in this chapter shows the size of the problem: uncorrected, 205 of 500 (41.0%, [36.8%, 45.4%]) of its resampled tests reported a false win among the null metrics.

The fix is to report the family. The readout lists every metric read, each estimate with its interval, and the correction used, and it treats a metric added after the readout as a new comparison in the family. A team that reports only the metrics that moved has run a search, and the search needs a correction too.

The bandit is the other common failure. A team uses an adaptive design because it sends fewer users to a worse arm, and then defends the estimate as if the design were a fixed split. The bandit's final estimate has its own bias and its own interval, as [the bandit comparison](#bandits-against-a-fixed-split) showed. As [the bandit comparison](#bandits-against-a-fixed-split) says, its interval needs methods built for adaptive designs, which this book does not cover. A decision that has to be defended in review needs the fixed split's estimate and its interval, or a stated reason why the bandit's estimate is the one to use.

## Decisions on many comparisons {#decisions-on-many-comparisons}

This chapter made five decisions, and the rest of the book uses them.

- Every family in which any one win would change the decision is corrected over the whole family, with Bonferroni, Holm or Benjamini–Hochberg named in the plan. Bonferroni and Holm control the chance of any false win; Benjamini–Hochberg controls the share of false wins among the wins.
- Each guardrail passes by non-inferiority at a margin fixed before the data. The decision rule is applied as written, and a failed guardrail falls to the line the rule gives it.
- A test of several variants compares each with control with Bonferroni intervals beside Holm-adjusted p-values, and its sample size uses the level divided by the number of comparisons.
- A bandit is used only where the orders lost during a test are the cost that matters. A decision that must be defended uses a fixed split and its interval.
- Segments are named before the data and tested at the plan's level. A search across segments is corrected for the search, and any finding it gives is a hypothesis for a new test.
