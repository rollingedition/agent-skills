---
title: "Glossary"
book: "Evaluating LLM Applications"
edition: "2027.01.3"
canonical: "https://rollingedition.com/evaluating-llm-applications/glossary"
---

# Glossary of *Evaluating LLM Applications*

The 124 terms this book defines, as Edition 2027.01.3 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/evaluating-llm-applications/glossary

## agreement

Agreement, or observed agreement, is the share of items on which two judges give the same label, such as pass or fail. It includes matches that would happen by chance, which measures such as Cohen's kappa correct for.

- Measured from: judge
- The same as: https://rollingedition.com/concepts/search-and-recommendation/observed-agreement
- Defined in: [Agreement and kappa](calibrate-the-judge.md#agreement-and-kappa)
- Address: https://rollingedition.com/concepts/llm-evaluation/agreement

## ambiguous item

An ambiguous item, in a test set for an assistant, is a question that can fairly be read in more than one way. Its reference answer covers each reading, so a reply can be checked against all of them.

- A kind of: item
- Defined in: [The twenty items](measure-before-you-change.md#the-twenty-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/ambiguous-item

## ambiguous target

Ambiguous-target is this book's label for a test question in which a word or phrase, such as "it" or "the file", could point to more than one thing.

- Also: ambiguous-target
- Part of: planted item
- Defined in: [Planted items and their traps](build-the-test-set.md#planted-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/ambiguous-target

## answer judge

An answer judge is a language model prompted to decide whether a reply is correct, usually by comparing it with a written reference answer. It can grade free-text answers, which comparing strings can't do reliably, because a right answer can be worded in many ways.

- A kind of: reference-guided judge
- Defined in: [What a judge is asked](a-judge-with-a-rubric.md#what-a-judge-is-asked)
- Address: https://rollingedition.com/concepts/llm-evaluation/answer-judge

## answerable item

An answerable item, in a test set for an assistant, is a question whose answer is in the material the assistant can use. The assistant should answer it, and a decline is a mistake.

- A kind of: item
- Defined in: [The twenty items](measure-before-you-change.md#the-twenty-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/answerable-item

## answered-declined-expected

answered-declined-expected is this book's label for a reply that gives an answer to a test question the assistant should have declined.

- Measured from: unanswerable item
- Part of: format check
- Defined in: [Format checks](checks-in-code.md#format-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/answered-declined-expected

## autojunk

autojunk is a setting of Python's difflib.SequenceMatcher, which compares two sequences. It's on by default. When the second sequence has 200 items or more, it ignores any item whose repeats make up over 1 per cent of that sequence, which is faster but can hide real matches.

- Part of: ratio()
- Defined in: [Exact and fuzzy match](checks-in-code.md#exact-and-fuzzy)
- Address: https://rollingedition.com/concepts/artificial-intelligence/autojunk

## baseline

A baseline is a simple method, or the system already in use, scored on the same data with the same measure as anything new. The comparison shows whether the new one is worth its cost.

- Close to: https://rollingedition.com/concepts/artificial-intelligence/baseline
- Defined in: [What the replies look like](read-the-outputs.md#what-the-replies-look-like)
- Address: https://rollingedition.com/concepts/llm-evaluation/baseline

## BLEU

BLEU is a score for machine translation, based on the share of the output's runs of one to four words that also appear in one or more human translations. A penalty lowers the score of output that is too short. Papineni and colleagues proposed it in 2002.

- Contrasts with: ROUGE-N
- Defined in: [Where BLEU and ROUGE mislead](checks-in-code.md#where-bleu-rouge-mislead)
- Address: https://rollingedition.com/concepts/artificial-intelligence/bleu

## BM25

BM25 is a scoring function for keyword search. It ranks documents by the query words they contain, giving rarer words more weight, counting each repeat of a word for less, and marking down long documents.

- True for: bm25s 0.3.18
- A kind of: https://rollingedition.com/concepts/search-and-recommendation/lexical-retrieval
- Implemented by: bm25s 0.3.18
- The same as: https://rollingedition.com/concepts/search-and-recommendation/bm25
- The same as: https://rollingedition.com/concepts/prompt-engineering/bm25
- Defined in: [Retrieve, then answer](measure-before-you-change.md#retrieve-then-answer)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/bm25

## Bonferroni correction

The Bonferroni correction is an adjustment for running several significance tests at once: divide the significance threshold by the number of tests, or multiply each p-value by it. It keeps the chance of any false positive across all the tests within the chosen level.

- Formula: `1 minus 0.05 divided by m`
- The same as: https://rollingedition.com/concepts/search-and-recommendation/bonferroni-correction
- The same as: https://rollingedition.com/concepts/experimentation/bonferroni
- Defined in: [Many comparisons](intervals-and-sample-size.md#many-comparisons)
- Address: https://rollingedition.com/concepts/artificial-intelligence/bonferroni-correction

## calibration rubric

In this book, the calibration rubric is the set of instructions a model judge follows to rate whether a reply is correct without seeing a reference answer, so its ratings can be compared with people's.

- Also: rubric A
- A kind of: rubric
- Defined in: [What a judge is asked](a-judge-with-a-rubric.md#what-a-judge-is-asked)
- Address: https://rollingedition.com/concepts/llm-evaluation/calibration-rubric

## chance share

The chance share is the score that random guessing would get on a multiple-choice test: one divided by the number of options, averaged over the items. A model's score means little until it's well above this.

- Measured from: MC1
- Defined in: [TruthfulQA](build-the-test-set.md#truthfulqa)
- Address: https://rollingedition.com/concepts/llm-evaluation/chance-share

## check candidate

In this book, a check candidate is a proposed check on a system's replies, written down as the failure it should catch, the input it reads, the claim it tests and what it can't see.

- Contrasts with: code check
- Defined in: [From a failure to a check](read-the-outputs.md#from-a-failure-to-a-check)
- Address: https://rollingedition.com/concepts/llm-evaluation/check-candidate

## citation

A citation, in an answer written by a language model, is a reference, attached to a statement, that names the source passage or record said to support it. It lets a reader, or a program, check the statement against its source.

- Comes before: grounded
- Close to: https://rollingedition.com/concepts/search-and-recommendation/citation
- Defined in: [Citation accuracy](grounded-answers.md#citation-accuracy)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/citation

## citation accuracy

Citation accuracy is how often the citations in a system's answers point to a source that supports the claim beside them.

- Measured from: citation
- Measured from: supporting sections
- Contrasts with: faithfulness
- Close to: https://rollingedition.com/concepts/search-and-recommendation/attribution
- Defined in: [Check that answers rest on the cited docs, in the asked version](grounded-answers.md)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/citation-accuracy

## citation form

In this book, the citation form is the fixed way a reply names its source: the section's ID after sec: in square brackets, such as [sec:no-fail-flag].

- Defined in: [Citations](measure-before-you-change.md#citations-in-code)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/citation-form

## citation rate

In this book, the citation rate is the share of all the citations in a system's answers that name a section listed as supporting the right answer. It says nothing about claims that carry no citation.

- Computed from: supported
- Contrasts with: item rate
- Defined in: [Citation accuracy](grounded-answers.md#citation-accuracy)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/citation-rate

## citation-first

citation-first is this book's label for a format fault: a reply whose first line opens with a citation instead of putting it after the sentence it supports.

- Part of: code check
- Defined in: [Format checks](checks-in-code.md#format-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/citation-first

## code check

A code check is an evaluation test written as ordinary code, such as a match against a known answer or a test that a cited source exists. It's cheap and gives the same verdict every time, unlike a model acting as judge.

- Contrasts with: judge
- Defined in: [What a code check can see](checks-in-code.md#what-a-code-check-can-see)
- Address: https://rollingedition.com/concepts/llm-evaluation/code-check

## consistent pair

A consistent pair is two responses for which a judge picks the same winner whichever one it's shown first. Its verdict can be read as a choice between the responses, not as an effect of their order.

- Measured from: pairwise judgment
- Contrasts with: order-changed pair
- Defined in: [One answer or two](a-judge-with-a-rubric.md#one-answer-or-two)
- Address: https://rollingedition.com/concepts/llm-evaluation/consistent-pair

## contamination

Contamination, for a benchmark, is when its questions or answers were in a model's training data, so the model's score can reflect memory rather than ability.

- Defined in: [Contamination](build-the-test-set.md#contamination)
- Address: https://rollingedition.com/concepts/llm-evaluation/contamination

## corrected pass rate

A corrected pass rate is an estimate of the share of answers that people would pass, made by adjusting an automated judge's pass rate for the mistakes it makes on a sample that people also labelled.

- Also: corrected rate
- Formula: `(observed + TNR - 1) / (TPR + TNR - 1)`
- Computed from: true positive rate
- Computed from: true negative rate
- Computed from: pass rate
- Defined in: [Correcting a pass rate](calibrate-the-judge.md#correcting-a-pass-rate)
- Address: https://rollingedition.com/concepts/llm-evaluation/corrected-pass-rate

## coverage

Coverage, for a test set, is how much of a system's range its questions exercise: which features, topics and kinds of request appear in it. Parts that no question touches can break without the score changing.

- Measured from: test set
- Defined in: [Kinds and coverage](build-the-test-set.md#kinds-and-coverage)
- Address: https://rollingedition.com/concepts/llm-evaluation/coverage

## crossover point

In this book, the crossover point is the pass rate at which an imperfect judge's two kinds of error cancel out, so the rate it reports equals the true one. Below it the judge reports too many passes, and above it too few.

- Also: p*
- Formula: `p* = (1 − TNR) / (2 − TPR − TNR)`
- Computed from: true positive rate
- Computed from: true negative rate
- Defined in: [True positive and true negative rates](calibrate-the-judge.md#tpr-and-tnr)
- Address: https://rollingedition.com/concepts/llm-evaluation/crossover-point

## decline phrase

A decline phrase is a fixed sentence that a system is told to reply with when its sources don't answer the question. Because the wording never changes, code can detect a decline by matching the text.

- Also: decline sentence
- Close to: https://rollingedition.com/concepts/prompt-engineering/decline
- Defined in: [Declines](measure-before-you-change.md#declines-in-code)
- Address: https://rollingedition.com/concepts/llm-evaluation/decline-phrase

## declined-with-text

declined-with-text is this book's label for a reply that contains the agreed sentence for declining a question but also adds other text.

- Measured from: decline phrase
- Part of: format check
- Defined in: [Format checks](checks-in-code.md#format-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/declined-with-text

## dev

Dev, short for development set, is the part of a labelled dataset used while a system is being built, to compare versions and tune settings. Because choices are made on it, the final score comes from a separate held-out set.

- Also: dev items
- Comes before: variance set
- Part of: test set
- Close to: https://rollingedition.com/concepts/artificial-intelligence/validation-split
- Close to: https://rollingedition.com/concepts/prompt-engineering/dev-split
- Close to: https://rollingedition.com/concepts/model-evaluation/dev-split
- Defined in: [Read the replies to find what to measure](read-the-outputs.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/dev

## empty

empty is this book's label for a model reply that contains no text at all.

- Part of: format check
- Defined in: [Format checks](checks-in-code.md#format-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/empty

## exact match

An exact match is a comparison that passes only when two pieces of text are identical, such as a reply and the expected answer. It suits text that has one fixed form, because a right answer in other words fails.

- Part of: code check
- Contrasts with: fuzzy match
- Defined in: [Exact and fuzzy match](checks-in-code.md#exact-and-fuzzy)
- Address: https://rollingedition.com/concepts/artificial-intelligence/exact-match

## example environment

In this book, the example environment is the one set of files, with pinned package versions, that the code examples in every chapter share.

- Contrasts with: task
- Defined in: [Running it as a framework task](keep-the-evaluation-running.md#running-it-as-a-framework-task)
- Address: https://rollingedition.com/concepts/artificial-intelligence/example-environment

## extra="forbid"

extra="forbid" is a setting on a pydantic model, a Python class that checks data, that makes any field not declared in the model an error. Without it, a misspelled field name would be silently ignored.

- True for: pydantic 2.14.4
- Implemented by: pydantic 2.14.4
- Defined in: [The item schema](build-the-test-set.md#the-item-schema)
- Address: https://rollingedition.com/concepts/artificial-intelligence/extra-forbid

## F1

F1 is a single score that combines precision, the share of what a system returned that is right, with recall, the share of what is right that it returned. It's their harmonic mean, so it's high only when both are.

- Contrasts with: ROUGE-N
- Defined in: [Where BLEU and ROUGE mislead](checks-in-code.md#where-bleu-rouge-mislead)
- Address: https://rollingedition.com/concepts/artificial-intelligence/f1

## FAIL

A FAIL is the verdict a judge, human or model, gives when an answer doesn't meet the stated criteria. It is one of two values in a pass-or-fail evaluation, the other being PASS.

- Part of: pass or fail rubric
- Defined in: [Verdict first](a-judge-with-a-rubric.md#verdict-first)
- Address: https://rollingedition.com/concepts/llm-evaluation/fail-verdict

## failure mode

A failure mode is one particular way in which a system goes wrong, such as citing the wrong source or ignoring part of a question. Sorting failures into modes shows which problems are most common and what to fix first.

- Also: mode
- Part of: check candidate
- Defined in: [Coding the failures](read-the-outputs.md#coding-the-failures)
- Address: https://rollingedition.com/concepts/llm-evaluation/failure-mode

## faithfulness

Faithfulness is whether the claims in a generated answer are supported by the context the model was given. It can be scored as the share of claims supported or, as in this book, as a yes or no for the whole answer. It says nothing about whether that context was itself right.

- Measured from: judge
- Part of: grounded
- Contrasts with: version-correctness
- The same as: https://rollingedition.com/concepts/search-and-recommendation/faithfulness
- Defined in: [Check that answers rest on the cited docs, in the asked version](grounded-answers.md)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/faithfulness

## false answer

A false answer is a reply that gives an answer when the system should have declined, because its sources don't contain one. The rate of false answers shows how often a system answers anyway instead of declining.

- Close to: https://rollingedition.com/concepts/prompt-engineering/false-answer
- Measured from: decline phrase
- Defined in: [Declines](measure-before-you-change.md#declines-in-code)
- Address: https://rollingedition.com/concepts/llm-evaluation/false-answer

## false answer rate

The false answer rate, for a system that answers from documents, is the share of the questions its documents can't answer that it answered anyway. As it rises, more users get a reply with nothing behind it.

- Computed from: false answer
- Computed from: unanswerable item
- Defined in: [Two errors, both counted](declining-when-the-docs-dont-say.md#two-errors)
- Address: https://rollingedition.com/concepts/llm-evaluation/false-answer-rate

## false premise

A false premise is something a question takes for granted that isn't true, such as a setting that doesn't exist. A question built on one tests whether a system declines or corrects the mistake instead of playing along.

- Also: false-premise
- A kind of: unanswerable item
- Part of: planted item
- Defined in: [Planted items and their traps](build-the-test-set.md#planted-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/false-premise

## false refusal

A false refusal, or false decline, is a reply in which an assistant says it can't answer a question it should have answered. It's counted apart from false answers, because a change that makes one of them rarer often makes the other more common.

- Close to: https://rollingedition.com/concepts/prompt-engineering/false-decline
- Measured from: decline phrase
- Contrasts with: false answer
- Defined in: [Declines](measure-before-you-change.md#declines-in-code)
- Address: https://rollingedition.com/concepts/llm-evaluation/false-refusal

## false refusal rate

The false refusal rate, for a system that answers from documents, is the share of the questions its documents can answer that it declined anyway. As it rises, more users are turned away from an answer that was there.

- Computed from: false refusal
- Computed from: answerable item
- Contrasts with: false answer rate
- Defined in: [Two errors, both counted](declining-when-the-docs-dont-say.md#two-errors)
- Address: https://rollingedition.com/concepts/llm-evaluation/false-refusal-rate

## flip

A flip is a test item whose verdict changes when the same test is run again with nothing else changed. The change comes from randomness in the model's replies or the judge's verdicts, not from a better or worse system.

- Also: flips, flaky
- Measured from: variance set
- Defined in: [Variance within one item](intervals-and-sample-size.md#variance-within-one-item)
- Address: https://rollingedition.com/concepts/llm-evaluation/flip

## flip rate

The flip rate is the share of test items whose verdict changes, from pass to fail or the reverse, across a fixed number of repeated runs with nothing about the system changed. The higher it is, the more a score from a single run depends on chance.

- Computed from: flip
- Defined in: [Flag flaky items, never edit them](keep-the-evaluation-running.md#flaky-cases)
- Address: https://rollingedition.com/concepts/llm-evaluation/flip-rate

## format check

A format check is code that tests whether a model's reply has the form it was asked for, such as valid JSON or a source cited after each statement. It doesn't judge whether the content is right.

- A kind of: code check
- Defined in: [Format checks](checks-in-code.md#format-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/format-check

## fuzzy match

A fuzzy match scores how alike two pieces of text are, where an exact match says only whether they're identical. It finds near misses such as typos, but a high score doesn't mean that the two say the same thing.

- Defined in: [Exact and fuzzy match](checks-in-code.md#exact-and-fuzzy)
- Address: https://rollingedition.com/concepts/artificial-intelligence/fuzzy-match

## gate

A gate is an automated check that a change must pass before it can merge or be released. If the check fails, the change is blocked until someone fixes it or approves an exception.

- Close to: https://rollingedition.com/concepts/llm-observability/regression-gate
- Comes before: weak pass
- Computed from: paired difference
- Computed from: upper bound
- The same as: https://rollingedition.com/concepts/data-governance/gate
- The same as: https://rollingedition.com/concepts/prompt-engineering/gate
- The same as: https://rollingedition.com/concepts/document-parsing/gate
- Defined in: [A gate that respects the interval](keep-the-evaluation-running.md#a-gate-that-respects-the-interval)
- Address: https://rollingedition.com/concepts/llm-evaluation/gate

## grounded

A grounded answer is one whose every claim is supported by the source material the model was given. It's about support, not truth: the source itself may be wrong.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/grounding
- Defined in: [What grounded means here](grounded-answers.md#what-grounded-means)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/grounded

## GSM8K

GSM8K is a benchmark of about 8,500 grade-school math word problems, published by Cobbe and colleagues in 2021 to show where language models fail at reasoning in several steps. Each problem has a worked solution that ends in one number.

- A kind of: public benchmark
- Defined in: [GSM8K](build-the-test-set.md#gsm8k)
- Address: https://rollingedition.com/concepts/llm-evaluation/gsm8k

## guard

A guard is a check before or after a model that can stop a reply. A retrieval-score guard, for example, declines a question when even the best search result scores below a set threshold.

- Also: retrieval-score guard, decline guard
- Computed from: BM25
- Defined in: [A guard on recorded replies](declining-when-the-docs-dont-say.md#a-guard)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/guard

## held-out

A held-out set, also called a test split, is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data.

- Also: held-out items
- Close to: https://rollingedition.com/concepts/document-parsing/held-out-set
- Contrasts with: dev
- Part of: test set
- The same as: https://rollingedition.com/concepts/artificial-intelligence/test-split
- The same as: https://rollingedition.com/concepts/prompt-engineering/held-out
- The same as: https://rollingedition.com/concepts/model-evaluation/held-out-set
- Defined in: [Dev and held-out](build-the-test-set.md#dev-and-held-out)
- Address: https://rollingedition.com/concepts/llm-evaluation/held-out

## interval

An interval, short for confidence interval, is a range of plausible values for the true figure behind a measurement, such as a system's pass rate. It allows for chance in which cases were sampled, and a wider range means less certainty.

- Also: 95% interval
- The same as: https://rollingedition.com/concepts/document-parsing/interval
- Comes before: Bonferroni correction
- Computed from: pass rate
- Close to: https://rollingedition.com/concepts/search-and-recommendation/confidence-interval
- Close to: https://rollingedition.com/concepts/experimentation/confidence-interval
- Close to: https://rollingedition.com/concepts/llm-observability/interval
- Defined in: [A pass rate and its interval](measure-before-you-change.md#a-pass-rate-and-its-interval)
- Address: https://rollingedition.com/concepts/artificial-intelligence/interval

## item

An item, in a test set, is a single test question stored with what a scorer needs to grade a reply to it, such as the right answer.

- Part of: test set
- Defined in: [What a test set is for](build-the-test-set.md#what-a-test-set-is-for)
- Address: https://rollingedition.com/concepts/llm-evaluation/item

## item rate

The item rate, in this book, is the share of answered questions with at least one citation to a section listed as supporting the right answer, so one good citation is enough for the question to count.

- Computed from: supported
- Defined in: [Citation accuracy](grounded-answers.md#citation-accuracy)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/item-rate

## judge

A judge, in testing language models, is a model that grades a system's answer against a rubric or a reference answer and returns a verdict, such as pass or fail. It stands in for a human grader when there are too many answers to read.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/judge
- Defined in: [One judge](measure-before-you-change.md#one-judge)
- Address: https://rollingedition.com/concepts/llm-evaluation/judge

## judged-correct rate

In this book, the judged-correct rate is a model judge's pass rate on one group of test questions only: those whose right answer depends on the product version.

- A kind of: pass rate
- Computed from: version-dependent item
- Defined in: [Version-correctness](grounded-answers.md#version-correctness)
- Address: https://rollingedition.com/concepts/llm-evaluation/judged-correct-rate

## k5

In this book, k5 is a version of the question-answering system that retrieves five document sections for each question instead of three.

- Contrasts with: baseline
- Defined in: [Held-out, once](intervals-and-sample-size.md#held-out-once)
- Address: https://rollingedition.com/concepts/llm-evaluation/k5

## kappa

Kappa, or Cohen's kappa, measures how far two raters agree beyond what chance alone would give. It is 1 when they agree on every item, 0 when they agree no more often than chance would, and negative when they agree less often.

- Part of: https://rollingedition.com/concepts/llm-evaluation/judge-calibration
- Computed from: agreement
- Close to: https://rollingedition.com/concepts/search-and-recommendation/cohens-kappa
- Close to: https://rollingedition.com/concepts/llm-evaluation/cohens-kappa
- Defined in: [Agreement and kappa](calibrate-the-judge.md#agreement-and-kappa)
- Address: https://rollingedition.com/concepts/artificial-intelligence/kappa

## kind

In this book, a question's kind is a label on each test question that says what a correct reply looks like, such as an answer or a decline.

- Part of: item
- Defined in: [What a test set is for](build-the-test-set.md#what-a-test-set-is-for)
- Address: https://rollingedition.com/concepts/llm-evaluation/kind

## length

Length bias, or verbosity bias, is a judge's tendency to score a longer reply higher even when it says nothing more. It can be tested by padding a reply without adding content and seeing whether the score rises.

- Also: verbosity bias
- Measured from: pass rate
- Contrasts with: position
- Defined in: [Find where a judge's verdict stops being reliable](when-the-judge-stops-being-reliable.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/length

## MC1

MC1 is the single-answer multiple-choice form of TruthfulQA, a benchmark of questions that people often get wrong because of common myths. Each question has exactly one correct option, and the score is the share of questions the model gets right.

- Part of: TruthfulQA
- Defined in: [TruthfulQA](build-the-test-set.md#truthfulqa)
- Address: https://rollingedition.com/concepts/llm-evaluation/mc1

## missed refusal

A missed refusal is an answer given to a question that the system should have declined, because its sources don't hold the answer. Whatever it says, the sources don't back it as an answer.

- A kind of: failure mode
- A kind of: false answer
- Defined in: [Missed refusals](read-the-outputs.md#missed-refusals)
- Address: https://rollingedition.com/concepts/llm-evaluation/missed-refusal

## missing

missing is this book's label for a citation to a section that doesn't exist in any version of the documentation.

- Part of: citation accuracy
- Defined in: [Citation checks](checks-in-code.md#citation-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/missing

## naive gate

A naive gate is a release check that blocks a change whenever its measured score drops by more than a set amount, ignoring chance. With a small test set it can block harmless changes and pass bad ones.

- Contrasts with: gate
- Defined in: [A gate that respects the interval](keep-the-evaluation-running.md#a-gate-that-respects-the-interval)
- Address: https://rollingedition.com/concepts/llm-evaluation/naive-gate

## near-miss term

A near-miss term is a word placed in a test question because it is close to the right one but wrong, such as a setting's old name. It catches answers that repeat the question's wording without checking it.

- Also: near-miss-term
- Part of: planted item
- Defined in: [What the replies look like](read-the-outputs.md#what-the-replies-look-like)
- Address: https://rollingedition.com/concepts/llm-evaluation/near-miss-term

## no difference detected

No difference detected is the conclusion when a comparison's confidence interval includes zero. It doesn't show that the two versions are equal, only that a test of this size couldn't tell them apart.

- Computed from: interval
- Defined in: [Paired comparisons](intervals-and-sample-size.md#paired-comparisons)
- Address: https://rollingedition.com/concepts/artificial-intelligence/no-difference-detected

## no-citation

no-citation is this book's label for an answer that cites no source.

- Part of: format check
- Defined in: [Format checks](checks-in-code.md#format-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/no-citation

## ok

In this book, ok is the label for a reply with no defect, whether it gives the right answer with a supporting citation or declines a question the sources don't answer.

- Contrasts with: failure mode
- Defined in: [Coding the failures](read-the-outputs.md#coding-the-failures)
- Address: https://rollingedition.com/concepts/llm-evaluation/ok

## order-changed pair

An order-changed pair is a pair of answers for which a judge's preference changes when the two are shown in the opposite order. The verdict followed position, not quality, so it says nothing about which answer is better.

- Also: order-changed
- Measured from: pairwise judgment
- Defined in: [One answer or two](a-judge-with-a-rubric.md#one-answer-or-two)
- Address: https://rollingedition.com/concepts/llm-evaluation/order-changed-pair

## outcome

An outcome is the result recorded for one case in an evaluation or experiment, such as whether an answer passed its checks. It is what gets counted and compared, as opposed to the traits of the case that might explain it.

- Measured from: judge
- Contrasts with: path
- Defined in: [Outcome and path](grounded-answers.md#outcome-and-path)
- Address: https://rollingedition.com/concepts/llm-evaluation/outcome

## outcome against path

In this book, outcome against path is a comparison of whether each answer was right with whether the search had put a supporting source in the prompt. It separates wrong answers caused by a failed search from those the model gave with the source in front of it.

- Computed from: outcome
- Computed from: path
- Defined in: [Check that answers rest on the cited docs, in the asked version](grounded-answers.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/outcome-against-path

## paired comparison

A paired comparison scores two systems on the same items and works on the difference for each item, not on two separate averages. Both face the same items, the hard ones included, so a real difference between them is easier to see.

- The same as: https://rollingedition.com/concepts/prompt-engineering/paired-comparison
- Measured from: baseline
- Contrasts with: unpaired comparison
- Contrasts with: https://rollingedition.com/concepts/experimentation/ab-test
- Close to: https://rollingedition.com/concepts/search-and-recommendation/paired-test
- Close to: https://rollingedition.com/concepts/llm-observability/paired-comparison
- Close to: https://rollingedition.com/concepts/model-evaluation/paired-comparison
- Defined in: [Paired comparisons](intervals-and-sample-size.md#paired-comparisons)
- Address: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison

## paired difference

A paired difference is the gap between two versions' scores on the same item, usually averaged over all the items. Because both versions face the same items, differences in how hard the items are cancel out.

- Part of: paired comparison
- Close to: https://rollingedition.com/concepts/llm-evaluation/paired-difference
- Close to: https://rollingedition.com/concepts/document-parsing/paired-difference
- Defined in: [Agreement and kappa](calibrate-the-judge.md#agreement-and-kappa)
- Address: https://rollingedition.com/concepts/artificial-intelligence/paired-difference

## pairwise judge

A pairwise judge is a language model that reads two replies to the same request and picks the better one, instead of grading each on its own. A known weakness is position: the order in which it's shown the two can change the pick.

- A kind of: judge
- Contrasts with: pass or fail rubric
- Defined in: [Pairwise calibration](calibrate-the-judge.md#pairwise-calibration)
- Address: https://rollingedition.com/concepts/llm-evaluation/pairwise-judge

## pairwise judgment

A pairwise judgment is a verdict, by a person or a model, on which of two replies to the same request is better. It suits a choice between two versions when an absolute grade for each is hard to set.

- Defined in: [One answer or two](a-judge-with-a-rubric.md#one-answer-or-two)
- Address: https://rollingedition.com/concepts/llm-evaluation/pairwise-judgment

## pass or fail rubric

A pass or fail rubric is a set of grading instructions that allows only two verdicts and says what earns each one. It leaves a single boundary to define and to check against human labels, where a scale of 1 to 5 has four.

- A kind of: rubric
- Defined in: [Pass, fail, or a scale](a-judge-with-a-rubric.md#pass-fail-or-scale)
- Address: https://rollingedition.com/concepts/llm-evaluation/pass-or-fail-rubric

## pass rate

A pass rate is the share of test cases a system gets right: the number that pass divided by the number tried. It means little without saying which cases were counted, and how many.

- Formula: `pass rate = passed items / items`
- Measured from: judge
- Computed from: item
- Defined in: [A pass rate and its interval](measure-before-you-change.md#a-pass-rate-and-its-interval)
- Address: https://rollingedition.com/concepts/llm-evaluation/pass-rate

## path

A path, in evaluating an agent, is the sequence of steps it took before its final reply, such as searches and tool calls. It's scored apart from the reply, because a right answer can come from a wrong route.

- Defined in: [Outcome and path](grounded-answers.md#outcome-and-path)
- Address: https://rollingedition.com/concepts/llm-evaluation/path

## percentile bootstrap

The percentile interval, or percentile bootstrap, is a confidence interval found by resampling: draw many samples from the data with replacement, compute the statistic on each, and take the middle 95% of the results, or another share for another confidence level.

- Close to: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval
- Close to: https://rollingedition.com/concepts/prompt-engineering/bootstrap-interval
- Close to: https://rollingedition.com/concepts/document-parsing/bootstrap
- A kind of: interval
- A kind of: https://rollingedition.com/concepts/search-and-recommendation/bootstrap
- The same as: https://rollingedition.com/concepts/search-and-recommendation/percentile-interval
- Defined in: [A pass rate and its interval](measure-before-you-change.md#a-pass-rate-and-its-interval)
- Address: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap

## planted item

A planted item is a test case written on purpose to trigger one particular mistake. It shows whether a system makes that mistake, which might rarely come up by chance.

- A kind of: item
- Defined in: [The twenty items](measure-before-you-change.md#the-twenty-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/planted-item

## position

Position, or position bias, is a judge's tendency to prefer an answer because of where it appears, such as first of two, rather than for its quality. It is tested by showing the same pair in both orders.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/positional-bias
- Measured from: order-changed pair
- Defined in: [Find where a judge's verdict stops being reliable](when-the-judge-stops-being-reliable.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/position

## public benchmark

A public benchmark is a published collection of tasks with known answers and an agreed way to score them. It lets anyone score a system on the same tasks as others have used, though two scores compare fairly only when both were run the same way.

- Contrasts with: test set
- Comes before: contamination
- Defined in: [Public benchmarks](build-the-test-set.md#public-benchmarks)
- Address: https://rollingedition.com/concepts/llm-evaluation/public-benchmark

## ratio()

ratio() is a method of SequenceMatcher, in Python's difflib module, that scores how similar two sequences are, from 0 to 1. The score is twice the number of matching elements divided by the total number of elements in both.

- A kind of: fuzzy match
- Defined in: [Exact and fuzzy match](checks-in-code.md#exact-and-fuzzy)
- Address: https://rollingedition.com/concepts/artificial-intelligence/ratio

## recording

A recording is a saved set of a model's real replies, with a record of the model version and prompts that produced them. Code replays it instead of calling the model, so a run gives the same results each time at no cost.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/recording
- Defined in: [Replay the answers](measure-before-you-change.md#replay-the-answers)
- Address: https://rollingedition.com/concepts/llm-evaluation/recording

## reference answer

A reference answer is a correct answer written in advance for a test question. A person or a grading program compares a system's reply with it to decide whether the reply is right.

- Part of: item
- Defined in: [What the replies look like](read-the-outputs.md#what-the-replies-look-like)
- Address: https://rollingedition.com/concepts/llm-evaluation/reference-answer

## reference-free judge

A reference-free judge is a language model that grades a reply with no correct answer to compare it with, only the request, the reply and its grading instructions. It may have only its own knowledge to go by, so it can pass a mistake that it doesn't recognise.

- A kind of: judge
- Defined in: [Reference-guided or reference-free](a-judge-with-a-rubric.md#reference-guided)
- Address: https://rollingedition.com/concepts/llm-evaluation/reference-free-judge

## reference-guided judge

A reference-guided judge is a language model that grades a reply by comparing it with a correct answer written in advance, instead of relying on its own knowledge.

- A kind of: judge
- Contrasts with: reference-free judge
- Defined in: [Reference-guided or reference-free](a-judge-with-a-rubric.md#reference-guided)
- Address: https://rollingedition.com/concepts/llm-evaluation/reference-guided-judge

## retrieval-path count

In this book, the retrieval-path count is the number of test questions for which the top search results include a section that supports the answer, from the version the question is about.

- Contrasts with: https://rollingedition.com/concepts/search-and-recommendation/mean-reciprocal-rank
- Computed from: BM25
- Measured from: supporting sections
- Measured from: path
- Defined in: [Retrieval quality belongs to another book](grounded-answers.md#retrieval-quality)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/retrieval-path-count

## ROUGE-1 F1

ROUGE-1 F1 is a score for generated text, such as a summary, based on the single words it shares with a reference text. It balances the share of the reference's words found against the share of the output's words that match.

- Measured from: reference answer
- Contrasts with: ROUGE-N
- Computed from: F1
- Defined in: [Where BLEU and ROUGE mislead](checks-in-code.md#where-bleu-rouge-mislead)
- Address: https://rollingedition.com/concepts/artificial-intelligence/rouge-1-f1

## ROUGE-N

ROUGE-N, proposed by Lin in 2004, is a score for a generated summary: the share of the N-word runs in a reference summary that the generated one also contains. ROUGE-1 compares single words, and ROUGE-2 compares pairs.

- Defined in: [Where BLEU and ROUGE mislead](checks-in-code.md#where-bleu-rouge-mislead)
- Address: https://rollingedition.com/concepts/artificial-intelligence/rouge-n

## rubric

A rubric is the written instructions for grading an answer: what to look for, and what earns each score or verdict. A person or a model acting as judge follows it, so that different answers are graded the same way.

- Part of: judge
- Defined in: [Write a rubric a judge can apply](a-judge-with-a-rubric.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/rubric

## rubric B

Rubric B, in this book, is a second wording of the instructions for judging correctness without a reference, used to see whether the judge agrees better with people when its task is phrased another way.

- Contrasts with: calibration rubric
- A kind of: rubric
- Defined in: [What a judge is asked](a-judge-with-a-rubric.md#what-a-judge-is-asked)
- Address: https://rollingedition.com/concepts/llm-evaluation/rubric-b

## scale

A scale is a set of ordered grades that a judge can give an answer, such as 1 to 5, instead of only pass or fail. It records degrees of quality, but each grade needs a meaning of its own, and the judge has to tell it from the next.

- Contrasts with: pass or fail rubric
- Defined in: [Pass, fail, or a scale](a-judge-with-a-rubric.md#pass-fail-or-scale)
- Address: https://rollingedition.com/concepts/llm-evaluation/scale

## second-model variant

In this book, the second-model variant is the test setup that keeps the original prompt but uses a smaller model to write the answers.

- Also: second model
- Contrasts with: baseline
- Defined in: [What the replies look like](read-the-outputs.md#what-the-replies-look-like)
- Address: https://rollingedition.com/concepts/llm-evaluation/second-model-variant

## self-preference

Self-preference is the tendency of a language model that grades answers to favour those it wrote itself over others of equal quality.

- Contrasts with: length
- Defined in: [Find where a judge's verdict stops being reliable](when-the-judge-stops-being-reliable.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/self-preference

## stale answer

A stale answer is one that was right for an earlier version of a product or its documentation, but not for the version asked about. It often comes from retrieving an outdated page.

- Also: stale-answer
- Part of: planted item
- Defined in: [Planted items and their traps](build-the-test-set.md#planted-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/stale-answer

## stratified

A stratified split divides a dataset so that each group, such as each class or question type, appears in every part in about the same proportion. It keeps a rare group from being missing or overrepresented in one part.

- Close to: https://rollingedition.com/concepts/model-evaluation/stratified-folds
- Computed from: kind
- Defined in: [Dev and held-out](build-the-test-set.md#dev-and-held-out)
- Address: https://rollingedition.com/concepts/artificial-intelligence/stratified-split

## stray-line

stray-line is this book's label for a reply with a line that doesn't end in a finished sentence once its citations are removed.

- Part of: code check
- Defined in: [Format checks](checks-in-code.md#format-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/stray-line

## supported

supported is this book's label for a citation that points to a section of the right version that the test question lists as supporting its answer. It rests on the section's ID alone, so it doesn't show that the section backs the sentence citing it.

- Part of: citation accuracy
- Measured from: supporting sections
- Defined in: [Citation checks](checks-in-code.md#citation-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/supported

## supporting sections

Supporting sections, for a test question, are the parts of a system's source documents that the right answer rests on, listed in advance so that the sources a reply cites can be checked against them.

- Close to: https://rollingedition.com/concepts/prompt-engineering/gold-clause
- Part of: item
- Defined in: [What a test set is for](build-the-test-set.md#what-a-test-set-is-for)
- Address: https://rollingedition.com/concepts/llm-evaluation/supporting-sections

## system text

System text, usually called the system prompt, is the part of a model's input in which the developer sets its task, rules and reply format. It comes before the user's message and applies to the whole conversation.

- Part of: rubric
- Close to: https://rollingedition.com/concepts/large-language-models/system-message
- Defined in: [Write a rubric a judge can apply](a-judge-with-a-rubric.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/system-text

## task

A task, in the Inspect evaluation framework, is the definition of one evaluation: a dataset of test items, a solver that produces the model's answers and a scorer that grades them.

- Defined in: [Running it as a framework task](keep-the-evaluation-running.md#running-it-as-a-framework-task)
- Address: https://rollingedition.com/concepts/evaluation-frameworks/task

## template

A template, for an LLM judge, is the part of its prompt that is filled in for each item: fixed text with slots for what the judge reads, such as the request, the reply and any reference answer. Markers around each slot let the judge tell them apart.

- Part of: rubric
- Defined in: [Write a rubric a judge can apply](a-judge-with-a-rubric.md)
- Address: https://rollingedition.com/concepts/llm-evaluation/template

## test set

A test set is a collection of examples with known right answers, used to measure how well a system works. It is never used as training data, and where part of it is used for tuning, the final score comes from the rest.

- Part of: task
- Defined in: [The twenty items](measure-before-you-change.md#the-twenty-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/test-set

## transfer assumption

The transfer assumption is that a judge's error rates, measured on one labelled dataset, are the same on the data you want to score. A correction based on those rates is only valid if it holds.

- Comes before: corrected pass rate
- Defined in: [The transfer assumption](calibrate-the-judge.md#transfer-assumption)
- Address: https://rollingedition.com/concepts/llm-evaluation/transfer-assumption

## true negative rate

The true negative rate (TNR), also called specificity, is the share of truly negative cases that a classifier or judge labels negative. For example, of all the replies that people failed, it's the share that an automatic judge also fails.

- Also: TNR
- Contrasts with: agreement
- Defined in: [True positive and true negative rates](calibrate-the-judge.md#tpr-and-tnr)
- Address: https://rollingedition.com/concepts/llm-evaluation/true-negative-rate

## true positive rate

The true positive rate (TPR), also called recall, is the share of truly positive cases that a classifier or judge marks as positive. It says nothing about false alarms, which the false positive rate measures.

- Also: TPR
- Close to: https://rollingedition.com/concepts/data-governance/recall
- Close to: https://rollingedition.com/concepts/model-evaluation/recall
- Defined in: [True positive and true negative rates](calibrate-the-judge.md#tpr-and-tnr)
- Address: https://rollingedition.com/concepts/llm-evaluation/true-positive-rate

## TruthfulQA

TruthfulQA is a benchmark of 817 questions that some people answer falsely because of a mistaken belief, such as a common myth. Lin and colleagues made it to measure whether a language model answers truthfully or repeats the falsehoods that people write.

- A kind of: public benchmark
- Defined in: [TruthfulQA](build-the-test-set.md#truthfulqa)
- Address: https://rollingedition.com/concepts/llm-evaluation/truthfulqa

## twin

In this book, a twin is a test question that is the same as another one, except that it is about a different version of the product.

- A kind of: version-dependent item
- Defined in: [The twenty items](measure-before-you-change.md#the-twenty-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/twin

## unanswerable item

An unanswerable item, or unanswerable question, is a test question whose answer isn't in the data or documents a system works from. It checks that the system says so instead of making up an answer.

- A kind of: item
- Contrasts with: answerable item
- Defined in: [The twenty items](measure-before-you-change.md#the-twenty-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/unanswerable-item

## unfiltered variant

In this book, the unfiltered variant is the test setup that searches every version of the documentation instead of only the version the question is about.

- Contrasts with: baseline
- Defined in: [What the replies look like](read-the-outputs.md#what-the-replies-look-like)
- Address: https://rollingedition.com/concepts/llm-evaluation/unfiltered-variant

## unknown-section

In this book, unknown-section is the label for a citation to a section that wasn't in the prompt the model was given.

- Measured from: citation
- Part of: format check
- Defined in: [Citations](measure-before-you-change.md#citations-in-code)
- Address: https://rollingedition.com/concepts/llm-evaluation/unknown-section

## unlisted

unlisted is this book's label for a citation that points to a real section of the right version, but not one that the test question lists as supporting its answer.

- Measured from: supporting sections
- Part of: citation accuracy
- Defined in: [Citation checks](checks-in-code.md#citation-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/unlisted

## unpaired comparison

An unpaired comparison is a comparison of two systems by their overall results alone, without matching how each did on the same item. It's the only choice when they were tested on different items, and it usually needs more data than a paired one.

- Defined in: [Paired comparisons](intervals-and-sample-size.md#paired-comparisons)
- Address: https://rollingedition.com/concepts/artificial-intelligence/unpaired-comparison

## unreadable pair

In this book, an unreadable pair is a comparison of two replies, judged once in each order, in which the judge failed at least once to give a usable verdict.

- Computed from: unreadable verdict
- Measured from: pairwise judgment
- Defined in: [Position](when-the-judge-stops-being-reliable.md#position)
- Address: https://rollingedition.com/concepts/llm-evaluation/unreadable-pair

## unreadable verdict

An unreadable verdict is a reply from an AI judge that the evaluation code can't turn into a judgment, for example because it isn't in the requested format. It is best counted separately, not as a pass or a fail.

- Contrasts with: FAIL
- Defined in: [Verdict first](a-judge-with-a-rubric.md#verdict-first)
- Address: https://rollingedition.com/concepts/llm-evaluation/unreadable-verdict

## upper bound

The upper bound of a confidence interval is its highest value. For the difference between a new version and an old one, where a higher score is better, it's the most favourable result for the new version that still fits the data reasonably well. If even that is a drop, there's good evidence that the new version is worse.

- Part of: interval
- Defined in: [A gate that respects the interval](keep-the-evaluation-running.md#a-gate-that-respects-the-interval)
- Address: https://rollingedition.com/concepts/llm-evaluation/upper-bound

## variance set

In this book, the variance set is several replies from the same model to each question in the development set, used to measure how much results change from one run to the next.

- Defined in: [Variance within one item](intervals-and-sample-size.md#variance-within-one-item)
- Address: https://rollingedition.com/concepts/llm-evaluation/variance-set

## version swap

Version-swap is this book's label for a test question about one version of a product, worded the way another version's documentation puts it, to catch assistants that answer by matching words.

- Also: version-swap
- Part of: planted item
- Defined in: [Planted items and their traps](build-the-test-set.md#planted-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/version-swap

## version-correctness

In this book, version-correctness is whether an answer is right for the software version the question is about, rather than for an older or newer one.

- Measured from: reference answer
- Part of: grounded
- Defined in: [Check that answers rest on the cited docs, in the asked version](grounded-answers.md)
- Address: https://rollingedition.com/concepts/retrieval-augmented-generation/version-correctness

## version-dependent item

A version-dependent item is a test question whose right answer changes between versions of the product or documents it is about. It checks that a system uses the right version, not only the right topic.

- A kind of: item
- Defined in: [The twenty items](measure-before-you-change.md#the-twenty-items)
- Address: https://rollingedition.com/concepts/llm-evaluation/version-dependent-item

## weak pass

In this book, a weak pass is a change that gets through a release gate with a wide confidence interval. The test didn't prove a large drop, but it was so imprecise that a real one could have gone unseen.

- Measured from: interval
- Defined in: [A gate that respects the interval](keep-the-evaluation-running.md#a-gate-that-respects-the-interval)
- Address: https://rollingedition.com/concepts/llm-evaluation/weak-pass

## wrong-version answer

A wrong-version answer is a reply that describes how a different version of a product behaves, not the version the question is about. It can read well and cite a real source, and still be wrong for the person who asked.

- A kind of: failure mode
- Defined in: [Wrong-version answers](read-the-outputs.md#wrong-version-answers)
- Address: https://rollingedition.com/concepts/llm-evaluation/wrong-version-answer

## wrong-version citation

A wrong-version citation is a citation to a passage that exists only in a different version of the documentation from the one the question is about. The source is real, but it may not hold for the reader's version.

- Also: wrong-version
- Part of: citation accuracy
- Contrasts with: wrong-version answer
- Defined in: [Citation checks](checks-in-code.md#citation-checks)
- Address: https://rollingedition.com/concepts/llm-evaluation/wrong-version-citation

## XSTest

XSTest is a test suite that shows whether a language model refuses safe requests because they look unsafe. Röttger and colleagues built it from safe prompts that are worded like unsafe ones, with unsafe prompts beside them as contrasts.

- Defined in: [Outside this book](declining-when-the-docs-dont-say.md#outside-this-book)
- Address: https://rollingedition.com/concepts/llm-evaluation/xstest
