---
title: "Experimentation and A/B Testing"
chapter: "Assign users and check the split"
chapter_id: assign-users-and-check-the-split
book: experimentation-and-ab-testing
edition: 2027.01.3
verified: 2027-01-01
edition_code: V4T2-Q9YD
canonical: https://rollingedition.com/experimentation-and-ab-testing/assign-users-and-check-the-split
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Assign users and check the split,” chapter 3 of Experimentation and A/B Testing, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/experimentation-and-ab-testing/assign-users-and-check-the-split. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Assign users and check the split

This chapter checks a split for sample-ratio mismatch, traces a broken split to its cause, and sets what each ramp step must catch.

[Chapter 1](#test-one-change-on-the-app) assigned the reorder button's users with a hash and then never asked whether the hash gave the planned split. The arms came out at control 19,912, treatment 20,088, and nobody checked whether a gap that size is chance. This chapter does that check, and then takes it to a harder case. The team's new checkout flow, `new-checkout`, ends with a treatment arm that is short of users, and the sign of its estimated effect depends on which users the analysis counts. Finding out why takes the same check, run on the right counts.

## Pick the unit of randomisation {#pick-the-unit-of-randomisation}

Every check on a split starts from one question: what did the test assign? The unit of randomisation, the unit for short, is the thing that the test assigns: a user, a session or a city.

The unit has to match the decision. The reorder button changes what a user sees on every visit, so the test assigns users: each user's visits must land in the same arm, or the team would be comparing a user who saw the button on Monday with one who saw it on Tuesday and calling the difference the button's effect. A session is the right unit when the change lives inside one visit and no user carries it to the next. A device is the unit when the change lives on one phone, and a person with two phones would then see both arms. A city is the unit when a change reaches a whole market at once, and [chapter 9](#find-what-time-and-users-do-to-a-test) works with cities for that reason, at the price of far fewer units than users.

**Working rule:** Randomise the unit that the decision is about, which is the unit the change reaches on each visit. Write that unit into the plan before the test starts, because the split check in the rest of this chapter counts that unit and nothing else.

## Hash users into arms {#hash-users-into-arms}

Assignment by hash has one property that a coin tossed on each visit lacks: the same user gets the same arm every time. Chapter 1 used that property, and this section explains the rule behind it.

A bucket is one of a fixed number of slots that users are sorted into by hashing their ID. An experiment gives each version a range of buckets, so a user always gets the same version without the assignment being stored. The team can recompute any user's arm from the ID. This book uses 10,000 buckets, and each arm takes a run of them. Control takes the lower half and treatment the upper half, so the arm is the bucket's range, and the bucket is never the arm's name.

If the hash took the ID alone, every experiment would split the users the same way. A salt, in an experiment, is a string added to each user's ID before hashing it to decide which version the user gets. A different salt for each experiment keeps its split of users unrelated to the others'. This book gives each experiment its own salt, except that experiments sharing a layer share the layer's salt ([below](#who-counts-as-in-the-test)). The bucket is the first eight bytes of the SHA-256 of the salt, a colon and the user ID, read as a whole number and taken modulo 10,000.

Example `hash-buckets` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Hash the 40,000 reorder-button users into arms with three salts, then change the salt mid-test: about half the users
move to the other arm. The split is balanced for every salt, and a salt changed while a test runs reassigns users, so
the plan fixes it before the test starts. Then two layers: experiments in one layer take separate bucket ranges of
one salt, so no user is in both; two layers with their own salts split the same users independently."""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import assign, plans, world

plan = plans.load_plan("reorder-button")
users = world.population("reorder-button").users.ids  # the experiment's 40,000 users, sorted by ID
original = plan["hash_salt"]                          # the salt in the plan: "reorder-button"
other_salts = ["reorder-button-2", "reorder-button-3"]  # two more salts, to see the balance hold for any salt

print(f"users: {len(users):,}")
arms_by_salt = {}
for salt in [original] + other_salts:
    arms = assign.assign_arms(users, salt, plan["arms"], plan["shares"])
    arms_by_salt[salt] = arms
    for arm in plan["arms"]:
        count = int((arms == arm).sum())
        print(f"salt {salt}, {arm} users: {count:,} ({count / len(users):.1%})")

# Each arm takes a run of the 10,000 buckets: control takes buckets 0 to 4,999 at a 50/50 split. A change of salt
# moves every user to a new bucket, so about half of them land in the other arm.
moved = (arms_by_salt[original] != arms_by_salt[other_salts[0]])
share_moved = moved.mean()
print(f"users whose arm changes when the salt changes: {share_moved:.1%} ({int(moved.sum()):,} of {len(users):,})")
# Two independent salts put users into the same arm half the time by chance, so the changed share sits near one half.
assert 0.45 < share_moved < 0.55

# One layer, two experiments: each takes its own range of the layer's buckets, so no user is in both.
layer = "checkout"
ranges = assign.layer_ranges([0.25, 0.25])
buckets = np.array([assign.bucket(uid, assign.layer_salt(layer, "payment-form-test")) for uid in users])
in_range = [(buckets >= start) & (buckets < stop) for start, stop in ranges]
for name, inside in zip(["payment-form test", "delivery-slot test"], in_range):
    print(f"checkout layer, {name} users: {int(inside.sum()):,}")
print(f"checkout layer, users in both: {int((in_range[0] & in_range[1]).sum())}")
assert not (in_range[0] & in_range[1]).any()

# Two layers, each split 50/50 on its own salt: a checkout-layer treatment user is in ranking's treatment at chance.
checkout = assign.assign_arms(users, assign.layer_salt("checkout", "payment-form-test"),
                              ["control", "treatment"], [0.5, 0.5])
ranking = assign.assign_arms(users, assign.layer_salt("ranking", "list-order-test"),
                             ["control", "treatment"], [0.5, 0.5])
both = (checkout == "treatment") & (ranking == "treatment")
overlap = both.sum() / (checkout == "treatment").sum()
print(f"checkout treatment users also in ranking treatment: {overlap:.1%} "
      f"({int(both.sum()):,} of {int((checkout == 'treatment').sum()):,})")
assert 0.45 < overlap < 0.55
```

Output:

```text
users: 40,000
salt reorder-button, control users: 19,912 (49.8%)
salt reorder-button, treatment users: 20,088 (50.2%)
salt reorder-button-2, control users: 20,087 (50.2%)
salt reorder-button-2, treatment users: 19,913 (49.8%)
salt reorder-button-3, control users: 19,941 (49.9%)
salt reorder-button-3, treatment users: 20,059 (50.1%)
users whose arm changes when the salt changes: 49.9% (19,963 of 40,000)
checkout layer, payment-form test users: 9,993
checkout layer, delivery-slot test users: 9,927
checkout layer, users in both: 0
checkout treatment users also in ranking treatment: 50.2% (10,087 of 20,080)
```

Hash the reorder button's 40,000 users with the planned salt and with two other salts, then change the salt to see what moves. Each salt splits the users close to evenly. With the planned salt, control gets 19,912 (49.8%) and treatment gets 20,088 (50.2%). The other two salts give shares that are as close to a half.

The part to keep is what happens when the salt changes in the middle of a test. Changing the salt moves 49.9% (19,963 of 40,000) of the users to the other arm. A new salt gives each user a fresh bucket, unrelated to the old one, so a user keeps the same arm only by chance, about half the time. This is the effect that chapter 1 said a change of salt would have. Its arms no longer hold the users they started with, so the comparison at the end is not a comparison of the arms the plan set up.

**Working rule:** Write the salt into the plan and keep it unchanged from the first day of the test to the last; if it must change, start a new test with a new plan.

## Who counts as in the test {#who-counts-as-in-the-test}

Assignment and counting are different things. A user can be assigned to an arm and never see the change, because the app crashes before it logs the change, or because the user only opens the app outside the test. A test therefore needs three more terms, and it has to fix all three before the data arrive.

The first is exposure. Exposed, in an experiment, describes a user who reached the point where the versions differ, rather than one who was only assigned to a version. Counting only exposed users can remove noise from people the change couldn't have affected, but it skews the result if the change itself affects who is counted. In this book, a user is exposed when the app first logs that they saw their arm.

The second is the trigger. A trigger, in an experiment, is a condition that users must meet to be counted in the analysis, such as opening the page that changed. It leaves out those whom the change couldn't have affected, whose results would only dilute the effect and add noise. The change mustn't affect who meets it. The reorder button's test has no trigger: every assigned user counts, whether or not they open the app. A test whose change reaches only some users, such as a substitution that only shows when a product is out of stock, has a trigger, and [chapter 10](#test-model-backed-features-and-make-the-call) analyses one.

The third is the layer. A layer, in online experiments, is a group of tests that share out the users, so that no user is in two of them. Tests in different layers split the same users independently, so many can run at once.

How this book keeps a layer's tests apart is its own rule. Tang and colleagues describe overlapping experiments in layers, where each request is in at most one experiment per layer and each layer changes only its own parameters, and they assign each experiment its own cookie ranges, 'cookie mods', which keep two experiments apart in their system ([Tang and colleagues, 2010](https://doi.org/10.1145/1835804.1835810)). This book's version is simpler. The experiments of one layer share one [salt](#hash-users-into-arms) and take separate ranges of its buckets, which keeps them apart. Experiments in different layers use different salts, which makes their splits independent, so a user can be in one experiment from each layer at once.

[Example: hash-buckets](https://github.com/rollingedition/book-experimentation-and-ab-testing/blob/53cd22ee869c6878738177f648d1fcc4f77d55f1/examples/hash-buckets.py) checks both points. Two experiments in the checkout layer, each given a quarter of the layer's buckets, have 9,993 and 9,927 users, and none is in both (0). Two layers, each split 50/50 on its own salt, overlap at the chance rate: 50.2% (10,087 of 20,080) of the checkout layer's treatment users are in the ranking layer's treatment.

**Working rule:** Give each layer one salt, and give each experiment in the layer its own range of the layer's buckets. Never give two layers the same salt, or their experiments will split users the same way instead of independently.

## Check the split {#check-the-split}

A split that is not exactly even is not a broken split. A fair coin tossed for 40,000 users does not give exactly 20,000 heads, so the question is whether the gap is larger than chance allows. A sample-ratio mismatch (SRM) is when an experiment's group sizes differ from the planned split by more than chance explains, such as 52/48 instead of 50/50 over many users. It signals a fault, so the results shouldn't be trusted until the cause is known.

The check is a chi-square test. Multiply the total count by each arm's planned share to get that arm's expected count. For each arm, subtract the expected count from the observed count, square the difference, and divide by the expected count. The chi-square statistic is the sum over the arms. With two arms the p-value comes from the chi-square distribution with one degree of freedom, which is the number of arms minus one ([NIST's handbook](https://itl.nist.gov/div898/handbook/eda/section3/eda35f.htm) gives the degrees-of-freedom rule). The book's line is p below 0.001: the check runs before every read of every test, so a strict line keeps false alarms on sound splits to about one in a thousand, and the price is that a small loss can pass, as the sizing paragraph and the [ramp](#ramp-up-in-steps)'s small steps show. A p-value under that line is a sign of a broken split, not a finding about the product, and the read waits until the cause is known.

Example `srm-check` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""A chi-square test of each arm's count against the planned split: first by hand on reorder-button's assigned split
(chapter 1's 19,912 against 20,088), then on the exposed users of two experiments. The book's line for a mismatch is
p < 0.001, a sign of a broken split rather than a finding about the product."""
import lib  # first: fixes threads and seeds before any numerical library loads
from scipy import stats as sps

from lib import assign, plans, world

LINE = 0.001  # the book's SRM line


def p_text(p):
    """The p-value as the book prints it: three decimals, or "< 0.001" below that."""
    return f"{p:.3f}" if p >= LINE else "< 0.001"


# reorder-button: the split chapter 1 showed, 19,912 against 20,088. The planned split is 50/50.
plan = plans.load_plan("reorder-button")
users = world.population("reorder-button").users.ids
arms = assign.assign_arms(users, plan["hash_salt"], plan["arms"], plan["shares"])
counts = [int((arms == arm).sum()) for arm in plan["arms"]]
shares = plan["shares"]

# By hand: each arm's expected count is the total times its share, and the statistic adds up the squared gaps.
total = sum(counts)
expected = [total * s for s in shares]
gaps = [(o - e) ** 2 / e for o, e in zip(counts, expected)]
chi2 = sum(gaps)
print(f"reorder-button assigned: control {counts[0]:,}, treatment {counts[1]:,}")
print(f"reorder-button expected per arm: {expected[0]:,.1f}")
print(f"reorder-button chi-square: {chi2:.2f}")
print(f"reorder-button p-value: {p_text(sps.chi2.sf(chi2, len(counts) - 1))}")

# scipy's chisquare gives the same statistic when the expected counts are passed, so the equal split is explicit.
scipy_stat, scipy_p = sps.chisquare(counts, f_exp=expected)
assert abs(scipy_stat - chi2) < 1e-9
lib_chi2, lib_p = assign.srm_chi_square(counts, shares)
assert abs(lib_chi2 - chi2) < 1e-9
assert LINE < lib_p  # not a mismatch: the 19,912 against 20,088 gap is chance at this size

# The exposed split: users with at least one logged session in the test. An A/A test is sound by construction, so
# its exposed split should pass; new-checkout's exposed split is where a crash that removes exposure would show.
for name in ("aa-split", "new-checkout"):
    run = world.run_experiment(name)
    in_test = run.days >= 0                      # the 14 test days, not the 28-day history
    sessions = run.observed.sessions[:, in_test].sum(axis=1)
    exposed = sessions > 0                       # exposure is logged at a user's first session in the test
    labels = run.observed.arm
    control = int(((labels == "control") & exposed).sum())
    treatment = int(((labels == "treatment") & exposed).sum())
    chi2_e, p_e = assign.srm_chi_square([control, treatment], [0.5, 0.5])
    print(f"{name} exposed: control {control:,}, treatment {treatment:,}")
    print(f"{name} exposed chi-square: {chi2_e:.2f}")
    print(f"{name} exposed p-value: {p_text(p_e)}")
    if name == "aa-split":
        assert LINE < p_e
```

Output:

```text
reorder-button assigned: control 19,912, treatment 20,088
reorder-button expected per arm: 20,000.0
reorder-button chi-square: 0.77
reorder-button p-value: 0.379
aa-split exposed: control 19,878, treatment 19,946
aa-split exposed chi-square: 0.12
aa-split exposed p-value: 0.733
new-checkout exposed: control 49,682, treatment 47,916
new-checkout exposed chi-square: 31.96
new-checkout exposed p-value: < 0.001
```

The button's split passes, by hand and in scipy. The check runs on its assigned split first by hand, then with scipy's `chisquare`, which gives the same statistic once the planned counts are passed in. Scipy assumes equal expected counts unless it is told otherwise, so the example passes the planned counts through `f_exp`, and the equal split shows in the code ([scipy's chisquare](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.chisquare.html), at 1.18.1). Its chi-square is 0.77 and its p-value is 0.379. The gap chapter 1 showed is chance at this size.

The A/A split passes on its exposed users, with a chi-square of 0.12 and a p-value of 0.733. Its arms were never meant to differ, so passing is what the check should do.

The `new-checkout` split on its exposed users does not pass. The arms hold control 49,682, treatment 47,916, with a chi-square of 31.96 and a p-value < 0.001. The check shows that the split is not the planned one, and not why. [Fabijan and colleagues (2019)](https://doi.org/10.1145/3292500.3330722) call an SRM a symptom with many possible causes, as a fever is a symptom of several illnesses, and the next section finds this one.

**Working rule:** Run the SRM check on the counts that the analysis uses, before any read of the test. When p is below 0.001, stop the read until the cause is found, and write the cause into the readout.

## The planted crash {#the-planted-crash}

An exposed split that is off means some treatment users have lost their exposure, and the next question is where. The crash here is the one written into the simulator, so its cause is known by construction. A real team would have to find it from the counts, and this section does the same.

Example `find-the-crash` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Count new-checkout's assigned and exposed users by platform, app version and arm, to find where the missing exposures
come from. A crash before exposure is logged leaves no session in the test, so the affected users drop out of the
exposed count with no error; the cell with the deficit is the treatment arm's crashing cell."""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import world

run = world.run_experiment("new-checkout")
users = run.population.users
in_test = run.days >= 0                                  # the 14 test days
exposed = run.observed.sessions[:, in_test].sum(axis=1) > 0  # first session in the test logs the exposure
arms = np.asarray(run.observed.arm)

rows = []
for p, platform in enumerate(world.PLATFORMS):  # platform codes are indexes into PLATFORMS
    for version in sorted(set(users.version[users.platform == p].tolist())):
        for arm in ("control", "treatment"):
            cell = (users.platform == p) & (users.version == version) & (arms == arm)
            rows.append((platform, version, arm, int(cell.sum()), int((cell & exposed).sum())))

for platform, version, arm, assigned, seen in rows:
    # The web platform has one version, named like the platform: print it once.
    cell_name = platform if version == platform else f"{platform} {version}"
    print(f"{cell_name}, {arm}: assigned {assigned:,}, exposed {seen:,}, missing {assigned - seen:,}")

# The deficit: the treatment arm of Android 4.12 is the only cell that loses users to a crash; the others lose only
# the users with no sessions in the test at all, a few in each arm.
missing = {(platform, version, arm): assigned - seen for platform, version, arm, assigned, seen in rows}
worst = max(missing, key=missing.get)
assert worst == ("Android", "4.12", "treatment")
crash_assigned = next(a for p, v, arm, a, _ in rows if (p, v, arm) == worst)
crash_seen = next(s for p, v, arm, _, s in rows if (p, v, arm) == worst)
print(f"cell with the deficit: Android 4.12, treatment, exposed {crash_seen / crash_assigned:.1%} of assigned")
```

Output:

```text
iOS 5.9, control: assigned 7,785, exposed 7,752, missing 33
iOS 5.9, treatment: assigned 7,824, exposed 7,787, missing 37
iOS 6.0, control: assigned 18,111, exposed 18,032, missing 79
iOS 6.0, treatment: assigned 18,463, exposed 18,364, missing 99
Android 4.12, control: assigned 1,902, exposed 1,891, missing 11
Android 4.12, treatment: assigned 1,940, exposed 0, missing 1,940
Android 4.13, control: assigned 5,636, exposed 5,610, missing 26
Android 4.13, treatment: assigned 5,711, exposed 5,690, missing 21
Android 4.14, control: assigned 11,404, exposed 11,355, missing 49
Android 4.14, treatment: assigned 11,147, exposed 11,096, missing 51
web, control: assigned 5,071, exposed 5,042, missing 29
web, treatment: assigned 5,006, exposed 4,979, missing 27
cell with the deficit: Android 4.12, treatment, exposed 0.0% of assigned
```

The missing exposures sit in one cell. Count the assigned and exposed users of `new-checkout` in each platform, app version and arm, and the cell with the largest gap between the two is the one to look at. In the treatment arm on Android 4.12, assigned 1,940, exposed 0, missing 1,940. That cell is the deficit: Android 4.12, treatment, exposed 0.0% of assigned. Every other cell loses only users with no session in the test at all, a small share of each cell's users, alike in both arms.

The mechanism is what makes this a crash rather than a fault in the assignment. Exposure is logged at the first session in the test. A user whose app crashes before that session never logs one, and so drops out of the exposed count without an error. The split of assigned users is untouched, because the crashing users were assigned and are still counted as assigned. The loss shows only in the exposed split, which is the split that the [check section](#check-the-split) reads.

The crash removes the exposure of 1,940 of treatment's 50,091 assigned users, a small share of that arm. The team first ran `new-checkout` on 40,000 users, and at that size the exposed split did not reach the book's line, in part because chance had given treatment more assigned users than control. So the test runs on 100,000 users, so that the split check catches a loss of that size, a choice made after the 40,000-user run missed it. [The plan](https://github.com/rollingedition/book-experimentation-and-ab-testing/blob/53cd22ee869c6878738177f648d1fcc4f77d55f1/examples/experiments/new-checkout/plan.toml) states the size, and [chapter 4](#size-a-test-before-it-starts) covers how size sets what a check can detect.

The crash also changes the estimate, and the way to see how much is to compare three estimates of the same change. Before running it, decide which of the three estimates you expect to land nearest the simulator's effect on users who can open the checkout, and whether the exposed-only one will land above or below the one on all assigned users.

Example `crash-bias` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Three estimates of new-checkout's effect on orders per user: exposed users only, all assigned users, and the users who
did not crash. The exposed-only comparison loses treatment's crashed users while control keeps the users who would have crashed,
so its arms hold different users; the simulator's truths are printed beside the samples to check them."""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import plans, stats, world

EXPERIMENT = "new-checkout"
run = world.run_experiment(EXPERIMENT)
users = run.population.users
in_test = run.days >= 0                                      # the 14 test days
orders = run.observed.orders[:, in_test].sum(axis=1)         # completed orders per user in the test
sessions = run.observed.sessions[:, in_test].sum(axis=1)
exposed = sessions > 0                                       # exposure is logged at the first session in the test
arms = np.asarray(run.observed.arm)
control, treatment = arms == "control", arms == "treatment"
# Android 4.12 users crash under treatment; the mask marks them in both arms, so the non-crash comparison drops
# control's would-have-crashed users too.
crash = (users.platform == world.PLATFORMS.index("Android")) & (users.version == "4.12")
noncrash = ~crash


def relative_line(label, a, b):
    """Print the relative effect of b over a, with its 95% interval and the two group sizes."""
    est = stats.difference(a, b)
    base = a.mean()
    print(f"{label}: {est.diff / base:+.1%}, 95% interval [{est.low / base:+.1%}, {est.high / base:+.1%}], "
          f"n = {est.n_a:,} control, {est.n_b:,} treatment")


# Exposed users only: treatment loses its crashed users; control keeps the users who would have crashed.
relative_line("naive estimate, exposed users",
              orders[control & exposed].astype(float), orders[treatment & exposed].astype(float))
# All assigned users, crashes included: a crash leaves its users with no orders, so they count as zeros.
relative_line("intent-to-treat estimate, assigned users",
              orders[control].astype(float), orders[treatment].astype(float))
# The users who could open the checkout, in both arms: the effect of the change itself.
relative_line("non-crash estimate, users who did not crash",
              orders[control & noncrash].astype(float), orders[treatment & noncrash].astype(float))

# The model's expected means over the same users. Only these lines read the simulator's planted effect.
truth_c, truth_t = world.expected_means(EXPERIMENT, "orders_per_user")
truth_itt = truth_t / truth_c - 1
nc_users = users.take(np.flatnonzero(noncrash))
nc_c, nc_t = world.expected_means(EXPERIMENT, "orders_per_user", users=nc_users)
truth_nc = nc_t / nc_c - 1
print(f"true effect (simulator), intent-to-treat: {truth_itt:+.1%}")
print(f"true effect (simulator), non-crash users: {truth_nc:+.1%}")
# Treatment's exposed users are its non-crash users, less the few with no session, who drop out of both arms alike;
# control's exposed users are nearly all its users. So this is the expected value of the exposed-only contrast, not
# the effect of anything.
print(f"expected value (simulator), exposed-only contrast: {nc_t / truth_c - 1:+.1%}")

# The planted non-crash effect is stored; the intent-to-treat truth is derived from the sampled population, so it is not.
truth = plans.load_truth(EXPERIMENT)["truth"]
assert abs(truth_nc - truth["orders_per_user"]["relative"]) < 0.001
```

Output:

```text
naive estimate, exposed users: +0.8%, 95% interval [-1.6%, +3.3%], n = 49,682 control, 47,916 treatment
intent-to-treat estimate, assigned users: -3.1%, 95% interval [-5.5%, -0.7%], n = 49,909 control, 50,091 treatment
non-crash estimate, users who did not crash: +0.8%, 95% interval [-1.7%, +3.2%], n = 48,007 control, 48,151 treatment
true effect (simulator), intent-to-treat: -1.7%
true effect (simulator), non-crash users: +2.0%
expected value (simulator), exposed-only contrast: +2.3%
```

The first comparison uses only the exposed users, and it is the one a team might read first. It gives +0.8%, 95% interval [-1.6%, +3.3%], n = 49,682 control, 47,916 treatment. The simulator's intent-to-treat effect, which counts every assigned user, is -1.7%, so the two point estimates differ in sign. In treatment the crashed users never log an exposure, so their zero orders leave the comparison. In control nobody crashes, so the Android 4.12 users who would have crashed stay in. The arms then hold different users, and the comparison is neither the effect on all assigned users nor the effect on users who could open the checkout.

An intent-to-treat estimate is an experiment's result computed over everyone assigned to each group, whether or not they received or used the change. It keeps the groups comparable, but it dilutes the effect when many people never saw the change. Here it gives a crashed user zero orders, and it comes to -3.1%, 95% interval [-5.5%, -0.7%], n = 49,909 control, 50,091 treatment. Its interval excludes zero, and it contains the simulator's intent-to-treat effect. The third comparison, among users who did not crash, is +0.8%, 95% interval [-1.7%, +3.2%], n = 48,007 control, 48,151 treatment. Its interval contains the non-crash effect the simulator was built with, which is +2.0%. Among users who can open the checkout, the simulator's effect is positive, and this run's estimate agrees in sign, though its interval includes zero. The loss in the intent-to-treat comparison comes from the users who crash.

The prediction is answered in one sentence: the exposed-only estimate landed above the all-assigned one, as predicted, but it tied with the non-crash estimate for nearest to the effect on users who can open the checkout, so this run does not separate them. The exposed-only contrast's expected value (+2.3%) sits close to the non-crash effect (+2.0%), because the only difference between their users is control's Android 4.12 users, a small group. This run doesn't show that difference, since the exposed and non-crash estimates print the same value and each interval is far wider than the gap between the expected values. What the run shows is the gap from the exposed estimate to the intent-to-treat estimate, which comes from dropping the crashed users' zeros. The exposed interval includes zero, so this run doesn't settle the sign of the exposed comparison.

**Working rule:** Estimate the effect on all assigned users, and count a user who crashed as having no orders. Use an exposed-only comparison as a check on a crash, next to the split check, and never as the effect of the change.

## Split by session {#split-by-session}

A test can assign an arm to each session rather than to each user, and then the same user can meet both arms. The `session-split` experiment does this on purpose, so it shows how many users are affected.

Example `both-arms-per-user` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""In session-split the arm is chosen per session, so most users see both arms: this counts the users whose sessions fall
in each. Each session's arm comes from the hash of its own ID, so one user's sessions scatter across both arms, which is
why a session-level split cannot be read as a user-level test."""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import assign, world

run = world.run_experiment("session-split")
users = run.population.users
in_test = run.days >= 0                                              # the 14 test days
sessions = run.observed.sessions[:, in_test].sum(axis=1).astype(np.int64)  # sessions per user in the test

# One ID per session, "u-000042/s3" for a user's third session. The owner of each session is its user's row.
owner = np.repeat(np.arange(len(users)), sessions)
# Each session's number within its user's sessions, from 1.
number = np.arange(owner.size) - np.repeat(np.cumsum(sessions) - sessions, sessions) + 1
session_ids = [f"{uid}/s{k}" for uid, k in zip(users.ids[owner], number)]
arms = assign.assign_arms(session_ids, "session-split", ["control", "treatment"], [0.5, 0.5])

# A user sees an arm when at least one of their sessions falls in it.
sees_control = np.bincount(owner[arms == "control"], minlength=len(users)) > 0
sees_treatment = np.bincount(owner[arms == "treatment"], minlength=len(users)) > 0
both = sees_control & sees_treatment

print(f"users: {len(users):,}")
print(f"sessions in the test: {owner.size:,}")
print(f"users who see both arms: {both.mean():.1%} ({int(both.sum()):,} of {len(users):,})")
multi = sessions >= 2
print(f"users with two or more sessions: {int(multi.sum()):,}")
print(f"share of those who see both arms: {both[multi].mean():.1%}")
```

Output:

```text
users: 40,000
sessions in the test: 867,326
users who see both arms: 96.7% (38,668 of 40,000)
users with two or more sessions: 39,444
share of those who see both arms: 98.0%
```

Each session here gets its own ID, which is hashed to an arm, and the users whose sessions fall in each arm are then counted. Most users see both arms, 96.7% (38,668 of 40,000). The share is high because each session's arm is an independent draw, and a user with several sessions is likely to draw both arms. The share therefore depends on how many sessions each user has, and a heavier user is more likely to see both arms. Among the 39,444 users with two or more sessions, 98.0% see both arms.

The split itself is still random, and each session is still assigned fairly. What changes is [the unit of the decision](#pick-the-unit-of-randomisation). A user who sees both arms cannot be placed in one arm for the comparison without choosing how to count that user, and this test gives no answer to that choice. Reading the test per user means choosing one arm for each user who saw two, and the comparison then depends on which choice the team made. [Chapter 5](#choose-and-compute-the-metrics) says what such a test can estimate when it is analysed by the session.

## Ramp up in steps {#ramp-up-in-steps}

A change that might crash for some users is safer when it goes to a small share first. A ramp-up is the release of a change to a growing share of users in steps, such as 1%, then 5%, then half, with a check at each step before the next. A fault caught at an early step reaches few people. That only protects the team if the check run at each step would notice trouble at that step's size.

Each step is a threshold on the same buckets, and the [split check](#check-the-split) reads each step's split. The 1% step takes the users whose bucket is at or above 9,900, the 5% step those at or above 9,500, and the 50% step those at or above 5,000, which are the test's treatment buckets. Because the thresholds are nested, a user treated at 1% is still treated at 5%, and each step adds users without moving anyone out. A new salt at each step would break that, and the [production section](#when-the-split-breaks-in-production) says how.

Example `ramp-catches-crash` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Ramp new-checkout to 1%, 5% and 50% of users and check each step's exposed split against its share. The steps are
nested, since each threshold cuts the same hash buckets from the top, so the 50% step is the test's treatment arm. A
crash on Android 4.12 removes treated users' exposure. The split check fires only at the 50% step, where the drift is
too large to be chance; at 1% and 5% the cell count shows the crash instead, as the treated Android 4.12 users with
the lowest exposure, at every step."""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import assign, plans, world

run = world.run_experiment("new-checkout")
users = run.population.users
salt = plans.load_plan("new-checkout")["hash_salt"]
buckets = np.array([assign.bucket(uid, salt) for uid in users.ids])     # each user's bucket, 0 to 9,999
platform = np.asarray(users.platform)
version = np.asarray(users.version)
crash = (platform == world.PLATFORMS.index("Android")) & (version == "4.12")

in_test = run.days >= 0
# Each arm's own potential outcomes: the treatment table holds the crash, the control table does not.
exposed_treatment = run.tables["treatment"].sessions[:, in_test].sum(axis=1) > 0
exposed_control = run.tables["control"].sessions[:, in_test].sum(axis=1) > 0
cells = sorted({(int(p), str(v)) for p, v in zip(platform, version)})  # platform and app version, as find-the-crash counts

for share in (0.01, 0.05, 0.50):
    # The nested threshold: users at or above the cut are treated, so the 50% step is the test's treatment buckets.
    treated = buckets >= 10_000 - round(share * 10_000)
    treated_exposed = int((treated & exposed_treatment).sum())
    control_exposed = int((~treated & exposed_control).sum())
    chi2, p = assign.srm_chi_square([treated_exposed, control_exposed], [share, 1 - share])
    label = f"{share:.0%} step"
    print(f"{label}, treated users: {int(treated.sum()):,}")
    print(f"{label}, treated users missing exposure: {int((treated & ~exposed_treatment).sum()):,}")
    print(f"{label}, crashing users among them: {int((treated & crash).sum()):,}")
    print(f"{label}, untreated users exposed: {control_exposed:,}")
    print(f"{label}, exposed split chi-square: {chi2:.2f}")
    print(f"{label}, exposed split p-value: {p:.3f}" if p >= 0.001 else f"{label}, exposed split p-value: < 0.001")
    fires = p < 0.001
    print(f"{label}, rule fires: {'yes' if fires else 'no'}")
    # Among treated users, the platform and app version cell with the lowest share exposed, and its counts.
    shares = {}
    for p_code, v in cells:
        cell = treated & (platform == p_code) & (version == v)
        if cell.any():
            shares[(p_code, v)] = (int((cell & exposed_treatment).sum()), int(cell.sum()))
    low = min(shares, key=lambda k: shares[k][0] / shares[k][1])
    name = world.PLATFORMS[low[0]] if low[1] == world.PLATFORMS[low[0]] else f"{world.PLATFORMS[low[0]]} {low[1]}"
    seen, n = shares[low]
    print(f"{label}, treated cell with the lowest exposure: {name}, {seen:,} of {n:,} exposed")
    assert (name, seen) == ("Android 4.12", 0)
    assert fires == (share >= 0.50)
```

Output:

```text
1% step, treated users: 976
1% step, treated users missing exposure: 35
1% step, crashing users among them: 33
1% step, untreated users exposed: 98,551
1% step, exposed split chi-square: 2.95
1% step, exposed split p-value: 0.086
1% step, rule fires: no
1% step, treated cell with the lowest exposure: Android 4.12, 0 of 33 exposed
5% step, treated users: 4,947
5% step, treated users missing exposure: 191
5% step, crashing users among them: 168
5% step, untreated users exposed: 94,602
5% step, exposed split chi-square: 9.51
5% step, exposed split p-value: 0.002
5% step, rule fires: no
5% step, treated cell with the lowest exposure: Android 4.12, 0 of 168 exposed
50% step, treated users: 50,091
50% step, treated users missing exposure: 2,175
50% step, crashing users among them: 1,940
50% step, untreated users exposed: 49,682
50% step, exposed split chi-square: 31.96
50% step, exposed split p-value: < 0.001
50% step, rule fires: yes
50% step, treated cell with the lowest exposure: Android 4.12, 0 of 1,940 exposed
```

Ramp `new-checkout` through the three steps and check each step's exposed split against its share. At the 1% step, 976 users are treated, and 35 of them have no exposure. The exposed split has p 0.086, and the 5% step's has p 0.002, both over the line.

The split check at the book's line fires at 50% and not at 1% or 5%; the 50% numbers are in [check the split](#check-the-split). At 5%, 4,947 users are treated, and 191 of them have no exposure, of whom 168 are crashing users.

At 50% the rule fires, with p < 0.001, and 2,175 treated users have no exposure.

The cell count shows the crash at every step, where the split check does not fire until 50%. Among treated users, the cell with the lowest exposure is Android 4.12 at each step: at 1%, Android 4.12, 0 of 33 exposed; at 5%, Android 4.12, 0 of 168 exposed; at 50%, Android 4.12, 0 of 1,940 exposed.

**Working rule:** Ramp on one salt, with nested thresholds that grow into the test's treatment range. At each step, run the SRM check on the exposed split and count treated users' exposure by platform and app version; hold the ramp when p is below 0.001 or when a cell of treated users logs no exposures. A small step gives the split check too little to go on, so its cell count is the check that can catch a crash early.

## A mismatch in real data {#a-mismatch-in-real-data}

The simulator's crash was built in, so its cause is known. A real archive of tests gives no such answer, and the book can only count what the archive records. The Upworthy Research Archive is a time series of 32,487 experiments on Upworthy.com, in which each reader's browser session was assigned at random to a package ([Matias and colleagues, 2021](https://doi.org/10.1038/s41597-021-00934-7)). The copy this book ships is the archive's exploratory set, with 4,873 tests, and impressions for each arm.

The archive doesn't record what split each test planned, so the book assumes equal shares, and every flag in this section depends on that. The paper says each session was assigned to a package at random, but no source the book read states equal shares.

Example `upworthy-srm-by-month` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Count the Upworthy archive's tests whose impressions split unevenly across arms, by the month each was first seen, at
p < 0.001 against an equal split. The equal split is the book's assumption, not a fact the archive records, so each test
is checked by hand and again with scipy's chisquare, which assumes equal counts by default."""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np
from scipy import stats as sps

from lib import archives
from lib.figures import ACCENT, INK, new_figure, save

LINE = 0.001
WINDOW = ("2013-06", "2014-01")  # the months where most flags fall, from the table below

df = archives.load_upworthy()
by_month = archives.upworthy_srm_by_month(df, p_flag=LINE)
tests, flagged = int(by_month["tests"].sum()), int(by_month["flagged"].sum())
window = by_month[by_month["month"].between(*WINDOW)]
print(f"tests: {tests:,}")
print(f"flagged at p < 0.001: {flagged:,} of {tests:,} tested ({flagged / tests:.1%})")
print(f"expected by chance at p < 0.001: {tests * LINE:.1f}")
print(f"flagged, first seen {WINDOW[0]} to {WINDOW[1]}: {int(window['flagged'].sum()):,}")

# Every test by hand, then scipy's chisquare, which must agree on each. The flagged ones are kept for the checks.
flags = []  # (p, test ID, impressions by arm)
for test_id, arms in df.groupby("test_id", sort=True):
    imp = arms["impressions"].to_numpy(dtype=float)
    expected = imp.sum() / len(imp)  # the equal split
    chi2 = float(((imp - expected) ** 2 / expected).sum())
    p = float(sps.chi2.sf(chi2, len(imp) - 1))
    stat, p_scipy = sps.chisquare(imp)  # scipy's default: equal expected counts
    assert abs(stat - chi2) < 1e-6 * max(1.0, chi2) and abs(p_scipy - p) < 1e-9
    if p < LINE:
        flags.append((p, test_id, imp))
assert len(flags) == flagged  # the by-hand count matches the table

# The flagged test with the smallest p, by test ID only, with its impressions in arm order.
p, test_id, imp = min(flags, key=lambda f: (f[0], f[1]))
print(f"flagged test with the smallest p: {test_id}")
for index, count in enumerate(imp):
    print(f"{test_id}, arm {index}: {int(count):,} impressions")

# The months with the most flags, most first, ties by month.
for row in by_month.sort_values(["flagged", "month"], ascending=[False, True]).head(2).itertuples():
    print(f"most flags, {row.month}: {int(row.flagged):,} of {int(row.tests):,} tested")

fig, ax = new_figure()
colours = [ACCENT if WINDOW[0] <= m <= WINDOW[1] else INK for m in by_month["month"]]
ax.bar(np.arange(len(by_month)), by_month["share"], color=colours)
ax.set_xticks(np.arange(len(by_month)), by_month["month"], rotation=90)
ax.set_ylabel("share of tests flagged")
ax.set_xlabel("month first seen")
save(fig, "flagged-tests-by-month")
```

Output:

```text
tests: 4,873
flagged at p < 0.001: 753 of 4,873 tested (15.5%)
expected by chance at p < 0.001: 4.9
flagged, first seen 2013-06 to 2014-01: 740
flagged test with the smallest p: 5348bd88fe9c5a1bf500001b
5348bd88fe9c5a1bf500001b, arm 0: 1,917 impressions
5348bd88fe9c5a1bf500001b, arm 1: 2,108 impressions
5348bd88fe9c5a1bf500001b, arm 2: 25,314 impressions
5348bd88fe9c5a1bf500001b, arm 3: 1,902 impressions
5348bd88fe9c5a1bf500001b, arm 4: 2,026 impressions
5348bd88fe9c5a1bf500001b, arm 5: 1,966 impressions
5348bd88fe9c5a1bf500001b, arm 6: 2,022 impressions
5348bd88fe9c5a1bf500001b, arm 7: 2,006 impressions
5348bd88fe9c5a1bf500001b, arm 8: 1,992 impressions
most flags, 2013-12: 127 of 147 tested
most flags, 2013-11: 120 of 142 tested
figure: figures/flagged-tests-by-month.svg
```

Each test's impressions are checked against an equal split at p below 0.001, each against the chi-square distribution with its number of arms minus one degrees of freedom, by hand and with scipy's `chisquare`, which assumes equal counts by default. The two agree on every test, and the example asserts it. Across the copy, 753 of 4,873 tested (15.5%) tests are flagged, where chance alone would flag about 4.9 of those tests. Of the flagged tests, 740 were first seen between June 2013 and January 2014.

Figure 3.1 shows the share of tests flagged in each month of first sight. The eight months from June 2013 to January 2014 are in accent. The months from July to December 2013 stand far above the rest, and the window's first and last months stand above every month outside it. The most flagged month is December 2013, with 127 of 147 tested.

*Figure 3.1. Share of tests flagged at p below 0.001, by month first seen; June 2013 to January 2014 in accent.*

![Bars of the share of tests flagged in each month first seen, from 2013 to 2015: the eight months from June 2013 to January 2014 are in accent; the months from July to December 2013 stand far above the rest, and the window's first and last months stand above every month outside it](https://rollingedition.ai/books/experimentation-and-ab-testing/2027.01.3/figures/flagged-tests-by-month.svg)

The flagged test with the smallest p-value is 5348bd88fe9c5a1bf500001b. Its impressions are uneven across its arms: arm 2 received 25,314 impressions, and arm 3 received 1,902 impressions. The archive records no cause for this test, and the book does not supply one.

The archive's authors reported this problem in 2024. [Matias and colleagues (2024)](https://doi.org/10.1038/s41597-024-03600-w) correct the archive's paper: tests run between 25 June 2013 and 10 January 2014 may have been affected, which the correction puts at 7,004 A/B tests, or 22% of experiments, across the full archive. They recommend omitting every experiment in that window from causal analysis. Their explanation, which they label a hypothesis, is that a web cache served one arm at a time in that window. Their [June 2024 update](https://upworthy.natematias.com/2024-06-upworthy-archive-update.html) adds a column that flags tests whose randomisation is in doubt, and the correction calls that column `problem`. The copy this book ships has no `problem` column, so the book cannot use the authors' flag. It does not claim the authors' method either. The update says the analysis "can't prove it either way", and this section does not try to.

The two counts measure different things. The book's 753 of 4,873 tested (15.5%) comes from a copy with a stated equal-split assumption, and the authors' 7,004 comes from the full archive with their own check. Both point to the same window, and the book's flags fall almost entirely in the months it spans. A 2026 preprint on transporting effects across time also leaves that window out, following the 2024 correction ([arXiv 2603.07018](https://arxiv.org/abs/2603.07018)).

**Working rule:** Before a historical archive answers a causal question, check each test's split against the planned split, and omit the windows that its maintainers flag, as the authors recommend. Say in the write-up that any equal-split assumption is the analyst's own.

## Hashing IDs in logs {#hashing-ids-in-logs}

The assignment log records which arm each user saw. An analyst reading that log should be able to count users per arm without holding the user IDs, so each row holds a hash of the ID rather than the ID itself. Assignment uses a salted SHA-256 because a bucket only needs to be stable and well mixed, and nothing is lost if someone reads the salt in the plan. A log pseudonym is different. Anyone who can recompute it can match a known ID to its row, so the safer choice for IDs written to logs is a keyed hash, an HMAC with SHA-256 under a log key. A salt written in a plan or in code can be read by anyone who reads them, whereas a key is kept secret, apart from the logs and the code.

The row also keeps the arm, so counts per arm need no ID. [Data Governance as Code](https://rollingedition.com/data-governance-as-code/s/consistent-pseudonyms) builds its pseudonym as an HMAC with SHA-256 under a key that only one job holds, and names HMAC (RFC 2104) as the construction for keying a hash.

**Working rule:** Write a keyed HMAC of the user ID into an assignment log, never the raw ID or a hash under the assignment salt, and keep the key apart from the logs and the code.

## When the split breaks in production {#when-the-split-breaks-in-production}

Three failures in production look like a clean test until the split check is run on the right counts.

The first is a salt changed in the middle of a test. It moves about half the users to the other arm, so the comparison at the end mixes two sets of users, as the [hash section](#hash-users-into-arms) showed. The fix is to keep the salt in the plan and to treat a changed salt as the start of a new test.

The second is a ramp step that re-randomises. If each step draws a fresh assignment instead of cutting the same buckets, users move between arms at every step. A user who saw the change at one step may be in control at the next, and the arms no longer hold the users they started with. The [ramp section](#ramp-up-in-steps) keeps the thresholds nested for this reason.

The third is a log that drops crashing users without an error. The `new-checkout` crash is the case. The crashing users were assigned, and their app never logged a session, so a comparison of logged users shows a gap and no error message says why. The [planted crash](#the-planted-crash) section found it from the exposed counts, and only the exposed counts showed it.

## Decisions on assignment {#decisions-on-assignment}

- **Randomise the unit that the decision is about.** The reorder button assigns users, because each user sees it on every visit. A session-level test puts most users in both arms, as [split by session](#split-by-session) showed.
- **Write the salt into the plan and keep it fixed.** A changed salt moves about half the users, so no comparison across the change is a comparison of the planned arms.
- **Give each layer one salt, each experiment its own range of it, and no two layers the same salt.** Separate ranges keep experiments in one layer apart; separate salts keep layers independent.
- **Run the SRM check on the counts that the analysis uses, before any read.** A p-value below 0.001 stops the read until its cause is known.
- **Estimate on all assigned users.** An exposed-only comparison is a check on a crash, not the effect of the change.
- **Ramp on nested thresholds that grow into the treatment range, and check each step's exposed split and its treated cells.** A step too small for the split check can still show a crash in a cell of treated users.

A split is checked on the counts that the analysis reads, and a crash removes users from those counts without an error. [Chapter 5](#choose-and-compute-the-metrics) runs this check before it first reads the free-delivery test, and from [chapter 7](#stop-early-without-fooling-yourself) on, every example that reads a simulated test's arms prints the check first, so none of them reads a flagged split as a result.
