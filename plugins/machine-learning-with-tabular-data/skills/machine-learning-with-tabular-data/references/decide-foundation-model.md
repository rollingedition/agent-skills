---
title: "Machine Learning with Tabular Data"
chapter: "Decide whether a foundation model is worth it"
chapter_id: decide-foundation-model
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/decide-foundation-model
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Decide whether a foundation model is worth it,” chapter 10 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/decide-foundation-model. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Decide whether a foundation model is worth it

By the end of this chapter you can decide whether a pretrained tabular model earns its place in the campaign's work. You check its licence first. Then you score it on the same calls as the logistic regression that the team already carries and as boosting, with intervals, and you read the result only as far as its calls and its context allow. The model needs no training, which is why it is tempting, and why the comparison has to be made with care. You need the within-month ROC AUC from [chapter 3](#forward-folds-by-month) and the logistic regression that [chapter 7's rule](#tune-what-goes-wrong) carried forward.

A foundation model arrives with a score from someone else's benchmark, and that score looks like an answer. The campaign team's questions are narrower. May the team use the model at all, under its licence? And on the team's own calls, does it rank them better than the logistic regression the team already carries? A benchmark score answers neither. It was measured on other tables, with other splits, and its licence is a separate page to read.

So this chapter takes one pretrained model, TabICLv2, through both questions. It reads the licence of that checkpoint and of the others named beside it. Then it runs the model on the campaign's calls and sets the predictions against the models the book has built, on the same calls.

## Learning from a context {#learning-from-a-context}

Every model in the earlier chapters learned from its training rows during a fit, and kept what it learned as weights or as splits. The foundation model in this chapter is not trained on the team's table. It reads labelled rows at the moment of prediction instead. **In-context learning** is a model doing a task from examples placed in its input, with no training on them. Its weights don't change, so it lasts only while the examples are in the input. Here the examples are labelled rows, called the context, and the task is to predict the label of other rows.

A **tabular foundation model** is a model pretrained on many tables, often synthetic ones, so that it can predict on a new table without being trained on it. It reads the new table's labelled rows as examples and predicts the others from them. Some are also fine-tuned on the team's table before they predict, and TabICLv2, as this chapter runs it, is not. TabICLv2 is one of these. The TabICL paper describes the prediction as a single forward pass with no parameter updates ([Qu and colleagues, 2025](https://arxiv.org/abs/2502.05564)). TabPFN, another model of this kind, is trained on synthetic tasks ([Hollmann and colleagues, 2025](https://www.nature.com/articles/s41586-024-08328-6)).

**Context size**, for a tabular foundation model, is the number of labelled rows given to the model with the rows it predicts. The model reads them at prediction time instead of being trained on them. So the context is part of what the team has to keep.

A nearest-neighbour rule is a hand-written way to see what predicting from a context means, and this chapter uses it as an analogy. For a new call, take the five labelled calls in the context that lie closest to it, and count how many of them subscribed. The share is the prediction. Nothing is fitted, so the context is the whole model. Written out by hand, the rule runs on 200 calls from the 2008 period, with three numeric columns standardised on the context, and its answers are set against scikit-learn's nearest-neighbour classifier.

Example `in-context-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Predict five calls from a 200-call context of 2008 calls, with nothing fitted, and check the answer against scikit-learn.

The context is the model: `knn_in_context` takes the five nearest context calls on three standardised numeric columns
and returns the share of them that subscribed. scikit-learn's KNeighborsClassifier, five neighbours, brute force, on the
same standardised columns, gives the same probabilities, so the largest difference prints as 0.000. Nothing is fitted.
"""
from lib import settings  # first: thread limits and warnings apply before numpy and scikit-learn load

import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

from lib import report
from lib.context import knn_in_context
from lib.data import TARGET, load_calls

COLUMNS = ["age", "campaign", "euribor3m"]
CONTEXT_CALLS, QUERY_CALLS = 200, 5

df = load_calls()
in_2008 = np.flatnonzero(df["call_month"].str.startswith("2008").to_numpy())
picked = np.random.default_rng(settings.SEED).choice(in_2008, size=CONTEXT_CALLS + QUERY_CALLS, replace=False)
context, query = np.sort(picked[:CONTEXT_CALLS]), np.sort(picked[CONTEXT_CALLS:])
x_context, y_context = df.iloc[context][COLUMNS].to_numpy(float), df[TARGET].to_numpy()[context]
x_query = df.iloc[query][COLUMNS].to_numpy(float)

by_hand = knn_in_context(x_context, y_context, x_query, k=5)
scaler = StandardScaler().fit(x_context)
library = KNeighborsClassifier(n_neighbors=5, weights="uniform", algorithm="brute")
library = library.fit(scaler.transform(x_context), y_context).predict_proba(scaler.transform(x_query))[:, 1]

report.show("context calls, 2008", report.count(CONTEXT_CALLS))
report.show("subscribed in the context", report.count(int(y_context.sum())))
report.show("query calls", report.count(QUERY_CALLS))
for number, probability in enumerate(by_hand, start=1):
    report.show(f"query call {number}, probability of subscribing", report.score(probability))
report.show("largest difference from scikit-learn's KNeighborsClassifier", report.score(np.abs(by_hand - library).max()))
```

Output:

```text
context calls, 2008: 200
subscribed in the context: 10
query calls: 5
query call 1, probability of subscribing: 0.200
query call 2, probability of subscribing: 0.200
query call 3, probability of subscribing: 0.000
query call 4, probability of subscribing: 0.000
query call 5, probability of subscribing: 0.000
largest difference from scikit-learn's KNeighborsClassifier: 0.000
```

Each answer is the share of subscribers among a call's five nearest neighbours, so it can take only six values. The first two query calls get 0.200, and the other three get 0.000. The largest difference from scikit-learn's KNeighborsClassifier is 0.000, so on these calls the hand-written rule and the library agree.

The rule is an analogy only. TabICLv2 does not count neighbours: a network that was pretrained before the team's table existed reads every context row and returns a probability in one pass. The count shows what a context can do, and it does not show how the network uses the context. In the comparison that follows, the model is TabICLv2 and the context is 3,000 rows, where the nearest-neighbour count uses 200.

## Licence first, and the checkpoints not run {#checkpoints-not-run}

The licence rules a checkpoint in or out before its score is read, so it comes first. This section reports each licence as its model card and licence file read on 13 December 2026. It is not legal advice, and a team that ships a model should have its own lawyers read the licence text.

The book runs a checkpoint only when its weights carry one of these licences: Apache-2.0, MIT, BSD, CC0, CC BY 4.0 or CDLA-Permissive-2.0. The pinned weights must also be fetched without credentials. Under that rule the book's checkpoint is TabICLv2, and the example reads its pin and the names of the checkpoints that are not run.

Example `checkpoint-licences` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Show the pinned TabICLv2 checkpoint, the recorded run's seconds and threads, and each named checkpoint not run.

The licence, revision and size come from `examples/models.toml`; the seconds, threads and CPU come from the recording's
manifest. Nothing is fitted here: these are the decisions the book made before any score was measured, and the licence
decides which checkpoint runs at all.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before the libraries load)

from lib import report
from lib.context import NAMED_CHECKPOINTS, TABICL_FILE, TABICL_REPO, pinned_model, recorded_manifest

entry = pinned_model(TABICL_REPO)
checkpoint = entry["files"][TABICL_FILE]
manifest = recorded_manifest()

report.show("pinned repository", TABICL_REPO)
report.show("licence", entry["licence"])
report.show("revision", entry["revision"])
report.show("checkpoint file", f"{TABICL_FILE}, {report.count(checkpoint['size'])} bytes")
report.show("recorded run: seconds", f"{manifest['seconds']:.1f}")
report.show("recorded run: threads", str(manifest["threads"]))
report.show("recorded run: context and query calls",
            f"{report.count(manifest['context_rows'])} and {report.count(manifest['query_rows'])}")
report.show("recorded run: CPU", manifest["cpu_model"])
# Same three facts again, with labels that have no colon, so the prose can bind each one to its line.
report.show("recording seconds", f"{manifest['seconds']:.1f}")
report.show("recording threads", str(manifest["threads"]))
report.show("recording CPU", manifest["cpu_model"])
for name in sorted(NAMED_CHECKPOINTS):
    item = NAMED_CHECKPOINTS[name]
    report.show(f"named, not run: {name}", f"{item['licence']} ({item['repo']}); {item['reason']}")
```

Output:

```text
pinned repository: jingang/TabICL
licence: bsd-3-clause
revision: 4dcd344ece2c00be9e831fdd35bed57b5ad83e19
checkpoint file: tabicl-classifier-v2-20260212.ckpt, 110,368,038 bytes
recorded run: seconds: 52.8
recorded run: threads: 2
recorded run: context and query calls: 3,000 and 1,000
recorded run: CPU: Intel(R) Xeon(R) Processor @ 2.10GHz
recording seconds: 52.8
recording threads: 2
recording CPU: Intel(R) Xeon(R) Processor @ 2.10GHz
named, not run: Mitra-v2: Apache-2.0 (autogluon/mitra-classifier-2); runs through AutoGluon 1.6.3, whose pins conflict with pandas 3 and scikit-learn 1.10, and its published recipe fine-tunes on a CUDA GPU
named, not run: TabPFN-2: Prior Labs License 1.1 (Prior-Labs/TabPFN-v2-clf, Prior-Labs/TabPFN-v2-reg); Apache-2.0 plus a paragraph requiring attribution on related websites and documentation; not on the book's list of licences; its package needs skrub below 0.11, against this book's 0.12.0
named, not run: TabPFN-2.5: TABPFN-2.5 Non-Commercial License (Prior-Labs/tabpfn_2_5); its licence grants non-commercial and non-production use only; not on the book's list of licences
named, not run: TabPFN-2.6: TABPFN-2.6 Non-Commercial License (Prior-Labs/tabpfn_2_6); its licence grants non-commercial and non-production use only, and its card says its outputs cannot be used for any commercial or production purpose; not on the book's list of licences
named, not run: TabPFN-3: TABPFN-3 Non-Commercial License (Prior-Labs/tabpfn_3); its licence grants non-commercial and non-production use only, and its card says its outputs cannot be used for any commercial or production purpose; not on the book's list of licences
named, not run: TabPFN-3.5: TABPFN-3.5 Non-Commercial License (Prior-Labs/tabpfn_3_5); its licence grants non-commercial and non-production use only; not on the book's list of licences
named, not run: TabPFN-3.5-Fast: TABPFN-3.5 Non-Commercial License (Prior-Labs/tabpfn_3_5); its checkpoint sits in the TabPFN-3.5 repository under the same licence, which grants non-commercial and non-production use only; not on the book's list of licences
```

The pinned checkpoint file is tabicl-classifier-v2-20260212.ckpt, 110,368,038 bytes, from the repository jingang/TabICL. As read on 13 December 2026, its licence is BSD 3-Clause, and the pin names one commit, so a later change to the model repository cannot change the weights the book loads. As read on 13 December 2026, the model card names that licence, and the licence file of the code repository is the same BSD 3-Clause licence.

Each checkpoint that the book names and does not run gets one more line, with its licence and the reason it is not run. The Prior Labs family is the largest group. As read on 13 December 2026, TabPFN-2.5, TabPFN-2.6, TabPFN-3 and TabPFN-3.5 each have their own non-commercial licence, named for the version, and each grants non-commercial and non-production use only. As read on 13 December 2026, the model cards of [TabPFN-2.6](https://huggingface.co/Prior-Labs/tabpfn_2_6) and [TabPFN-3](https://huggingface.co/Prior-Labs/tabpfn_3) say that their outputs cannot be used for any commercial or production purpose. TabPFN-3.5-Fast has no repository of its own: as read on 13 December 2026, its checkpoint sits in the TabPFN-3.5 repository under the same licence. As read on 13 December 2026, none of these licences is on the book's list.

As read on 13 December 2026, TabPFN-2 carries the Prior Labs License 1.1. As read on 13 December 2026, its licence file calls it a derivative of Apache 2.0 with one added paragraph, which requires anyone who makes the model available to show an attribution on related websites and documentation ([licence file](https://huggingface.co/Prior-Labs/TabPFN-v2-clf/raw/main/LICENSE.txt)). As read on 13 December 2026, the licence is not on the book's list, so the book does not run it. Its package also needs skrub under 0.11, and this book pins 0.12.0.

Mitra-v2 is the last named checkpoint. As read on 13 December 2026, its [model card](https://huggingface.co/autogluon/mitra-classifier-2) names Apache-2.0, which is on the book's list. It is still not run, for two reasons. Its runtime, AutoGluon, pins versions of pandas and scikit-learn that conflict with this book's 3.1.2 and 1.10.0. And its published recipe fine-tunes on a CUDA GPU, while the book's runs are on a CPU.

TabDPT is named and not run: its model card names Apache-2.0, read on Dec 13, 2026, and the book did not add its dependencies to the pinned environment. RealMLP and TabM, two deep tabular models, are also named and not run: the comparison in this chapter stops at the three models above.

None of these decisions judges a model's quality. Nothing was run for them, so the book says nothing about how well any of them would rank calls. TabICLv2 is the one checkpoint on the list that this chapter runs, and the rest of the chapter is about it.

## Against the logistic regression and boosting {#tabicl-against-boosting}

Once the licence allows the checkpoint, the score shows whether it earns its place. The score has to be measured on the campaign's calls, and against the models the team already has.

A context of 3,000 calls with 1,000 queries takes TabICLv2 longer than the book allows any example, on two threads and the CPU that the book runs on. So its predictions were recorded once, with the pinned checkpoint, and the example scores them live.

The recording ran for 52.8 seconds on 2 threads, on a CPU reported as Intel(R) Xeon(R) Processor @ 2.10GHz. It wrote one probability per query call, and its manifest records the sizes, the threads and the CPU, so the example can read them back.

The context is 3,000 development calls, drawn with a fixed seed. The queries are the first 1,000 later calls in file order, and they fall in July, August and September 2009. Every context call comes from the development period, and every query call comes after it, so the model sees nothing from the future of the calls it predicts. The boosting model is `make_hgb()` on native categories, as [chapter 6's library table](#four-libraries-same-folds) scores it, and the logistic regression is the carried model. Each is fitted on the same context calls, and each is fitted again on all development calls. TabICLv2 reads numbers only, so each category enters it as its whole-number code in the category list's sorted order, an order the categories do not have; the book has not tested another coding. The logistic regression takes the columns as chapter 5 built them, and boosting reads the category columns as categories. Every score is a within-month ROC AUC, computed inside each month and weighted by that month's calls.

Example `tabicl-same-rows` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Score TabICLv2's recorded predictions on the first 1,000 later calls, beside boosting and the logistic regression fitted
on the same 3,000 development calls and on all development calls.

TabICLv2's predictions were recorded by `recordings/tabicl-predictions.py`: the run takes about 53 seconds on 2 threads,
over this book's 45-second budget for an example, so the run was made once, on the machine named in the recording's
manifest, and this example reads the file. The example checks that the recorded rows are the calls it would score. Every
score is within each month of the later calls and averaged, with an interval; each paired difference shows whether the
two models rank the calls differently.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn load)

import numpy as np

from lib import report
from lib.context import CONTEXT_ROWS, QUERY_ROWS, context_positions, print_paired, print_within_month, recorded_predictions
from lib.data import CATEGORICAL, MONTH, NUMERIC, TARGET, development_mask, load_calls
from lib.linear import make_final_logistic
from lib.models import make_hgb
from lib.splits import later_rows

HONEST = list(NUMERIC) + list(CATEGORICAL)
CLAIM = "tabicl-same-rows"

df = load_calls()
dev = df[development_mask(df)]
context = df.iloc[context_positions(np.flatnonzero(development_mask(df)), CONTEXT_ROWS)]
query = later_rows(df, CLAIM).iloc[:QUERY_ROWS]
rows, tabicl = recorded_predictions()
assert np.array_equal(rows, query.index.to_numpy()), "the recorded rows are not the calls this example scores"
y, month = query[TARGET].to_numpy(), query[MONTH].to_numpy()

hgb_context = make_hgb().fit(context[HONEST], context[TARGET]).predict_proba(query[HONEST])[:, 1]
logistic_context = make_final_logistic().fit(context[HONEST], context[TARGET]).predict_proba(query[HONEST])[:, 1]
hgb_all = make_hgb().fit(dev[HONEST], dev[TARGET]).predict_proba(query[HONEST])[:, 1]
# The carried model: the best earlier model on development calls, named before any later call is scored, not chosen on them.
carried_all = make_final_logistic().fit(dev[HONEST], dev[TARGET]).predict_proba(query[HONEST])[:, 1]

report.show("context calls, development", report.count(len(context)))
report.show("development calls, all", report.count(len(dev)))
report.show("query calls, later", report.count(len(query)))
for name in sorted(set(month)):
    report.show(f"query calls, {name}", report.count(int((month == name).sum())))
print_within_month("TabICLv2 (recorded), context of 3,000, within-month ROC AUC", y, tabicl, month)
print_within_month("boosting make_hgb(), same context, within-month ROC AUC", y, hgb_context, month)
print_within_month("logistic regression, same context, within-month ROC AUC", y, logistic_context, month)
print_within_month("boosting make_hgb(), all development calls, within-month ROC AUC", y, hgb_all, month)
print_within_month("carried model (logistic regression), all development calls, within-month ROC AUC", y,
                   carried_all, month)
print_paired("difference, TabICLv2 minus boosting on the same context", y, tabicl, hgb_context, month)
print_paired("difference, TabICLv2 minus the logistic regression on the same context", y, tabicl, logistic_context,
             month)
print_paired("difference, carried model on all development calls minus TabICLv2", y, carried_all, tabicl, month)
```

Output:

```text
context calls, development: 3,000
development calls, all: 36,939
query calls, later: 1,000
query calls, 2009-07: 178
query calls, 2009-08: 770
query calls, 2009-09: 52
TabICLv2 (recorded), context of 3,000, within-month ROC AUC: 0.602 (95% interval 0.563 to 0.640; 1,000 calls)
boosting make_hgb(), same context, within-month ROC AUC: 0.526 (95% interval 0.489 to 0.568; 1,000 calls)
logistic regression, same context, within-month ROC AUC: 0.572 (95% interval 0.533 to 0.611; 1,000 calls)
boosting make_hgb(), all development calls, within-month ROC AUC: 0.583 (95% interval 0.542 to 0.621; 1,000 calls)
carried model (logistic regression), all development calls, within-month ROC AUC: 0.582 (95% interval 0.545 to 0.620; 1,000 calls)
difference, TabICLv2 minus boosting on the same context: 0.075 (95% interval 0.033 to 0.115)
verdict: established: the paired interval excludes 0
difference, TabICLv2 minus the logistic regression on the same context: 0.030 (95% interval -0.012 to 0.070)
verdict: tied: the paired interval includes 0
difference, carried model on all development calls minus TabICLv2: -0.019 (95% interval -0.056 to 0.020)
verdict: tied: the paired interval includes 0
```

On the same 3,000 calls, TabICLv2 ranks the query calls ahead of boosting, by an amount this data can show. Its within-month ROC AUC is 0.602 (95% interval 0.563 to 0.640; 1,000 calls), and boosting on the same context scores 0.526 (95% interval 0.489 to 0.568; 1,000 calls). The paired difference, TabICLv2 minus boosting, is 0.075 (95% interval 0.033 to 0.115), and it is established because the interval does not reach zero. Both models see the same rows, so this is the like-for-like comparison of the rows that each model sees. [Chapter 2](#compare-on-the-same-calls) defines the paired difference: each model is scored on the same resampled calls, and the interval is for their difference.

Against the logistic regression on the same context, the paired difference, TabICLv2 minus the logistic regression, is 0.030 (95% interval -0.012 to 0.070). The interval includes zero, so the two are tied: no difference that this data can show.

The carried logistic regression on all development calls scores 0.582 (95% interval 0.545 to 0.620; 1,000 calls). The paired difference, carried model minus TabICLv2, is -0.019 (95% interval -0.056 to 0.020), also tied. That last row is not like for like. The carried model sees every development call, and TabICLv2 sees a context of 3,000.

Boosting fitted on all development calls scores 0.583 (95% interval 0.542 to 0.621; 1,000 calls). The example prints no paired difference for it, so the chapter draws no verdict between it and TabICLv2.

Put together, the foundation model, with no fitting and a context of 3,000 calls, is not told apart from the logistic regression that the team already carries, and it is ahead of boosting on the same rows. Whether it is worth changing to turns on what it costs to run and on the context it needs, and the [handover](#hand-the-model-over) takes those up.

Two limits are our judgement, not measurements. The intervals resample the calls, as every interval in this book does, so they show how far the calls alone could move each score. They do not cover the context draw, which the example fixes with one seed, and we have not measured other draws. The claim stops at this table, these three months and this context size.

TabICLv2 also runs live, on the reader's own CPU, with a smaller context: 1,000 development calls from before June 2009, scored on the first 500 calls of June 2009.

Example `tabicl-live-small` (Python 3.13.16 · huggingface-hub 2.8.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · tabicl 2.2.1 · threadpoolctl 3.8.0 · torch 2.16.0+cpu), passing in Edition 2027.01.1:

```python
"""Run TabICLv2 live on 1,000 development calls and score the first 500 calls of June 2009, beside the two earlier models.

The checkpoint is read from the offline cache: the runtime sets the cache's folder and blocks the network, so nothing is
downloaded. June 2009 is a development month, so these numbers are this one month's and make no claim about later calls.
The paired differences show whether TabICLv2 ranks these calls differently from the two models on the same context.
"""
from lib import settings  # first: thread limits and warnings apply before numpy and scikit-learn load

import numpy as np
from tabicl import TabICLClassifier

from lib import report
from lib.context import LIVE_CONTEXT_ROWS, LIVE_QUERY_ROWS, context_positions, ordinal_frame, print_paired
from lib.context import print_within_month, tabicl_checkpoint
from lib.data import CATEGORICAL, MONTH, NUMERIC, TARGET, development_mask, load_calls
from lib.linear import make_final_logistic
from lib.models import make_hgb

HONEST = list(NUMERIC) + list(CATEGORICAL)

df = load_calls()
month = df[MONTH].to_numpy()
before_june = np.flatnonzero(development_mask(df) & (month < "2009-06"))
context_rows = context_positions(before_june, LIVE_CONTEXT_ROWS)
query_rows = np.flatnonzero(month == "2009-06")[:LIVE_QUERY_ROWS]
context, query = df.iloc[context_rows], df.iloc[query_rows]
y, query_month = query[TARGET].to_numpy(), month[query_rows]

settings.limit_torch()
frame = ordinal_frame(df)
model = TabICLClassifier(model_path=tabicl_checkpoint(), **settings.TABICL)
model.fit(frame.iloc[context_rows].to_numpy(), context[TARGET].to_numpy())
tabicl = model.predict_proba(frame.iloc[query_rows].to_numpy())[:, 1]
hgb = make_hgb().fit(context[HONEST], context[TARGET]).predict_proba(query[HONEST])[:, 1]
logistic = make_final_logistic().fit(context[HONEST], context[TARGET]).predict_proba(query[HONEST])[:, 1]

report.show("context calls, development before 2009-06", report.count(len(context)))
report.show("query calls, 2009-06", report.count(len(query)))
report.show("query calls subscribed", report.count(int(y.sum())))
print_within_month("TabICLv2 (live), within-month ROC AUC", y, tabicl, query_month)
print_within_month("boosting make_hgb(), same context, within-month ROC AUC", y, hgb, query_month)
print_within_month("logistic regression, same context, within-month ROC AUC", y, logistic, query_month)
print_paired("difference, TabICLv2 minus boosting on the same context", y, tabicl, hgb, query_month)
print_paired("difference, TabICLv2 minus the logistic regression on the same context", y, tabicl, logistic,
             query_month)
```

Output:

```text
context calls, development before 2009-06: 1,000
query calls, 2009-06: 500
query calls subscribed: 193
TabICLv2 (live), within-month ROC AUC: 0.609 (95% interval 0.556 to 0.661; 500 calls)
boosting make_hgb(), same context, within-month ROC AUC: 0.562 (95% interval 0.513 to 0.615; 500 calls)
logistic regression, same context, within-month ROC AUC: 0.608 (95% interval 0.559 to 0.659; 500 calls)
difference, TabICLv2 minus boosting on the same context: 0.047 (95% interval -0.010 to 0.099)
verdict: tied: the paired interval includes 0
difference, TabICLv2 minus the logistic regression on the same context: 0.001 (95% interval -0.031 to 0.030)
verdict: tied: the paired interval includes 0
```

June 2009 is a development month, not a later call, and a single month's within-month score is the plain ROC AUC. Of those calls, 193 subscribed. TabICLv2 scores 0.609 (95% interval 0.556 to 0.661; 500 calls) on them.

The logistic regression on the same context scores 0.608 (95% interval 0.559 to 0.659; 500 calls), and boosting scores 0.562 (95% interval 0.513 to 0.615; 500 calls). The paired differences are tied on both comparisons: TabICLv2 minus the logistic regression is 0.001 (95% interval -0.031 to 0.030), and TabICLv2 minus boosting is 0.047 (95% interval -0.010 to 0.099).

The live numbers are their own measurement. They are not set against the recorded ones, and they are not a check on them. On one machine, separate runs agreed to three decimals, and the book claims no more. It has not compared machines.

## When deep learning helps, as its authors report it {#when-deep-learning-helps}

A benchmark can say when a family of models helps, but only on the datasets it used. This section reports what two sets of authors say about their own benchmarks, and it does not turn those results into a result for this table.

TabArena ([Erickson and colleagues, 2025](https://arxiv.org/abs/2506.16791)) benchmarks tabular models on its own collection of datasets and keeps a public leaderboard. Its paper reports that gradient-boosted trees are still strong contenders on practical tabular datasets, that deep learning has caught up under larger time budgets with ensembling, and that foundation models excel on smaller datasets. Those are TabArena's results, on TabArena's datasets. The leaderboard's values change as entries are added, so the book quotes no rank.

The TabICLv2 authors report that, without any tuning, it surpasses RealTabPFN-2.5 on TabArena and on TALENT, where RealTabPFN-2.5 was tuned, ensembled and fine-tuned on real data. They also report that it scales to million-row tables on a GPU ([Qu and colleagues, 2026](https://arxiv.org/abs/2602.11139), version 2, which its page lists as published at ICML 2026). The GPU figure does not carry over to a CPU run, and the book runs no table of that size.

The campaign's development period has 36,939 calls. Whether that counts as a smaller dataset depends on a line that the benchmark draws for itself, and the book does not place the campaign on either side of it. The score the team can use is the one measured in [the comparison](#tabicl-against-boosting), on these calls.

**Working rule:** Read a benchmark's claim about a model family as a claim about that benchmark's datasets. Before the claim guides a choice on your own table, score the model on your own calls, with the same split and intervals the rest of this book uses. A benchmark like your table in size and kind can tell you which model to score first; it cannot tell you which to ship.

## Hand the model over {#hand-the-model-over}

The comparison settles what the team ships, because TabICLv2 does not beat the carried logistic regression by an established difference on the calls scored above. The handover is the carried logistic regression, fitted on all the development calls with no calibrator, which is the model that the comparison scored. The team uses it to rank each month's calls and to call from the top within that month's call budget, as [chapter 8](#a-call-budget-instead-of-a-threshold) sets out. Its probabilities set the order, and the team does not read them as subscription rates, because the base rate moves from month to month and a calibrator fitted on earlier months failed on the later calls. It is one pipeline, from the scaling and encoding of chapter 5 through to the probabilities, so the team scores each call with one object.

A foundation model would ask for more of the team. It would need its checkpoint, a context of labelled calls kept and sent with every prediction, and a CPU budget. The recorded run took 52.8 seconds on 2 threads for 1,000 query calls, the one size that the book timed. The carried logistic regression needs none of that at prediction time, and its weights can be read as odds ratios, as [chapter 5](#read-odds-ratios) showed.

The validation report that goes with the handover has three parts. The first is the forward folds from chapter 3 and chapter 5, each with its interval and its count of calls. The second is the later calls, which chapters 3, 7, 8, 9 and 10 score and never use to choose. On those calls, in [chapter 8](#base-rate-moves), a calibrator fitted on earlier months lowered the within-month score and moved the probabilities further from the rate that subscribed. The report states that result, so that no one reads the model's probabilities as rates. The third part says which months the numbers come from, so a reader can tell what they cover.

Watch two things each month. The first is the calibration of the new month, the mean prediction against the rate that subscribed. The second is the base rate, which chapter 8 showed can move a great deal between months. The book that owns how such checks run over time, *Monitoring Models in Production*, is not yet released, so it is named here and not linked.

A foundation model comes back onto the list only with three things in hand: a licence on the book's list, a context that the team has decided it may keep and send, and an established lead over the carried model on calls scored the same way. TabICLv2 meets the first, and the team has not decided the second. The third does not hold on these calls.

**Working rule:** Hand over the model that the comparison scored, with its validation report and the months that each number in the report comes from, and say how its scores are to be used: here, as an order within a call budget, not as rates. A tie with the team's current model on the same calls is not a reason to change it, because the model that the team already has is the one it can explain. Change it when a new model leads by an established difference on calls scored the same way, and its licence is on your list.

## What goes wrong, and the decisions made {#foundation-what-goes-wrong}

The failures in this chapter sit in three places: the licence, the context and the cost. A team that skips any of them gets a score it cannot use.

A licence can rule a model out before its score matters. The Prior Labs weights in the licence section are the example: a strong number on a benchmark does not make a non-commercial model usable in a product. Read the model card and the licence file in the repository before reading the score, because the two can disagree.

The 3,000-call context and the 1,000 query calls are one setting, and the book ran no larger one. A team that changes the context size changes the measurement, so it has to score the model again on its own calls.

The context is part of the model. It is labelled calls from the team's own history, and it goes with every prediction. So it falls under the same rules as the rest of the team's data, and the team must decide what it may send before it sends anything. The book leaves that decision to the team.

The book timed one size only. We expect a larger context or a longer list of queries to take longer, but the book measured neither. The examples fix both sizes in code, so every run uses the same ones.

The decisions made in this chapter are these:

- We run only checkpoints on the book's list of licences, and we name the others without running them.
- We hand over the carried logistic regression with no calibrator, to rank each month's calls within its call budget, because TabICLv2 is tied with it on the same calls and the logistic regression needs no context at prediction time.
- We score the larger-context comparison on recorded predictions, and we run the smaller context live. The two numbers are never set against each other.
- We state each licence as its page read on 13 December 2026, and we give no legal advice.

This chapter scored a pretrained model that needs no fitting, and found it tied with the logistic regression on the same calls and ahead of boosting on the same rows.

Chapter 1 asked whether a model trained on past calls could rank the next months well enough to change whom the team calls first. On the later calls, which no choice used, the carried model ranks within month at 0.666 (95% interval 0.650 to 0.683; 4,249 calls), against the score of a constant, which is one half by definition: a modest order, measured the way the team will use it.

So the team ships the logistic regression with no calibrator, ranks each month's calls with it, and calls from the top within that month's budget. It reads the probabilities as an order, not as rates, and each month it watches the base rate and the mean prediction against the rate that subscribed. What the team learned is narrow and worth keeping. A pretrained model's score is a claim about its benchmark, and it becomes a claim about the team's calls only after it is measured on them. Its licence comes before both. The decision stays open to a new licence or a new score on the team's own calls.
