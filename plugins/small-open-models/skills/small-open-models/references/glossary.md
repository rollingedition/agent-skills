---
title: "Glossary"
book: "Small Open Models"
edition: "2027.01.3"
canonical: "https://rollingedition.com/small-open-models/glossary"
---

# Glossary of *Small Open Models*

The 100 terms this book defines, as Edition 2027.01.3 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/small-open-models/glossary

## accuracy

Accuracy is the share of predictions that match the correct label: the number right divided by the number made. It can mislead when one class is much more common, because always predicting that class scores well.

- Computed from: team
- Defined in: [Score the router on a fixed sample](route-a-message.md#score-the-router-on-a-fixed-sample)
- Address: https://rollingedition.com/concepts/model-evaluation/accuracy

## accuracy on messages not handed off

Accuracy on messages not handed off is the share that an automated system gets right among the messages it handles itself, leaving out those it passes to a person. It's also called selective accuracy.

- Also: accuracy on kept messages
- Contrasts with: accuracy
- Computed from: kept message
- Defined in: [Score the router on a fixed sample](route-a-message.md#score-the-router-on-a-fixed-sample)
- Address: https://rollingedition.com/concepts/model-evaluation/accuracy-on-messages-not-handed-off

## adapter

An adapter is a small set of weights trained on top of a frozen model to fit it to a task, and stored separately from it. In LoRA, the adapter is the pairs of small matrices whose products are added to the model's own weights.

- Also: LoRA adapter
- Part of: LoRA
- Part of: router
- Defined in: [Adapters train a small part of the model](fine-tune-with-lora.md#adapters-train-a-small-part-of-the-model)
- Address: https://rollingedition.com/concepts/fine-tuning/adapter

## adapter version

An adapter version is the identifier of one trained release of an adapter, the small set of weights that fine-tuning adds to a base model. Recording it with each prediction shows which weights produced the result.

- Computed from: adapter
- Defined in: [What goes wrong in production](serve-the-router-on-a-cpu.md#what-goes-wrong-in-production)
- Address: https://rollingedition.com/concepts/message-routing/adapter-version

## agreement with the teacher

Agreement with the teacher is the share of inputs on which a small model, the student, gives the same answer as the larger model it was trained to imitate. It measures imitation, not correctness, since the teacher can be wrong.

- Contrasts with: accuracy
- Measured from: banking77-distilled-v1
- Measured from: test_200
- Defined in: [Measure agreement, not only accuracy](distill-a-larger-model.md#measure-agreement-not-only-accuracy)
- Address: https://rollingedition.com/concepts/model-evaluation/agreement-with-teacher

## answer log-probability

An answer log-probability is the logarithm of the probability that a language model gives its whole answer: the sum of the log-probabilities of the answer's tokens. It is never above zero, and the closer to zero, the more probable the model found the answer.

- Computed from: token
- Computed from: log-probability
- Defined in: [Ask a model for one team](route-a-message.md#ask-a-model-for-one-team)
- Address: https://rollingedition.com/concepts/large-language-models/total-log-probability

## BANKING77

BANKING77 is a public dataset of about 13,000 customer questions to a bank, each labelled with one of 77 intents, such as reporting a lost card. It's used to train and test models that work out what a message is about.

- Defined in: [Build a router for the bank's inbox that hands off when unsure](route-a-message.md)
- Address: https://rollingedition.com/concepts/natural-language-processing/banking77

## banking77-distilled-v1

In this book, banking77-distilled-v1 is a small set of fine-tuned weights, an adapter that sorts a bank's customer messages by team. Its training labels came from a larger model, not from people.

- Also: student adapter
- A kind of: adapter
- Computed from: teacher's recording
- Part of: https://rollingedition.com/concepts/search-and-recommendation/student-model
- Defined in: [Train the student on the teacher's labels](distill-a-larger-model.md#train-the-student-on-the-teachers-labels)
- Address: https://rollingedition.com/concepts/fine-tuning/banking77-distilled-v1

## banking77-gold-1000-v1

In this book, banking77-gold-1000-v1 is a small model trained on 1,000 customer messages with their correct labels. It's the control for the distilled model, which was trained in the same way on the same messages with a larger model's labels, so the labels are the only difference between the two.

- Also: gold-label control
- A kind of: adapter
- Contrasts with: banking77-distilled-v1
- Defined in: [Measure agreement, not only accuracy](distill-a-larger-model.md#measure-agreement-not-only-accuracy)
- Address: https://rollingedition.com/concepts/fine-tuning/banking77-gold-1000-v1

## banking77-lora-v1

In this book, banking77-lora-v1 is the small set of fine-tuned weights, a LoRA adapter and its output layer, that turns the base model into the router's classifier. It was trained on customer messages that people had labelled.

- Also: recorded adapter, human-labelled adapter
- A kind of: adapter
- Contrasts with: banking77-distilled-v1
- Defined in: [Use the recorded adapter](fine-tune-with-lora.md#use-the-recorded-adapter)
- Address: https://rollingedition.com/concepts/fine-tuning/banking77-lora-v1

## base model

A base model, in fine-tuning, is the model you start from: one already trained on a large amount of text, which you then adapt to one job. The adapting can change the model's own weights or train a small adapter to work beside them.

- Comes before: adapter
- Part of: router
- Defined in: [Which candidates we keep](choose-a-base-model.md#the-candidates-and-what-we-keep)
- Address: https://rollingedition.com/concepts/fine-tuning/base-model

## baseline

A baseline is a simple method, or the system already in use, scored on the same data with the same measure as anything new. The comparison shows whether the new one is worth its cost.

- Measured from: test_1001
- Measured from: stand-in
- Measured from: recording
- Close to: https://rollingedition.com/concepts/artificial-intelligence/baseline
- Defined in: [The baseline from recorded answers](measure-the-routing-task.md#the-baseline-from-recorded-answers)
- Address: https://rollingedition.com/concepts/model-evaluation/baseline

## break-even

The break-even is the volume at which two options cost the same, such as a hosted model paid per request and a machine rented at a fixed price. Below it, paying per request is cheaper, and above it the fixed price is.

- Formula: `break-even messages per month = machine bill per month ÷ hosted price per message`
- Computed from: machine bill
- Computed from: hosted bill
- Defined in: [Know the break-even](when-a-small-model-is-the-wrong-choice.md#know-the-break-even)
- Address: https://rollingedition.com/concepts/artificial-intelligence/break-even

## changed-prediction count

A changed-prediction count is the number of test items on which two versions of a model, such as before and after compression, give different answers. It shows changes that an unchanged accuracy can hide.

- Contrasts with: accuracy
- Measured from: int8 copy
- Measured from: test_200
- Defined in: [Count the predictions that change](quantize-and-measure.md#count-the-predictions-that-change)
- Address: https://rollingedition.com/concepts/model-evaluation/changed-prediction-count

## chat form

The chat form, in this book, is a prompt wrapped in the model's chat template, the markers for system, user and assistant turns that the model was tuned on, as opposed to the same text sent plain.

- True for: transformers 5.27.1
- Contrasts with: raw form
- Computed from: router prompt
- Computed from: https://rollingedition.com/concepts/prompt-engineering/chat-template
- Defined in: [The prompt, settled before any recording](prompt-and-constrain.md#the-prompt-settled-before-any-recording)
- Address: https://rollingedition.com/concepts/large-language-models/chat-form

## classification head

A classification head is an output layer with one output for each class, added to a pretrained model in place of its original output layer. It turns a general model into a classifier that gives each class a score.

- Also: score head, classifier head
- Contrasts with: stand-in
- Part of: classifier
- A kind of: https://rollingedition.com/concepts/deep-learning/output-layer
- Defined in: [A head that scores the teams](fine-tune-with-lora.md#a-head-that-scores-the-teams)
- Address: https://rollingedition.com/concepts/fine-tuning/classification-head

## classifier

A classifier is a model that assigns an input to one of a fixed set of categories, usually by scoring each one and taking the highest. Unlike a model that writes free text, it can't answer outside the list.

- Contrasts with: generative model
- Defined in: [Measure what one message costs](choose-a-base-model.md#measure-what-one-message-costs)
- Address: https://rollingedition.com/concepts/artificial-intelligence/classifier

## confidence

Confidence is a number from zero to one that says how sure a model is of its answer, often the probability it gives to that answer. It isn't always the real chance of being right, which has to be checked on labelled examples.

- Formula: `confidence = exp(sum of log p(token))`
- Computed from: answer log-probability
- Contrasts with: softmax
- Defined in: [What the router returns](route-a-message.md#what-the-router-returns)
- Address: https://rollingedition.com/concepts/message-routing/confidence

## confidence

The confidence of a classification head is the softmax probability of the class it picks, so it's high when that class scores well above the others. It isn't the chance that the answer is right, which has to be checked on labelled examples.

- Computed from: softmax
- Computed from: forward pass
- Contrasts with: confidence
- Defined in: [A head that scores the teams](fine-tune-with-lora.md#a-head-that-scores-the-teams)
- Address: https://rollingedition.com/concepts/fine-tuning/confidence

## dev baseline

In this book, the dev baseline is the share of messages that the model passes to a person, measured on the development data, which later shares are compared with.

- A kind of: hand-off rate
- Measured from: dev split
- Part of: hand-off watch
- Defined in: [Watch the hand-off rate](version-watch-and-fall-back.md#watch-the-hand-off-rate)
- Address: https://rollingedition.com/concepts/model-evaluation/dev-baseline

## dev split

A dev split, or validation split, is the part of a dataset used to compare versions and choose settings while a system is being built. It's kept apart from the training data and from the test split, which gives the final score.

- Contrasts with: test split
- The same as: https://rollingedition.com/concepts/artificial-intelligence/validation-split
- Part of: BANKING77
- Close to: https://rollingedition.com/concepts/prompt-engineering/dev-split
- Defined in: [What the router returns](route-a-message.md#what-the-router-returns)
- Address: https://rollingedition.com/concepts/model-evaluation/dev-split

## distillation

Distillation is a way of training a small model, the student, on the outputs of a larger one, the teacher. The aim is a small model that answers much as the large one does and costs less to run.

- Also: knowledge distillation
- The same as: https://rollingedition.com/concepts/search-and-recommendation/distillation
- Comes before: banking77-distilled-v1
- Defined in: [What distillation copies](distill-a-larger-model.md#what-distillation-copies)
- Address: https://rollingedition.com/concepts/fine-tuning/distillation

## drift

Drift is a change over time in a model's inputs or behaviour, away from the conditions it was tested in. It's often caught by comparing a measure, such as the share of low-confidence answers, with an earlier level of the same measure.

- Computed from: hand-off rate
- Computed from: dev baseline
- Part of: hand-off watch
- Defined in: [Watch the hand-off rate](version-watch-and-fall-back.md#watch-the-hand-off-rate)
- Address: https://rollingedition.com/concepts/model-evaluation/drift

## end-of-answer token

An end-of-answer token, often called an end-of-sequence token, is a special token that a chat model writes when its reply is finished, such as <|im_end|>. The program generating the text stops when it appears.

- Also: <|im_end|>
- Part of: trie
- Defined in: [A token trie allows only team names](prompt-and-constrain.md#a-token-trie-allows-only-team-names)
- Address: https://rollingedition.com/concepts/large-language-models/end-of-answer-token

## error

The error, or error rate, of a classifier is the share of its predictions that are wrong. It equals one minus the accuracy.

- Computed from: accuracy
- Defined in: [Where the labels collide](measure-the-routing-task.md#where-the-labels-collide)
- Address: https://rollingedition.com/concepts/model-evaluation/error

## forward pass

A forward pass is one run of input through a neural network to get its output, without changing its weights. A language model usually makes one for each token it writes, so longer replies take longer.

- Also: forward passes
- Comes before: generative model
- Defined in: [Measure what one message costs](choose-a-base-model.md#measure-what-one-message-costs)
- Address: https://rollingedition.com/concepts/large-language-models/forward-pass

## free decoding

Free decoding, or unconstrained decoding, is generating text from a language model with no limit on which token it may pick next. Constrained decoding, by contrast, blocks tokens that would break a required format, such as a JSON schema.

- Also: unconstrained decoding
- A kind of: greedy decoding
- Close to: https://rollingedition.com/concepts/document-parsing/free-decoding
- Contrasts with: prefix_allowed_tokens_fn
- Defined in: [Why free text fails](prompt-and-constrain.md#why-free-text-fails)
- Address: https://rollingedition.com/concepts/large-language-models/free-decoding

## full fine-tuning

Full fine-tuning is further training of an already trained model in which every weight may change. It needs more memory than methods such as LoRA, which train a small add-on and leave the original weights alone.

- Contrasts with: LoRA
- The same as: https://rollingedition.com/concepts/large-language-models/full-fine-tuning
- Defined in: [Adapters train a small part of the model](fine-tune-with-lora.md#adapters-train-a-small-part-of-the-model)
- Address: https://rollingedition.com/concepts/fine-tuning/full-fine-tuning

## generative model

A generative model is a model that produces new content, such as text or images, in the style of its training data. A generative language model writes its answer a token at a time, where a classifier only picks from fixed labels.

- Contrasts with: classifier
- Close to: https://rollingedition.com/concepts/search-and-recommendation/large-language-model
- Defined in: [Measure what one message costs](choose-a-base-model.md#measure-what-one-message-costs)
- Address: https://rollingedition.com/concepts/large-language-models/generative-model

## greedy answer

A greedy answer is the text a language model gives when it always takes its most probable next token, with no random sampling. On one machine the same prompt then gives the same answer, or nearly so, every time, but the answer can differ on another machine.

- Contrasts with: soft targets
- Computed from: greedy decoding
- Defined in: [What distillation copies](distill-a-larger-model.md#what-distillation-copies)
- Address: https://rollingedition.com/concepts/large-language-models/greedy-answer

## greedy decoding

Greedy decoding is a way of generating text from a language model: at each step it takes the single most likely next token instead of sampling. On one machine, the same prompt then nearly always gives the same output, at the cost of variety.

- The same as: https://rollingedition.com/concepts/data-engineering/greedy-decoding
- Defined in: [Ask a model for one team](route-a-message.md#ask-a-model-for-one-team)
- Address: https://rollingedition.com/concepts/large-language-models/greedy-decoding

## hand-off

A hand-off is the point where an automated system passes a case to a person instead of deciding it, usually because its confidence is low or the case is outside its scope.

- Close to: https://rollingedition.com/concepts/ai-agents/handoff
- Comes before: suggestion
- Defined in: [What the router returns](route-a-message.md#what-the-router-returns)
- Address: https://rollingedition.com/concepts/message-routing/hand-off

## hand-off flag

A hand-off flag is a yes-or-no value that an automated system returns with each answer. It is true when the system's confidence is too low to act alone, and the case then goes to a person instead.

- Computed from: confidence
- Computed from: threshold
- Computed from: hand-off rule
- Comes before: hand-off
- Defined in: [What the router returns](route-a-message.md#what-the-router-returns)
- Address: https://rollingedition.com/concepts/message-routing/hand-off-flag

## hand-off rate

Hand-off rate is the share of cases that an automated system passes to a person instead of deciding itself, usually because its confidence is below a set threshold.

- Computed from: confidence
- Computed from: threshold
- Defined in: [Score the router on a fixed sample](route-a-message.md#score-the-router-on-a-fixed-sample)
- Address: https://rollingedition.com/concepts/model-evaluation/hand-off-rate

## hand-off rule

A hand-off rule is a condition for passing a case from an automated system to a person, for example that the model's confidence is below a set threshold.

- Computed from: confidence
- Computed from: threshold
- A kind of: selective classification
- Part of: router_lib
- Part of: route
- Defined in: [Hand off the unsure messages](route-a-message.md#hand-off-the-unsure-messages)
- Address: https://rollingedition.com/concepts/message-routing/hand-off-rule

## hand-off watch

In this book, the hand-off watch is a monitor that compares the share of messages passed to a person in each period with a baseline, and flags a period that has moved too far from it.

- Measured from: hand-off rate
- Defined in: [Watch the hand-off rate](version-watch-and-fall-back.md#watch-the-hand-off-rate)
- Address: https://rollingedition.com/concepts/model-evaluation/hand-off-watch

## hosted bill

In this book, the hosted bill is what it costs to use a model on a provider's machines for a month. It's the number of messages times the cost of one: its input tokens at the input price plus its output tokens at the output price.

- Formula: `hosted cost per month = messages × (input tokens × input price + output tokens × output price)`
- Computed from: token
- Computed from: https://rollingedition.com/concepts/llm-observability/cost
- Defined in: [Count the bill and the machine](when-a-small-model-is-the-wrong-choice.md#count-the-bill-and-the-machine)
- Address: https://rollingedition.com/concepts/artificial-intelligence/hosted-bill

## inbox

In this book, the inbox is the single support queue where all of a bank's customer messages arrive before they're sent to the right team.

- Comes before: router
- Defined in: [Build a router for the bank's inbox that hands off when unsure](route-a-message.md)
- Address: https://rollingedition.com/concepts/message-routing/inbox

## int8 copy

In this book, the int8 copy is the fine-tuned model with the weights of its internal linear layers stored as 8-bit integers instead of 32-bit numbers. Those weights take less space, and the copy may give different answers.

- Also: banking77-lora-v1-int8
- Computed from: merging
- Computed from: adapter
- Contrasts with: banking77-lora-v1
- Defined in: [One call to quantize the linear layers](quantize-and-measure.md#one-call-to-quantize-the-linear-layers)
- Address: https://rollingedition.com/concepts/fine-tuning/int8-copy

## Int8WeightOnlyConfig

Int8WeightOnlyConfig is a configuration in torchao, a PyTorch library for quantizing models, that stores the weights of a model's linear layers as 8-bit integers. The values that the layers compute stay in floating point, so only the weights are rounded.

- Also: weight-only int8, int8 weight-only quantization
- True for: torchao 0.18.0
- A kind of: quantization
- Implemented by: torchao 0.18.0
- Defined in: [One call to quantize the linear layers](quantize-and-measure.md#one-call-to-quantize-the-linear-layers)
- Address: https://rollingedition.com/concepts/fine-tuning/int8-weight-only-config

## intra-op threads

Intra-op threads are the CPU threads that share the work inside a single operation, such as one large matrix multiplication. PyTorch sets their number separately from inter-op threads, which run different operations at the same time.

- Also: set_num_threads
- True for: torch 2.16.0
- Implemented by: torch 2.16.0
- Part of: spawned worker
- Defined in: [Load the model once at startup](serve-the-router-on-a-cpu.md#load-the-model-once-at-startup)
- Address: https://rollingedition.com/concepts/model-serving/intra-op-threads

## kept message

In this book, a kept message is one that the small model routes by itself, because its confidence is high enough, instead of passing it to a person.

- Contrasts with: hand-off
- Defined in: [Sample handed-off messages for people](version-watch-and-fall-back.md#sample-handed-off-messages-for-people)
- Address: https://rollingedition.com/concepts/message-routing/kept-message

## kept-message sample

In this book, the kept-message sample is a random sample of the messages that the small model routed by itself, checked by a person to see how often it was right.

- Measured from: kept message
- Contrasts with: sample of handed-off messages
- Defined in: [Sample handed-off messages for people](version-watch-and-fall-back.md#sample-handed-off-messages-for-people)
- Address: https://rollingedition.com/concepts/model-evaluation/kept-message-sample

## label scoring

Label scoring is a way to classify with a language model without letting it write freely. For each allowed label, add up the log-probabilities that the model gives that label's tokens after the prompt, then pick the label with the best total.

- Computed from: log-probability
- Contrasts with: classification head
- Contrasts with: https://rollingedition.com/concepts/document-parsing/constrained-decoding
- Defined in: [Why a prior is not a router](prompt-and-constrain.md#why-the-prior-wins)
- Address: https://rollingedition.com/concepts/large-language-models/label-scoring

## layer

A layer, in a neural network, is one of the stacked steps of computation that data passes through, each with its own learned weights. In a transformer, a layer usually pairs an attention step with a feed-forward network.

- Comes before: LoRA
- Defined in: [Load each model at its pinned revision](choose-a-base-model.md#load-each-model-at-its-pinned-revision)
- Address: https://rollingedition.com/concepts/large-language-models/layer

## linear layer

A linear layer is a part of a neural network that multiplies a list of numbers by a matrix of learned weights to give a new list. A language model has many of them, and they hold most of its weights.

- Also: nn.Linear
- Comes before: Int8WeightOnlyConfig
- Part of: router
- Defined in: [One call to quantize the linear layers](quantize-and-measure.md#one-call-to-quantize-the-linear-layers)
- Address: https://rollingedition.com/concepts/large-language-models/linear-layer

## log-probability

A log-probability is the logarithm of a probability: zero for something certain, and further below zero the less likely it is. A language model's log-probabilities for the tokens of a text can be added up, where the probabilities themselves would have to be multiplied.

- Comes before: label scoring
- Defined in: [Why a prior is not a router](prompt-and-constrain.md#why-the-prior-wins)
- Address: https://rollingedition.com/concepts/large-language-models/log-probability

## LoRA

LoRA, low-rank adaptation, is a way to fine-tune a large model cheaply: the original weights stay frozen, and training changes only small added matrices beside some of them. The result is a small file that can be stored and swapped separately from the model.

- Also: low-rank adaptation
- Contrasts with: full fine-tuning
- Implemented by: peft 0.22.0
- The same as: https://rollingedition.com/concepts/large-language-models/lora
- Defined in: [Adapters train a small part of the model](fine-tune-with-lora.md#adapters-train-a-small-part-of-the-model)
- Address: https://rollingedition.com/concepts/fine-tuning/lora

## LoRA rank

LoRA rank is the inner size of each pair of small matrices that LoRA fine-tuning adds beside a model's frozen weight matrices, the dimension that the two have in common. A higher rank gives the model more room to change, at the cost of more memory and storage.

- Part of: LoRA
- Defined in: [Adapters train a small part of the model](fine-tune-with-lora.md#adapters-train-a-small-part-of-the-model)
- Address: https://rollingedition.com/concepts/fine-tuning/lora-rank

## lora_alpha

lora_alpha is a setting in LoRA fine-tuning that scales how strongly the small trained update counts when it is added to the original weights. Usually the update is multiplied by lora_alpha divided by the LoRA rank, the inner size of the added matrices.

- Formula: `self.scaling[adapter_name] = lora_alpha / r`
- True for: peft 0.22.0
- Part of: LoRA
- Implemented by: peft 0.22.0
- Defined in: [Adapters train a small part of the model](fine-tune-with-lora.md#adapters-train-a-small-part-of-the-model)
- Address: https://rollingedition.com/concepts/fine-tuning/lora-alpha

## machine bill

In this book, the machine bill is what it costs to keep a machine for a month to run your own model: its hours times its hourly rate. It's the same whether the machine is busy or idle.

- Formula: `machine cost per month = hours × machine cost per hour`
- Contrasts with: hosted bill
- Defined in: [Count the bill and the machine](when-a-small-model-is-the-wrong-choice.md#count-the-bill-and-the-machine)
- Address: https://rollingedition.com/concepts/artificial-intelligence/machine-bill

## machine capacity

Machine capacity is the amount of work one machine can be expected to do in a period: its throughput, such as requests per second, times the seconds in the period, times the share of time it's kept busy. It shows how many machines a workload needs.

- Also: machine capacity per month, capacity
- Formula: `machine capacity per month = messages per second × seconds per month × utilisation`
- Measured from: recording
- Defined in: [Count the bill and the machine](when-a-small-model-is-the-wrong-choice.md#count-the-bill-and-the-machine)
- Address: https://rollingedition.com/concepts/artificial-intelligence/machine-capacity

## machine cost per message

The machine cost per message is what each message costs on a machine with a fixed price: the price for a period divided by the messages handled in it. It's lowest when the machine is as busy as it can be.

- Computed from: machine bill
- Computed from: machine capacity
- Defined in: [Know the break-even](when-a-small-model-is-the-wrong-choice.md#know-the-break-even)
- Address: https://rollingedition.com/concepts/artificial-intelligence/machine-cost-per-message

## median

The median is the middle value of a sorted list, with half the values on each side. When the count is even there are two middle values, and it's usually their average, though some tools return the lower one.

- Measured from: router prompt
- A kind of: https://rollingedition.com/concepts/llm-observability/percentile
- Defined in: [Measure what one message costs](choose-a-base-model.md#measure-what-one-message-costs)
- Address: https://rollingedition.com/concepts/model-evaluation/median

## merging

Merging, for a fine-tuned model, means adding a small trained adapter's changes into the base model's own weights. The result is one ordinary model that runs without the adapter's extra step and can be stored or compressed as usual.

- Also: merge, merge_and_unload
- True for: peft 0.22.0
- Comes before: int8 copy
- Implemented by: peft 0.22.0
- Computed from: adapter
- Computed from: base model
- Defined in: [One call to quantize the linear layers](quantize-and-measure.md#one-call-to-quantize-the-linear-layers)
- Address: https://rollingedition.com/concepts/fine-tuning/merge

## open-weights licence

An open-weights licence sets the terms on which anyone may download, run and change a model's trained weights. It doesn't by itself mean that the training data or code is open.

- Also: open-weights license
- Part of: pins file
- Defined in: [A teacher whose terms allow it](distill-a-larger-model.md#a-teacher-whose-terms-allow-it)
- Address: https://rollingedition.com/concepts/artificial-intelligence/open-weights-licence

## parameter

A parameter is one of the numbers a model learns during training, such as a weight in a neural network. The count of parameters is the usual measure of a model's size.

- The same as: https://rollingedition.com/concepts/deep-learning/parameter
- Part of: adapter
- Part of: classification head
- Defined in: [Load each model at its pinned revision](choose-a-base-model.md#load-each-model-at-its-pinned-revision)
- Address: https://rollingedition.com/concepts/large-language-models/parameter

## per-row scale

A per-row scale, in quantization, is a separate multiplier for each row of a weight matrix, which turns that row's stored integers back into approximate values. Rows of small weights are then rounded less coarsely than with one scale for the whole matrix.

- A kind of: quantization scale
- Defined in: [One call to quantize the linear layers](quantize-and-measure.md#one-call-to-quantize-the-linear-layers)
- Address: https://rollingedition.com/concepts/fine-tuning/per-row-scale

## pinned revision

A pinned revision is one exact version of a repository, such as a published model's files, named by its full commit hash instead of a branch or tag. It makes sure that a later download gets the same files.

- True for: huggingface_hub 2.8.0
- The same as: https://rollingedition.com/concepts/large-language-models/pinned-revision
- Part of: pins file
- Defined in: [Load each model at its pinned revision](choose-a-base-model.md#load-each-model-at-its-pinned-revision)
- Address: https://rollingedition.com/concepts/artificial-intelligence/pinned-revision

## pins file

In this book, the pins file lists each model that the examples load, with its exact commit and a checksum for every file, so that a changed or damaged file is caught before it is used.

- Also: models.toml
- Defined in: [Load each model at its pinned revision](choose-a-base-model.md#load-each-model-at-its-pinned-revision)
- Address: https://rollingedition.com/concepts/artificial-intelligence/pins-file

## placeholder threshold

In this book, a placeholder threshold is a confidence cut-off picked only so that the code can run, before data is used to choose a proper one.

- A kind of: threshold
- Comes before: rough router
- Defined in: [Hand off the unsure messages](route-a-message.md#hand-off-the-unsure-messages)
- Address: https://rollingedition.com/concepts/message-routing/placeholder-threshold

## poorly calibrated

A poorly calibrated model is one whose confidence doesn't match how often it is right. Of the answers it gives at 90% confidence, for example, only 70% may be correct, so the number can't be read as the chance that an answer is right.

- Measured from: confidence
- Measured from: accuracy
- Contrasts with: https://rollingedition.com/concepts/artificial-intelligence/calibrated
- Defined in: [Choose the threshold on dev](fine-tune-with-lora.md#choose-the-threshold-on-dev)
- Address: https://rollingedition.com/concepts/model-evaluation/poorly-calibrated

## prefix_allowed_tokens_fn

prefix_allowed_tokens_fn is an argument for text generation in Hugging Face's transformers library: a function you write that is given the tokens so far and returns the ones allowed next. It's used to force output into a fixed format.

- True for: transformers 5.27.1
- Implemented by: transformers 5.27.1
- Computed from: trie
- Contrasts with: https://rollingedition.com/concepts/document-parsing/grammar
- Defined in: [A token trie allows only team names](prompt-and-constrain.md#a-token-trie-allows-only-team-names)
- Address: https://rollingedition.com/concepts/large-language-models/prefix-allowed-tokens-fn

## prior

A prior is the probability that a model gives each possible answer before it looks at the particular input, often close to how common each was in training. A classifier that gives nearly the same answer whatever it's shown is reporting its prior, not evidence from the input.

- Computed from: top team
- Contrasts with: router
- Defined in: [Why a prior is not a router](prompt-and-constrain.md#why-the-prior-wins)
- Address: https://rollingedition.com/concepts/large-language-models/prior

## quantization

Quantization stores a model's numbers at lower precision, for example as 8-bit integers instead of 32-bit floats, with a scale to convert them back approximately. The model becomes smaller and its answers can change a little. Whether it also runs faster depends on the machine.

- Also: quantizing
- Comes before: int8 copy
- Defined in: [One call to quantize the linear layers](quantize-and-measure.md#one-call-to-quantize-the-linear-layers)
- Address: https://rollingedition.com/concepts/fine-tuning/quantization

## quantization scale

A quantization scale is the number that turns a weight stored as a small integer back into an approximation of its original value, by multiplying the two. A group of weights usually shares one scale, so storing it costs little.

- Part of: quantization
- Defined in: [One call to quantize the linear layers](quantize-and-measure.md#one-call-to-quantize-the-linear-layers)
- Address: https://rollingedition.com/concepts/fine-tuning/quantization-scale

## raw form

In this book, the raw form is the prompt's text passed to the model exactly as written, without the markers that a chat template adds around each message.

- Also: raw prompt
- Contrasts with: chat form
- Defined in: [The prompt, settled before any recording](prompt-and-constrain.md#the-prompt-settled-before-any-recording)
- Address: https://rollingedition.com/concepts/large-language-models/raw-form

## recording

A recording is a saved set of a model's real replies, with a record of the model version and prompts that produced them. Code replays it instead of calling the model, so a run gives the same results each time at no cost.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/recording
- The same as: https://rollingedition.com/concepts/llm-evaluation/recording
- Defined in: [The baseline from recorded answers](measure-the-routing-task.md#the-baseline-from-recorded-answers)
- Address: https://rollingedition.com/concepts/message-routing/recording

## recording manifest

In this book, a recording manifest is the file kept beside saved model outputs that names the model, its revision, the settings and a hash of the prompts, so that anyone can make the recording again and compare.

- Also: manifest
- Part of: recording
- The same as: https://rollingedition.com/concepts/data-governance/recording-manifest
- Defined in: [The baseline from recorded answers](measure-the-routing-task.md#the-baseline-from-recorded-answers)
- Address: https://rollingedition.com/concepts/message-routing/recording-manifest

## rough router

In this book, a rough router is an early version of the program that sends each message to a team, one whose confidence cut-off is a placeholder or whose model is a stand-in.

- A kind of: router
- Defined in: [Build a router for the bank's inbox that hands off when unsure](route-a-message.md)
- Address: https://rollingedition.com/concepts/message-routing/rough-router

## route

A route, in a web application, is the rule that ties an HTTP method and path, such as POST /route, to the function that answers it. The web framework matches each request to a route, runs its function and sends back the result.

- Part of: router
- Implemented by: fastapi 0.170.4
- Defined in: [One route that returns the hand-off](serve-the-router-on-a-cpu.md#one-route-that-returns-the-hand-off)
- Address: https://rollingedition.com/concepts/model-serving/route

## router

A router is the part of a system that looks at each input, such as a message or a document, and sends it to one of several handlers: a model, a processing pipeline, a team or a person.

- Defined in: [Build a router for the bank's inbox that hands off when unsure](route-a-message.md)
- Address: https://rollingedition.com/concepts/message-routing/router

## router prompt

A router prompt is the text that tells a language model to pick where a message should go. It holds the list of possible destinations, such as support teams, the message itself and a request for one of them.

- Also: routing prompt
- Part of: router
- Part of: router_lib
- A kind of: https://rollingedition.com/concepts/search-and-recommendation/prompt
- Comes before: raw form
- Defined in: [Measure what one message costs](choose-a-base-model.md#measure-what-one-message-costs)
- Address: https://rollingedition.com/concepts/message-routing/router-prompt

## router_lib

In this book, router_lib is the Python module that holds the code shared by the examples.

- A kind of: https://rollingedition.com/concepts/data-engineering/shared-module
- Defined in: [A token trie allows only team names](prompt-and-constrain.md#a-token-trie-allows-only-team-names)
- Address: https://rollingedition.com/concepts/artificial-intelligence/router-lib

## sample of handed-off messages

In this book, the sample of handed-off messages is a random selection of the messages that the system passed to people, each with the right answer added by a person, to see how often the model would have been right on them.

- Also: handed-off sample
- Contrasts with: kept-message sample
- Measured from: hand-off
- Defined in: [Sample handed-off messages for people](version-watch-and-fall-back.md#sample-handed-off-messages-for-people)
- Address: https://rollingedition.com/concepts/model-evaluation/handed-off-sample

## selective classification

Selective classification, also called the reject option, is classification in which the model may decline to answer when it isn't confident, so that those cases can go to a person or a stronger model. It answers fewer cases, with the aim of making fewer mistakes on the ones it does answer.

- Also: reject option
- Defined in: [What the router returns](route-a-message.md#what-the-router-returns)
- Address: https://rollingedition.com/concepts/model-evaluation/selective-classification

## SmolLM2

SmolLM2 is a family of small open language models from Hugging Face, with 135 million, 360 million and 1.7 billion parameters. They're meant to be light enough to run on a person's own device, not only in a data centre.

- Defined in: [Which candidates we keep](choose-a-base-model.md#the-candidates-and-what-we-keep)
- Address: https://rollingedition.com/concepts/artificial-intelligence/smollm2

## SmolLM2-135M-Instruct

SmolLM2-135M-Instruct is a small open language model from Hugging Face with about 135 million parameters, trained to follow instructions. It's small enough to run and fine-tune on an ordinary computer, without a GPU.

- Also: core model
- Part of: SmolLM2
- A kind of: base model
- Contrasts with: https://rollingedition.com/concepts/large-language-models/smollm2-360m-instruct
- Defined in: [Show what a small model does first](route-a-message.md#show-what-a-small-model-does-first)
- Address: https://rollingedition.com/concepts/artificial-intelligence/smollm2-135m-instruct

## soft targets

Soft targets are training labels that give a probability for every class instead of naming one right class. In distillation, a large model produces them and a small model is trained to match them, so it also learns how likely the large one found the other classes.

- Defined in: [What distillation copies](distill-a-larger-model.md#what-distillation-copies)
- Address: https://rollingedition.com/concepts/fine-tuning/soft-targets

## softmax

Softmax is a function that turns a list of scores into probabilities: it raises e to the power of each score, then divides each result by their total, so the probabilities are positive and sum to one. A higher score always gets a higher probability.

- The same as: https://rollingedition.com/concepts/deep-learning/softmax
- Computed from: classification head
- Defined in: [A head that scores the teams](fine-tune-with-lora.md#a-head-that-scores-the-teams)
- Address: https://rollingedition.com/concepts/large-language-models/softmax

## spawned worker

A spawned worker is a helper process that starts as a fresh Python interpreter rather than a copy of its parent. It doesn't get what the parent already holds in memory, so it has to import its modules and load its data again.

- True for: uvicorn 0.58.0
- Implemented by: uvicorn 0.58.0
- Defined in: [What goes wrong in production](serve-the-router-on-a-cpu.md#what-goes-wrong-in-production)
- Address: https://rollingedition.com/concepts/model-serving/spawned-worker

## stand-in

In this book, the stand-in is an open model, larger than the ones the book trains, that takes the place of a commercial hosted model.

- Also: Qwen3-4B-Instruct-2507
- Comes before: rough router
- A kind of: generative model
- A kind of: https://rollingedition.com/concepts/search-and-recommendation/teacher-model
- Defined in: [Measure the routing task before you choose a model](measure-the-routing-task.md)
- Address: https://rollingedition.com/concepts/message-routing/stand-in

## suggestion

A suggestion is a model's answer shown to a person who makes the final decision, labelled as coming from the model. The person may use it or set it aside.

- Computed from: stand-in
- Computed from: recording
- Defined in: [Fall back to a person](version-watch-and-fall-back.md#fall-back-to-a-person)
- Address: https://rollingedition.com/concepts/message-routing/suggestion

## support staff

Support staff, in this book, are the people at the bank who read customer messages: those sent to a team, and those the router passes to a person because it can't send them on.

- Comes before: hand-off
- Defined in: [Build a router for the bank's inbox that hands off when unsure](route-a-message.md)
- Address: https://rollingedition.com/concepts/message-routing/support-staff

## teacher's agreement with gold

The teacher's agreement with gold is the share of a teacher model's labels that match the correct ones. When a small model is trained on the teacher's labels, it shows how much of the training data is labelled right.

- Also: teacher agreement
- Contrasts with: agreement with the teacher
- Measured from: teacher's recording
- Defined in: [When the teacher is wrong](distill-a-larger-model.md#when-the-teacher-is-wrong)
- Address: https://rollingedition.com/concepts/model-evaluation/teacher-agreement-with-gold

## teacher's recording

The teacher's recording, in this book, is the saved set of labels that a large model, the teacher, gave the messages that a smaller model is trained on. Its manifest names the teacher, its version, its settings and the rows it labelled.

- A kind of: recording
- Defined in: [Train the student on the teacher's labels](distill-a-larger-model.md#train-the-student-on-the-teachers-labels)
- Address: https://rollingedition.com/concepts/fine-tuning/teacher-recording

## team

In this book, a team is one of the fixed labels that a customer's message can be given, such as card_arrival. It names where the message is sent, not the people who read it.

- Also: intent
- Contrasts with: support staff
- Part of: BANKING77
- A kind of: https://rollingedition.com/concepts/supervised-learning/label
- Defined in: [Build a router for the bank's inbox that hands off when unsure](route-a-message.md)
- Address: https://rollingedition.com/concepts/message-routing/team

## test split

A test split is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data.

- Contrasts with: dev split
- Close to: https://rollingedition.com/concepts/artificial-intelligence/test-split
- Close to: https://rollingedition.com/concepts/llm-evaluation/held-out
- Close to: https://rollingedition.com/concepts/prompt-engineering/held-out
- Part of: BANKING77
- Defined in: [Dev, test and fixed samples](measure-the-routing-task.md#dev-test-and-fixed-samples)
- Address: https://rollingedition.com/concepts/model-evaluation/test-split

## test_1001

In this book, test_1001 is a fixed sample of 1,001 messages from the test set, the same ones each time it is used.

- Part of: test split
- Defined in: [Ask a model for one team](route-a-message.md#ask-a-model-for-one-team)
- Address: https://rollingedition.com/concepts/model-evaluation/test-1001

## test_200

In this book, test_200 is a fixed sample of 200 messages drawn at random from the test set.

- Part of: test_1001
- Defined in: [Dev, test and fixed samples](measure-the-routing-task.md#dev-test-and-fixed-samples)
- Address: https://rollingedition.com/concepts/model-evaluation/test-200

## test_40

In this book, test_40 is a small fixed sample of messages from the test set, used for quick checks.

- Part of: test_1001
- Defined in: [Score the router on a fixed sample](route-a-message.md#score-the-router-on-a-fixed-sample)
- Address: https://rollingedition.com/concepts/model-evaluation/test-40

## threshold

A threshold is the cut-off value that turns a score into a decision, such as sending a message to a person when the model's confidence is below 0.8. Moving it trades one cost against another, such as wrong answers against cases left to a person.

- Part of: router
- Computed from: dev split
- Defined in: [Three measures, each with its denominator](measure-the-routing-task.md#three-measures-each-with-its-denominator)
- Address: https://rollingedition.com/concepts/message-routing/threshold

## token

A token is the unit of text a language model reads and writes: a word, part of a word or a punctuation mark, as cut by the model's tokenizer. Model limits and prices are counted in tokens.

- Also: tokens
- The same as: https://rollingedition.com/concepts/natural-language-processing/token
- The same as: https://rollingedition.com/concepts/semantic-search/token
- The same as: https://rollingedition.com/concepts/prompt-engineering/token
- Comes before: tokenizer
- Comes before: truncation
- Defined in: [What the router returns](route-a-message.md#what-the-router-returns)
- Address: https://rollingedition.com/concepts/large-language-models/token

## tokenizer

A tokenizer is the fixed procedure that cuts text into tokens, the units a language model reads, and turns the model's output back into text. Models use different ones, so the same text can give different token counts.

- Close to: https://rollingedition.com/concepts/natural-language-processing/tokenizer
- The same as: https://rollingedition.com/concepts/prompt-engineering/tokenizer
- Defined in: [Measure what one message costs](choose-a-base-model.md#measure-what-one-message-costs)
- Address: https://rollingedition.com/concepts/large-language-models/tokenizer

## top team

In this book, the top team is the team with the highest total score for a message, and so the model's first choice for where to send it.

- Computed from: label scoring
- A kind of: team
- Defined in: [Why a prior is not a router](prompt-and-constrain.md#why-the-prior-wins)
- Address: https://rollingedition.com/concepts/message-routing/top-team

## trie

A trie is a tree that stores a set of sequences by their shared beginnings: each branch is one letter or token, and each path spells out an entry. At any point on a path, the branches show what may come next.

- Also: token trie
- Computed from: token
- Computed from: team
- Part of: https://rollingedition.com/concepts/document-parsing/constrained-decoding
- Defined in: [A token trie allows only team names](prompt-and-constrain.md#a-token-trie-allows-only-team-names)
- Address: https://rollingedition.com/concepts/natural-language-processing/token-trie

## truncation

Truncation is cutting a text to a maximum number of tokens before a model reads it. It keeps every input within a set limit, but whatever is cut off has no effect on the answer, even if it mattered.

- Also: max_length
- Defined in: [Know what the route cannot score](serve-the-router-on-a-cpu.md#reject-what-the-route-cannot-score)
- Address: https://rollingedition.com/concepts/natural-language-processing/truncation

## uniform guess

A uniform guess is a prediction that gives every possible answer the same probability, as if the model knew nothing. Its cross-entropy loss, the natural log of the number of options, is a baseline that any trained model should beat.

- Computed from: team
- Defined in: [Thirty steps are not enough](fine-tune-with-lora.md#thirty-steps-are-not-enough)
- Address: https://rollingedition.com/concepts/model-evaluation/uniform-guess

## utilisation

Utilisation is the share of its paid time that a machine, such as a rented server, spends doing work. The lower it is, the more each unit of work costs.

- Also: utilization
- Part of: machine capacity
- Defined in: [Count the bill and the machine](when-a-small-model-is-the-wrong-choice.md#count-the-bill-and-the-machine)
- Address: https://rollingedition.com/concepts/artificial-intelligence/utilisation

## version check

In this book, the version check compares a fine-tuned model's files and settings with the record made when it was trained, and stops the application from starting if any of them differ.

- Computed from: adapter
- Computed from: pinned revision
- Defined in: [The decisions this chapter made](version-watch-and-fall-back.md#the-decisions-this-chapter-made)
- Address: https://rollingedition.com/concepts/artificial-intelligence/version-check
