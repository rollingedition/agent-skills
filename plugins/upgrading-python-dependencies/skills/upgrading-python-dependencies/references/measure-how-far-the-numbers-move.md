---
title: "Upgrading Python Dependencies"
chapter: "Measure how far the numbers move, and whether it matters"
chapter_id: measure-how-far-the-numbers-move
book: upgrading-python-dependencies
edition: 2027.01.3
verified: 2027-01-01
edition_code: J24W-03XT
canonical: https://rollingedition.com/upgrading-python-dependencies/measure-how-far-the-numbers-move
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Measure how far the numbers move, and whether it matters,” chapter 7 of Upgrading Python Dependencies, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies/measure-how-far-the-numbers-move. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Measure how far the numbers move, and whether it matters

By the end of this chapter you can measure how far an upgrade moves a model, say whether that's a large move, and decide what to do with the model and with the list it produces.

Some visits run past their booked time. The lift company sends a second engineer to 100 of them in advance: the 100 that its overrun model scores as most likely to run late. Then it tried an upgrade of XGBoost, the library that fits the model, from 3.4.1 to 3.5.0, and 33 of those visits left the list. As many others came in.

Nothing else had changed. The visits, the settings and the code were the same, and the model trained without an error. Did the upgrade break it? And which 100 visits should get the second engineer? To answer, we'll count what changed, find the cause, and try to undo it.

## Count the decisions that changed {#count-changed-decisions}

How do you compare two models that score every visit and agree exactly on none? We'll try the obvious ways on one fit from each release, with the same settings. The visits are generated: 4,000 of them, each with one of 12 types of lift, four measurements, and whether it overran. The model trains on the first 3,200 and scores the other 800, and the list of 100 is drawn from those. In the output, data seed 11 names the set of visits that we treat as the company's. The training seed [comes in later](#compare-with-a-new-seed).

Example `same-model-two-releases` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""The company's model on two XGBoost releases: the same visits, the same settings, only the release differs.

The line to read is "visits changed": how many of the 100 visits on the old list are not on the new one.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import overrun as o

with tempfile.TemporaryDirectory() as root:
    old, new = o.Models(Path(root)).fits([o.run("3.4.1", o.MAIN_DATA_SEED, 0), o.run("3.5.0", o.MAIN_DATA_SEED, 0)])

print("xgboost version, environment for 3.4.1:", old.version)
print("xgboost version, environment for 3.5.0:", new.version)
print("loss, release 3.4.1, data seed 11, training seed 0:", f"{old.loss:.3f}")
print("loss, release 3.5.0, data seed 11, training seed 0:", f"{new.loss:.3f}")
print("rows in the test set, data seed 11:", len(old.scores))
print("rows differing at four decimals, data seed 11, training seed 0:", o.differing_rows(old, new))
print("visits changed, data seed 11, training seed 0:", o.changed(old, new))
# The visits that are on one of the two lists and not on both: those that left and those that came in.
print("visits with a different decision, data seed 11, training seed 0:", len(set(old.top) ^ set(new.top)))
left = [rank for rank, visit in enumerate(old.top, start=1) if visit not in new.top]  # ranks on the old list
print("best old rank among the changed visits, data seed 11, training seed 0:", min(left))
print("changed visits from old ranks 1 to 50, data seed 11, training seed 0:", sum(rank <= 50 for rank in left))
print("changed visits from old ranks 91 to 100, data seed 11, training seed 0:", sum(rank > 90 for rank in left))
print("gap at rank 100, release 3.4.1, data seed 11, training seed 0:", f"{old.gap:.4f}")
print("gap at rank 100, release 3.5.0, data seed 11, training seed 0:", f"{new.gap:.4f}")
```

Output:

```text
xgboost version, environment for 3.4.1: 3.4.1
xgboost version, environment for 3.5.0: 3.5.0
loss, release 3.4.1, data seed 11, training seed 0: 0.635
loss, release 3.5.0, data seed 11, training seed 0: 0.612
rows in the test set, data seed 11: 800
rows differing at four decimals, data seed 11, training seed 0: 800
visits changed, data seed 11, training seed 0: 33
visits with a different decision, data seed 11, training seed 0: 66
best old rank among the changed visits, data seed 11, training seed 0: 1
changed visits from old ranks 1 to 50, data seed 11, training seed 0: 10
changed visits from old ranks 91 to 100, data seed 11, training seed 0: 7
gap at rank 100, release 3.4.1, data seed 11, training seed 0: 0.0021
gap at rank 100, release 3.5.0, data seed 11, training seed 0: 0.0005
```

Comparing every score, as [a snapshot](#store-the-plan-as-a-snapshot) would, fails everywhere: 800 of the 800 scores differ at four decimals. We call this numerical drift: how far a program's numbers move between two releases on the same input. A test that fails on every row doesn't say which rows matter.

So allow some drift? A **tolerance** is the largest difference at which two numbers still count as equal, so that a comparison can pass over differences too small to matter. Someone has to choose it. Is 0.01 too much for the score of a visit? Nobody at the company could say, because nobody acts on a score. Whatever tolerance we picked, the test would tell us about our choice and not about the model.

The loss is one number for the whole model: how far its scores are from what happened, on average, so lower is better. It falls from 0.635 to 0.612. By that measure the new model is a little better, which is good to know and doesn't help. The loss can't say which visits moved.

What the company acts on is the list, so that's the place to count. 33 visits left it, and because it always holds 100, as many others came in. Each of those 66 visits is a decision change, an input that gets a different decision from two runs. They come in pairs, one out and one in, so from here on we count pairs and say that 33 visits changed. A visit's rank within the list doesn't count, because all 100 get the same second engineer.

Research papers [have a name and a measure for this](https://papers.nips.cc/paper_files/paper/2016/hash/dc5c768b5dc76a084531934b34601977-Abstract.html). **Prediction churn** is the share of inputs that get a different prediction from two versions of a model, whichever version is right. Here that's 66 of 800.

Perhaps the visits that left were barely on the list. That would be a comfort, and it isn't so. Only 7 of the 33 came from the last ten places, and 10 came from the top half. The highest of them had rank 1.

One more thing can change a list, and it needs no upgrade: another machine. Adding the same numbers in a different order can change the last digits of the sum, which [XGBoost's FAQ](https://xgboost.readthedocs.io/en/stable/faq.html) gives as a reason for slightly different results between runs. In finished scores that's harmless here. The 100th and 101st scores are 0.0021 apart on the old release and 0.0005 on the new one, thousands of times more than a change in the seventh decimal. During training, though, the same digits could tip the choice of a split, and we haven't measured how far that goes. So fit both releases on one machine, as we did. And if a list changes when nobody upgraded anything, ask first whether it was made somewhere else.

**Working rule:** Compare two models by the decisions that people act on, and count the ones that changed. Compare the scores themselves only where people use the score, as they use a price or a forecast. Then someone can say what difference matters, and a tolerance has a reason.

## Prove that the new default did it {#prove-the-default-did-it}

A third of [the list](#count-changed-decisions) changed after the upgrade. To say that it changed because of the upgrade, we need a cause that we can switch on and off. [Chapter 6](#what-an-interface-diff-misses) left a suspect: a default that XGBoost 3.5.0 sets in its compiled code, where an interface diff can't see it.

The default concerns columns that hold categories, such as the type of lift. A tree can split such a column in two ways. A **one-hot split** is a decision-tree split on a categorical column that separates one category from all the others. A **partition split** is a decision-tree split on a categorical column that divides the categories into two groups of any size. So the first asks whether a lift is of one type, and the second whether its type is in one group of types. The setting `max_cat_to_onehot` says which one to use: a column with fewer categories than that number gets one-hot splits, and any other gets partition splits. In 3.4.1 it's 4, so the company's 12 types of lift were divided into groups. In 3.5.0 it's 4294967295, [the largest 32-bit number](https://github.com/dmlc/xgboost/blob/v3.5.0/src/tree/param.h), so every type is tested by itself. The change is deliberate. The [release notes](https://xgboost.readthedocs.io/en/stable/changes/v3.5.0.html) call one-hot splits more consistent and generally more accurate.

If this is the whole cause, the old release with the new value forced on it should give the new release's scores. It's the test that [chapter 4](#put-one-file-back) made with a file, made here with a setting. We run it on the company's visits and on two more generated sets, with ten fits on each, and keep one comparison with nothing forced as the control.

Example `force-the-new-default` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Force the new default on 3.4.1 and compare it with 3.5.0, over three data seeds and ten training seeds.

The proof is "fits with bit-identical raw scores"; the control shows what the same comparison finds with no forcing.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import envs, overrun as o

# Runs on each release: a tiny fit that sets nothing, then the threshold that its saved settings hold.
SETTINGS = """
import json
import numpy as np
import xgboost as xgb
booster = xgb.train({}, xgb.DMatrix(np.array([[0.0], [1.0]]), label=[0, 1]), num_boost_round=1)
settings = json.loads(booster.save_config())
print(settings["learner"]["gradient_booster"]["tree_train_param"]["max_cat_to_onehot"])
"""

grid = [(data, train) for data in o.DATA_SEEDS for train in o.TRAIN_SEEDS]
runs = ([o.run("3.4.1", d, t, **o.NEW_DEFAULT_ON_OLD) for d, t in grid]
        + [o.run("3.5.0", d, t) for d, t in grid]
        + [o.run("3.4.1", o.MAIN_DATA_SEED, 0)])  # control: 3.4.1 with no forcing
with tempfile.TemporaryDirectory() as root:
    models = o.Models(Path(root))
    for release in o.RELEASES:
        saved = envs.run_with_flags(models.python[release], [], ["-c", SETTINGS])
        saved.check_returncode()
        print(f"max_cat_to_onehot in the saved settings, release {release}:", saved.stdout.strip())
    answers = models.fits(runs)

n = len(grid)
forced, new, control = answers[:n], answers[n:2 * n], answers[-1]
assert all(o.identical(a, b) for a, b in zip(forced, new))  # every pair of fits, to the last bit
for data in o.DATA_SEEDS:
    rows = [i for i, (d, _) in enumerate(grid) if d == data]
    print(f"fits with bit-identical raw scores, data seed {data}, training seeds 0 to 9:",
          f"{sum(o.identical(forced[i], new[i]) for i in rows)} of {len(rows)}")
    print(f"rows differing at four decimals, data seed {data}, training seeds 0 to 9:",
          sum(o.differing_rows(forced[i], new[i]) for i in rows))
    print(f"fits with the top 100 unchanged, data seed {data}, training seeds 0 to 9:",
          f"{sum(o.changed(forced[i], new[i]) == 0 for i in rows)} of {len(rows)}")
print("fits compared, all data seeds and training seeds:", n)
print("control, 3.4.1 with no forcing, rows differing at four decimals, data seed 11, training seed 0:",
      o.differing_rows(control, new[grid.index((o.MAIN_DATA_SEED, 0))]))
```

Output:

```text
max_cat_to_onehot in the saved settings, release 3.4.1: 4
max_cat_to_onehot in the saved settings, release 3.5.0: 4294967295
fits with bit-identical raw scores, data seed 11, training seeds 0 to 9: 10 of 10
rows differing at four decimals, data seed 11, training seeds 0 to 9: 0
fits with the top 100 unchanged, data seed 11, training seeds 0 to 9: 10 of 10
fits with bit-identical raw scores, data seed 23, training seeds 0 to 9: 10 of 10
rows differing at four decimals, data seed 23, training seeds 0 to 9: 0
fits with the top 100 unchanged, data seed 23, training seeds 0 to 9: 10 of 10
fits with bit-identical raw scores, data seed 37, training seeds 0 to 9: 10 of 10
rows differing at four decimals, data seed 37, training seeds 0 to 9: 0
fits with the top 100 unchanged, data seed 37, training seeds 0 to 9: 10 of 10
fits compared, all data seeds and training seeds: 30
control, 3.4.1 with no forcing, rows differing at four decimals, data seed 11, training seed 0: 800
```

It does, to the last bit, in all 30 comparisons. With nothing forced, 800 scores differ. So that one setting accounts for the whole move, and for how far it goes: every score, and 33 visits on the list. The proof has one limit. Both sides of it used one-hot splits, so it says nothing about how the two releases make a partition split, and that will matter [when we try to go back](#try-the-way-back).

How would you find such a default without a suspect? The release notes and the [parameter reference](https://xgboost.readthedocs.io/en/stable/parameter.html) each give it a line, and no Python signature shows it. But a fitted model records every setting that it used, including the ones that you never set. Write them to a file after your usual fit, once on each release:

```python
import json
from pathlib import Path

import xgboost as xgb

# booster is your fitted model; from a scikit-learn one, take model.get_booster()
settings = json.loads(booster.save_config())
Path(f"settings-{xgb.__version__}.json").write_text(json.dumps(settings, indent=1, sort_keys=True))
```

Then compare the two files as you would any two versions of a text. For the company's model, `max_cat_to_onehot` is the only setting in both files whose value differs. A few entries are only in the newer file, and the version number has moved, as it should.

**Working rule:** Before you read a model's new results, compare its saved settings from both releases. Where a value differs, force the new one on the old release and see whether the difference goes away. Where none does, the cause is in the library's code, and [bisecting its releases](#find-the-first-release) is the way to find it.

## Try the way back {#try-the-way-back}

[One setting changed the list](#prove-the-default-did-it), so one setting should change it back. The [release notes](https://xgboost.readthedocs.io/en/stable/changes/v3.5.0.html) name it: `max_cat_to_onehot=4` restores the previous behaviour. We add it to the company's settings on 3.5.0, and compare the result with the old release.

Example `restore-the-old-way` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Try the way back: 3.5.0 with max_cat_to_onehot=4, beside 3.5.0's own default, each against 3.4.1.

The recipe changes fewer visits than the default does, and still doesn't return the old list or the old loss.
"""
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import overrun as o

setups = [("3.4.1", {}), ("3.5.0", {}), ("3.5.0", o.RECIPE)]
# The same pair with no L2 penalty: another model, fitted only to find what the recipe leaves different.
setups += [("3.4.1", {"reg_lambda": 0}), ("3.5.0", {"reg_lambda": 0, **o.RECIPE})]
runs = [o.run(release, data, 0, **settings) for data in o.DATA_SEEDS for release, settings in setups]
with tempfile.TemporaryDirectory() as root:
    answers = o.Models(Path(root)).fits(runs)

matches = 0
for i, data in enumerate(o.DATA_SEEDS):
    old, default, recipe, old_free, recipe_free = answers[5 * i:5 * i + 5]  # five setups for each data seed
    matches += o.identical(old_free, recipe_free)
    assert recipe.loss > default.loss  # on every set, the recipe fits worse than the new default
    where = f"data seed {data}, training seed 0:"
    print("loss, release 3.4.1,", where, f"{old.loss:.3f}")
    print("loss, release 3.5.0,", where, f"{default.loss:.3f}")
    print("loss, release 3.5.0 with the recipe,", where, f"{recipe.loss:.3f}")
    print("rows differing at four decimals, with the recipe,", where, o.differing_rows(old, recipe))
    print("visits changed, without the recipe,", where, o.changed(old, default))
    print("visits changed, with the recipe,", where, o.changed(old, recipe))
print("fits with bit-identical raw scores, recipe on 3.5.0 and reg_lambda 0 on both, training seed 0:",
      f"{matches} of {len(o.DATA_SEEDS)}")
```

Output:

```text
loss, release 3.4.1, data seed 11, training seed 0: 0.635
loss, release 3.5.0, data seed 11, training seed 0: 0.612
loss, release 3.5.0 with the recipe, data seed 11, training seed 0: 0.640
rows differing at four decimals, with the recipe, data seed 11, training seed 0: 799
visits changed, without the recipe, data seed 11, training seed 0: 33
visits changed, with the recipe, data seed 11, training seed 0: 24
loss, release 3.4.1, data seed 23, training seed 0: 0.634
loss, release 3.5.0, data seed 23, training seed 0: 0.603
loss, release 3.5.0 with the recipe, data seed 23, training seed 0: 0.636
rows differing at four decimals, with the recipe, data seed 23, training seed 0: 800
visits changed, without the recipe, data seed 23, training seed 0: 36
visits changed, with the recipe, data seed 23, training seed 0: 29
loss, release 3.4.1, data seed 37, training seed 0: 0.669
loss, release 3.5.0, data seed 37, training seed 0: 0.648
loss, release 3.5.0 with the recipe, data seed 37, training seed 0: 0.662
rows differing at four decimals, with the recipe, data seed 37, training seed 0: 799
visits changed, without the recipe, data seed 37, training seed 0: 38
visits changed, with the recipe, data seed 37, training seed 0: 29
fits with bit-identical raw scores, recipe on 3.5.0 and reg_lambda 0 on both, training seed 0: 3 of 3
```

The recipe brings the list closer, and doesn't bring it back. On the company's visits, 24 still change, where 33 did without it, and 799 of the 800 scores still differ. The other two sets go the same way:

| Set of visits | Visits changed, new default | Visits changed, recipe |
| --- | --- | --- |
| 11, the company's | 33 | 24 |
| 23 | 36 | 29 |
| 37 | 38 | 29 |

The loss on the same sets:

| Set of visits | Loss, 3.4.1 | Loss, 3.5.0 | Loss, 3.5.0 with the recipe |
| --- | --- | --- | --- |
| 11, the company's | 0.635 | 0.612 | 0.640 |
| 23 | 0.634 | 0.603 | 0.636 |
| 37 | 0.669 | 0.648 | 0.662 |

The setting does what it says. Both releases [compare the number of categories with it](https://github.com/dmlc/xgboost/blob/v3.5.0/src/common/categorical.h) in the same way, so the types of lift are divided into groups again. What has changed is how the groups are made. Before XGBoost divides the categories, it sorts them by a weight. [In 3.4.1](https://github.com/dmlc/xgboost/blob/v3.4.1/src/tree/split_evaluator.h) that weight includes the regularisation term, `reg_lambda`, and [in 3.5.0](https://github.com/dmlc/xgboost/blob/v3.5.0/src/tree/split_evaluator.h) it doesn't. Another order gives other groups. The release notes don't list that change.

A rerun can test this too. With `reg_lambda` at 0 on both releases there's no term to leave out, and with the recipe added, 3 of 3 fits match to the last bit. So the sort is all that the recipe leaves different. It isn't a way back either, because a model without regularisation isn't the company's model.

Is closer good enough? We'd say no. On all three sets the recipe's loss is higher than the new default's, so the company would give up what the release improved and still not have its old list. The setting also fixes only which kind of split is used, and not the code that makes the split, which is what changed here. Use the recipe when you need partition splits for a reason of your own, and then judge the result as a new model.

So 3.5.0 can't give the old list back. Before anyone misses it, there's a question that nobody has asked about it: how firm was it?

## Compare the move with a new seed's {#compare-with-a-new-seed}

The upgrade changed 33 of the 100 visits, and [the old list can't be had back](#try-the-way-back). Is 33 a lot? That depends on how far the list moves when nobody upgrades anything.

Something can move it. The company's settings train each tree on a random 80% of the visits and a random 80% of the columns, a usual guard against overfitting. A **training seed** is the number that starts the random choices made while a model is fitted, such as which part of the data each step uses. With the same data, settings, software and hardware, the same seed usually repeats the fit. Keep it, and the same release makes the same list every time. Change it, and you get another model that's as good a candidate as the first. The company's seed is 0, for no reason beyond that a seed has to be something. The data seed is a different thing. It fixes which visits are generated, so each of our three sets has its own, and we only ever compare lists from the same set.

Now stay on the old release, with the same visits and the same settings, and change the training seed from 0 to any other number. How many of the 100 visits change? Write down your guess, and then look.

Example `seed-noise` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · packaging 26.4 · python-dateutil 4.0.0 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Visits changed when only the training seed changes, on each release, beside the visits that the upgrade changes.

Compare "visits changed between releases" at training seed 0 with the two ranges printed above it.
"""
import statistics
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import overrun as o
from lib.figures import ACCENT, INK, new_figure, save

runs = [o.run(rel, d, t) for d in o.DATA_SEEDS for rel in o.RELEASES for t in o.TRAIN_SEEDS]
with tempfile.TemporaryDirectory() as root:
    answers = o.Models(Path(root)).fits(runs)
got = {(r.data, r.release, r.train): a for r, a in zip(runs, answers)}

for data in o.DATA_SEEDS:
    moves = {rel: [o.changed(got[data, rel, 0], got[data, rel, t]) for t in o.TRAIN_SEEDS[1:]] for rel in o.RELEASES}
    release_moves = [o.changed(got[data, "3.4.1", t], got[data, "3.5.0", t]) for t in o.TRAIN_SEEDS]
    for rel in o.RELEASES:
        print(f"visits changed from seed 0's list, release {rel}, data seed {data}, training seeds 1 to 9:",
              f"range {min(moves[rel])} to {max(moves[rel])}, mean {statistics.fmean(moves[rel]):.1f}")
        lists = [set(got[data, rel, t].top) for t in o.TRAIN_SEEDS]
        print(f"visits on all ten lists, release {rel}, data seed {data}:", len(set.intersection(*lists)))
        print(f"visits on at least one of the ten lists, release {rel}, data seed {data}:", len(set.union(*lists)))
    print(f"visits changed between releases, data seed {data}, training seed 0:", release_moves[0])
    print(f"visits changed between releases, data seed {data}, training seeds 0 to 9:",
          f"range {min(release_moves)} to {max(release_moves)}, mean {statistics.fmean(release_moves):.1f}")

# Figure, main data seed: one dot per training seed for each release, and the release change as a square.
main = o.MAIN_DATA_SEED
rows = {"3.5.0 against 3.4.1, seed 0": 0, "3.5.0 against its seed 0": 1, "3.4.1 against its seed 0": 2}
fig, ax = new_figure()
for rel, row in (("3.5.0", 1), ("3.4.1", 2)):
    for t in o.TRAIN_SEEDS[1:]:
        ax.scatter(o.changed(got[main, rel, 0], got[main, rel, t]), row + (t - 5) * 0.05, color=INK, s=28, zorder=3)
change = o.changed(got[main, "3.4.1", 0], got[main, "3.5.0", 0])
ax.scatter(change, rows["3.5.0 against 3.4.1, seed 0"], marker="s", color=ACCENT, s=46, zorder=3)
ax.annotate(f"{change} at seed 0", (change, 0), xytext=(change + 1.5, 0), va="center", color=ACCENT)
ax.set_yticks(list(rows.values()), labels=list(rows.keys()))
ax.set_ylim(-0.5, 2.5)
ax.set_xlim(20, 45)
ax.set_xlabel("visits changed, of 100 (data seed 11)")
ax.set_title("Square: the release change at seed 0.\nDot: one other training seed, same release.",
             fontsize=9, color=INK, loc="left")
save(fig, "seed-noise")
```

Output:

```text
visits changed from seed 0's list, release 3.4.1, data seed 11, training seeds 1 to 9: range 27 to 36, mean 30.9
visits on all ten lists, release 3.4.1, data seed 11: 27
visits on at least one of the ten lists, release 3.4.1, data seed 11: 203
visits changed from seed 0's list, release 3.5.0, data seed 11, training seeds 1 to 9: range 25 to 36, mean 32.8
visits on all ten lists, release 3.5.0, data seed 11: 29
visits on at least one of the ten lists, release 3.5.0, data seed 11: 213
visits changed between releases, data seed 11, training seed 0: 33
visits changed between releases, data seed 11, training seeds 0 to 9: range 28 to 36, mean 32.2
visits changed from seed 0's list, release 3.4.1, data seed 23, training seeds 1 to 9: range 31 to 39, mean 35.6
visits on all ten lists, release 3.4.1, data seed 23: 24
visits on at least one of the ten lists, release 3.4.1, data seed 23: 230
visits changed from seed 0's list, release 3.5.0, data seed 23, training seeds 1 to 9: range 31 to 42, mean 35.9
visits on all ten lists, release 3.5.0, data seed 23: 28
visits on at least one of the ten lists, release 3.5.0, data seed 23: 227
visits changed between releases, data seed 23, training seed 0: 36
visits changed between releases, data seed 23, training seeds 0 to 9: range 34 to 43, mean 37.5
visits changed from seed 0's list, release 3.4.1, data seed 37, training seeds 1 to 9: range 31 to 37, mean 33.9
visits on all ten lists, release 3.4.1, data seed 37: 22
visits on at least one of the ten lists, release 3.4.1, data seed 37: 211
visits changed from seed 0's list, release 3.5.0, data seed 37, training seeds 1 to 9: range 29 to 41, mean 35.0
visits on all ten lists, release 3.5.0, data seed 37: 22
visits on at least one of the ten lists, release 3.5.0, data seed 37: 211
visits changed between releases, data seed 37, training seed 0: 38
visits changed between releases, data seed 37, training seeds 0 to 9: range 27 to 46, mean 37.2
figure: figures/seed-noise.svg
```

About as many as the upgrade changed. The **seed spread** is the range of results that a model gives when only its training seed changes. Here the result is the number of visits changed from seed 0's list, over nine other seeds, and the table adds the mean.

| Set of visits | Upgrade, at seed 0 | New seed, 3.4.1 | New seed, 3.5.0 | Upgrade, at each of ten seeds |
| --- | --- | --- | --- | --- |
| 11, the company's | 33 | range 27 to 36, mean 30.9 | range 25 to 36, mean 32.8 | range 28 to 36, mean 32.2 |
| 23 | 36 | range 31 to 39, mean 35.6 | range 31 to 42, mean 35.9 | range 34 to 43, mean 37.5 |
| 37 | 38 | range 31 to 37, mean 33.9 | range 29 to 41, mean 35.0 | range 27 to 46, mean 37.2 |

On the first two sets, the upgrade's number is inside both releases' seed spreads. On the third, 38 is more than any new seed changed on the old release, and inside the spread on the new one. Over all ten seeds, the upgrade changes slightly more visits on average than a new seed does on two of the three sets. So "about as many as a new seed" is as much as these numbers support, and "the same" would be wrong.

Figure 7.1 draws the company's set. Each dot compares one new seed's list with seed 0's on the same release, and the square compares the two releases at seed 0. A move that no seed could make would put the square to the right of every dot. It's inside their range, on both releases.

*Figure 7.1. Visits changed on the company's set: a new training seed on each release, and the upgrade.*

![The upgrade's square lies within the range of the dots that new training seeds give on each release](https://rollingedition.ai/books/upgrading-python-dependencies/2027.01.3/figures/seed-noise.svg)

That changes what the alarm was about. On the old release, only 27 visits are on the lists of all ten seeds, and 203 are on at least one. The company never had the 100 riskiest visits. It had one draw out of many, and there was nothing exact to go back to.

None of this says that the upgrade did nothing. It changed how the model splits its categories, and [the forced fits prove it](#prove-the-default-did-it). The seeds don't take that back. They show how large the change is beside a choice that the company had been making all along, without knowing that it was one.

## Decide what the move means {#decide-what-the-move-means}

The company sends 100 second engineers either way. What it has to decide is which release makes the list, and how. For both, the measure that counts is how many visits on the list really overrun. Our visits are generated with that answer, so we can count it for every list. For your own, count it once the visits have happened.

Example `decisions-that-change` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""True overruns among each list's 100 visits, on each release, over ten training seeds and three data seeds.

The fair comparison is seed by seed: how often the new release's list catches more than the old one's.
"""
import statistics
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before xgboost loads
from lib import overrun as o

runs = [o.run(rel, d, t) for d in o.DATA_SEEDS for rel in o.RELEASES for t in o.TRAIN_SEEDS]
with tempfile.TemporaryDirectory() as root:
    answers = o.Models(Path(root)).fits(runs)
loss = {(r.data, r.release, r.train): a.loss for r, a in zip(runs, answers)}
caught = {(r.data, r.release, r.train): o.overruns(a) for r, a in zip(runs, answers)}

for data in o.DATA_SEEDS:
    lists = {rel: [caught[data, rel, t] for t in o.TRAIN_SEEDS] for rel in o.RELEASES}
    for rel in o.RELEASES:
        counts = lists[rel]
        print(f"overruns on the list, release {rel}, data seed {data}, training seeds 0 to 9:",
              f"range {min(counts)} to {max(counts)}, mean {statistics.fmean(counts):.1f}")
    old, new = lists["3.4.1"], lists["3.5.0"]
    print(f"difference of means, data seed {data}, 3.5.0 minus 3.4.1:",
          f"{statistics.fmean(new) - statistics.fmean(old):.1f}")
    assert max(old) >= min(new) and max(new) >= min(old)  # the two ranges overlap on every data seed
    gains = [b - a for a, b in zip(old, new)]  # one difference for each training seed, new minus old
    print(f"training seeds where 3.5.0 catches more, data seed {data}:", sum(gain > 0 for gain in gains))
    print(f"training seeds where 3.5.0 catches fewer, data seed {data}:", sum(gain < 0 for gain in gains))
    print(f"training seeds where 3.5.0 has the lower loss, data seed {data}:",
          sum(loss[data, "3.5.0", t] < loss[data, "3.4.1", t] for t in o.TRAIN_SEEDS))
```

Output:

```text
overruns on the list, release 3.4.1, data seed 11, training seeds 0 to 9: range 55 to 62, mean 59.4
overruns on the list, release 3.5.0, data seed 11, training seeds 0 to 9: range 57 to 65, mean 62.8
difference of means, data seed 11, 3.5.0 minus 3.4.1: 3.4
training seeds where 3.5.0 catches more, data seed 11: 8
training seeds where 3.5.0 catches fewer, data seed 11: 1
training seeds where 3.5.0 has the lower loss, data seed 11: 8
overruns on the list, release 3.4.1, data seed 23, training seeds 0 to 9: range 56 to 62, mean 59.2
overruns on the list, release 3.5.0, data seed 23, training seeds 0 to 9: range 57 to 68, mean 62.5
difference of means, data seed 23, 3.5.0 minus 3.4.1: 3.3
training seeds where 3.5.0 catches more, data seed 23: 8
training seeds where 3.5.0 catches fewer, data seed 23: 2
training seeds where 3.5.0 has the lower loss, data seed 23: 10
overruns on the list, release 3.4.1, data seed 37, training seeds 0 to 9: range 66 to 74, mean 70.7
overruns on the list, release 3.5.0, data seed 37, training seeds 0 to 9: range 68 to 76, mean 71.1
difference of means, data seed 37, 3.5.0 minus 3.4.1: 0.4
training seeds where 3.5.0 catches more, data seed 37: 5
training seeds where 3.5.0 catches fewer, data seed 37: 3
training seeds where 3.5.0 has the lower loss, data seed 37: 9
```

| Set of visits | Overruns on the list, 3.4.1 | Overruns on the list, 3.5.0 | Seeds where 3.5.0 catches more / fewer | Seeds where its loss is lower |
| --- | --- | --- | --- | --- |
| 11, the company's | range 55 to 62, mean 59.4 | range 57 to 65, mean 62.8 | 8 / 1 of 10 | 8 of 10 |
| 23 | range 56 to 62, mean 59.2 | range 57 to 68, mean 62.5 | 8 / 2 of 10 | 10 of 10 |
| 37 | range 66 to 74, mean 70.7 | range 68 to 76, mean 71.1 | 5 / 3 of 10 | 9 of 10 |

*Take the release.* With the same training seed on both sides, its list catches more overruns for most seeds on the first two sets, by 3.4 and 3.3 visits on average. On the third set the two are nearly even. Its loss is lower for most seeds on all three. That isn't proof that it's better: the two releases' ranges overlap on every set, and three invented sets can't settle it for real visits. But nothing here is a reason to stay, and staying wouldn't make the old list any less of a draw.

*Stop making the list from one fit.* Fixing the seed doesn't help. It makes the list repeat itself, and it's still one draw. Fit the model with several training seeds instead, average each visit's scores, and rank the visits by the average. To see what that buys, the next example makes two such lists on each release, from ten seeds each and with no seed in common.

Example `average-the-scores` (Python 3.13.16 · numpy 2.6.0 · packaging 26.4 · uv 0.14.0), passing in Edition 2027.01.3:

```python
"""Rank the visits by the average score of ten fits, and see how far that list moves with the seeds and the upgrade.

Each release gets two averaged lists that share no training seed. Compare "between its two averaged lists", which
only the seeds can cause, with "between releases".
"""
import tempfile
from pathlib import Path

import lib  # first: fixes the threads and seeds before numpy and xgboost load
import numpy as np
from lib import overrun as o

GROUPS = {"0 to 9": range(10), "10 to 19": range(10, 20)}  # two sets of training seeds with none in common
runs = [o.run(rel, d, t) for d in o.DATA_SEEDS for rel in o.RELEASES for t in range(20)]
with tempfile.TemporaryDirectory() as root:
    answers = o.Models(Path(root)).fits(runs)
got = {(r.data, r.release, r.train): a for r, a in zip(runs, answers)}


def averaged_list(data, release, seeds):
    """The 100 visits with the highest average score, as a set."""
    mean = np.mean([got[data, release, t].scores for t in seeds], axis=0)
    return set(np.argsort(-mean, kind="stable")[:100].tolist())  # stable: a tie goes to the lower visit number


for data in o.DATA_SEEDS:
    labels = got[data, "3.4.1", 0].labels  # 1 where the visit overran; the same for every fit on this data seed
    lists = {(rel, name): averaged_list(data, rel, seeds) for rel in o.RELEASES for name, seeds in GROUPS.items()}
    for rel in o.RELEASES:
        first, second = (lists[rel, name] for name in GROUPS)
        print(f"visits changed between its two averaged lists, release {rel}, data seed {data}:", len(first - second))
    print(f"visits changed between releases, averaged lists, data seed {data}, training seeds 0 to 9:",
          len(lists["3.4.1", "0 to 9"] - lists["3.5.0", "0 to 9"]))
    for (rel, name), visits in lists.items():
        print(f"overruns on the averaged list, release {rel}, data seed {data}, training seeds {name}:",
              int(labels[sorted(visits)].sum()))
```

Output:

```text
visits changed between its two averaged lists, release 3.4.1, data seed 11: 14
visits changed between its two averaged lists, release 3.5.0, data seed 11: 10
visits changed between releases, averaged lists, data seed 11, training seeds 0 to 9: 14
overruns on the averaged list, release 3.4.1, data seed 11, training seeds 0 to 9: 63
overruns on the averaged list, release 3.4.1, data seed 11, training seeds 10 to 19: 63
overruns on the averaged list, release 3.5.0, data seed 11, training seeds 0 to 9: 63
overruns on the averaged list, release 3.5.0, data seed 11, training seeds 10 to 19: 60
visits changed between its two averaged lists, release 3.4.1, data seed 23: 9
visits changed between its two averaged lists, release 3.5.0, data seed 23: 15
visits changed between releases, averaged lists, data seed 23, training seeds 0 to 9: 19
overruns on the averaged list, release 3.4.1, data seed 23, training seeds 0 to 9: 60
overruns on the averaged list, release 3.4.1, data seed 23, training seeds 10 to 19: 62
overruns on the averaged list, release 3.5.0, data seed 23, training seeds 0 to 9: 65
overruns on the averaged list, release 3.5.0, data seed 23, training seeds 10 to 19: 63
visits changed between its two averaged lists, release 3.4.1, data seed 37: 15
visits changed between its two averaged lists, release 3.5.0, data seed 37: 11
visits changed between releases, averaged lists, data seed 37, training seeds 0 to 9: 23
overruns on the averaged list, release 3.4.1, data seed 37, training seeds 0 to 9: 69
overruns on the averaged list, release 3.4.1, data seed 37, training seeds 10 to 19: 73
overruns on the averaged list, release 3.5.0, data seed 37, training seeds 0 to 9: 79
overruns on the averaged list, release 3.5.0, data seed 37, training seeds 10 to 19: 76
```

It buys a steadier list. Where a new seed changed about a third of a single fit's list, two averaged lists on the new release differ in 10 visits on the company's set, and in 15 and 11 on the others. Don't count on it to catch more. On the company's set those two lists hold 63 and 60 overruns, about what a single fit catches.

The price is ten fits in place of one. If one fit of yours takes hours, average three, and make two such lists to see how steady three are.

*Keep a baseline with a scale.* Store the averaged list, and beside it the number of visits by which two such lists differ on the same release. The next upgrade is read against that number. This one already shows why. Between averaged lists it changes 14, 19 and 23 visits on the three sets, and on the last two that's more than the seeds change on either release. With less chance in the way, the effect of the new default comes into view.

A baseline made from one seed has no such scale, and it goes wrong in two ways. If a rewrite of the script changes the seed, a third of the list changes and a library gets the blame. And if the seed is kept, a change can look small enough to be chance when it can't be: with the same visits and the same seed, a change always has some other cause. So the scale says how large a move is, and never where it came from or whether it's good. For those, force the setting that you suspect, and count the overruns. When an upgrade moves the list, someone looks at the changed visits with that scale beside them before the list is used, and [chapter 10](#write-the-gate) makes that a rule.

Once the upgrade is merged, the second engineers go to the top 100 of the averaged list on 3.5.0. The visits that left the old list don't each need a defence, because one fit put them there and another might not have. What the company has lost is the belief that there was one right list. What it has in return is a list that moves less, and a number that says how much of the next move is chance.
