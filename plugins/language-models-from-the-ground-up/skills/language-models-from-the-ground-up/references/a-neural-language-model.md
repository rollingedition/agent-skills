---
title: "Language Models from the Ground Up"
chapter: "A neural language model"
chapter_id: a-neural-language-model
book: language-models-from-the-ground-up
edition: 2027.01.4
verified: 2027-01-01
edition_code: JJ2Z-XB58
canonical: https://rollingedition.com/language-models-from-the-ground-up/a-neural-language-model
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“A neural language model,” chapter 5 of Language Models from the Ground Up, Edition 2027.01.4, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/language-models-from-the-ground-up/a-neural-language-model. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# A neural language model

By the end of this chapter you can build a neural language model that predicts the next token from a window of earlier tokens, compute its gradients by hand and check them, train it with PyTorch, and measure it fairly against the counted baseline. You'll also see that a learned model doesn't win by being learned: this one loses to counting on its own, and helps when the two are mixed.

[Chapter 3](#counting-further-back) built the book's baseline, a 4-gram Kneser-Ney model that predicts each token of the store's product names from the three tokens before it, by counting. Its limit was that it can't relate one context to another: among the names of a shop selling furniture and home goods, it has counts for `patio bar` and none for `outdoor bar`, and nothing links the two. [Chapter 4](#words-as-vectors) showed that vectors can relate tokens, since `patio` and `outdoor` get close vectors when they're learned from the store's text. This chapter puts vectors inside a model. A **neural language model** is a language model built as a neural network: it turns the text so far into vectors, lists of numbers, and combines them, using weights learned in training, into a probability for every token that could come next. It learns its vectors and its weights together, by being trained to predict the next token. The design is the one Bengio and colleagues introduced ([Bengio et al., 2003](https://www.jmlr.org/papers/volume3/bengio03a/bengio03a.pdf)).

The store supplies the text, and the test is the one every model since [chapter 3](#counting-further-back) faces: [perplexity](#score-with-perplexity) per token on the validation names, through the store's tokenizer. Lower is better, and the baseline scores 23.1.

## Predict from a window of embeddings {#predict-from-a-window}

The first choice is how far back the model looks. An **input window**, or context window, is the number of previous tokens a language model can look at when it predicts the next one. Anything earlier has no effect on the prediction. This chapter's model has a fixed window of four tokens, the same context a 5-gram counts.

Those four tokens have to become numbers. An **embedding table** is a matrix with one row of numbers for each token in a model's vocabulary. The model looks up a token's row to turn the token into a vector, and the rows are learned during training. [Chapter 4](#compress-into-dense-vectors) computed a table like this from counts; this one is learned for predicting the next token. The rows of the four tokens are joined side by side into one long vector, x.

From there, the model does what any neural network does: arithmetic in layers, each working on the output of the one before. A **hidden layer** is a layer of a neural network between its input and its output. It multiplies its input by learned weights, adds learned offsets and applies a function that isn't a straight line, which lets the network learn patterns that weighted sums alone can't fit. This model has one.

From x, the hidden layer computes h = tanh(xW + b), where W is the matrix of weights and b is the vector of offsets, called biases. Tanh, the hyperbolic tangent, is a function that squashes any number into the range from −1 to 1, leaving those near 0 almost unchanged. It gives a layer of a neural network its curve, without which the layer could combine its inputs only as weighted sums.

An **output layer** is the last layer of a neural network. It turns the final hidden values into the network's answer, such as one score per class or one per word in the vocabulary. Here it computes z = hU + c from the hidden layer's output h, one score per token.

The last step works on those scores. **Logits** are the raw scores a model gives to each possible output before they're turned into probabilities. In a language model there's one for each token in the vocabulary, the highest for the token it rates likeliest.

**Softmax** is a function that turns a list of scores into probabilities: it raises e to each score and divides by the total, so the results are positive and sum to one. A higher score always gets a higher probability. In symbols, with zᵢ the logit of token i:

P(token i) = exp(zᵢ) / Σⱼ exp(zⱼ)

Worked through with the trained weights, one prediction shows how the model turns four tokens into probabilities: the next token after a name starting `patio bar`. Each line of the example is one of the formulas above, and its printed shapes show what each step does:

Example `window-model-by-hand` (Python 3.12.15 · numpy 2.6.0 · pandas 3.1.2), passing in Edition 2027.01.4:

```python
"""One prediction of the trained window model, computed by hand from its saved weights: the embeddings, the tanh layer,
the output scores and the softmax. The prose's point rests on the shapes, the parameter counts and the three likeliest
tokens after `patio bar`."""
import numpy as np

from lib import bpe, neural
from lib.ngrams import START

weights, vocabulary, manifest = neural.load()
index, width = {t: i for i, t in enumerate(vocabulary)}, manifest["settings"]["context"]   # token -> row; the window's width, from the saved settings
context = ([START] * width + bpe.store_tokenizer().encode("patio bar"))[-width:]   # pad with start markers, keep the last width tokens
ids = np.array([[index[t] for t in context]])

vectors = weights["embedding"][ids]                                    # one 64-number vector per token
joined = vectors.reshape(1, -1)                                        # -1 lets numpy work out the length: 4 vectors of 64 make 256
hidden = np.tanh(joined @ weights["hidden_w"] + weights["hidden_b"])   # one layer, squashed into -1 to 1
logits = hidden @ weights["output_w"] + weights["output_b"]            # one score for every token
probabilities = np.exp(logits - logits.max())                          # subtract the largest score first: same probabilities, and exp can't overflow
probabilities /= probabilities.sum()                                   # softmax: scores into probabilities

print("context:", " ".join(context))
for name, array in [("embeddings", vectors), ("joined", joined), ("hidden", hidden), ("logits", logits)]:
    print(f"{name} shape:", array.shape)
print("vocabulary size:", f"{len(vocabulary):,}")
print("parameters:", f"{sum(w.size for w in weights.values()):,}")
for part in ["embedding", "hidden_w", "output_w"]:
    print(f"parameters in {part}:", f"{weights[part].size:,}")
for i in np.argsort(-probabilities[0], kind="stable")[:3]:             # the three likeliest; a stable sort keeps ties in vocabulary order
    print(f"P({vocabulary[i]} | patio bar): {probabilities[0, i]:.2f}")
```

Output:

```text
context: <s> <s> patio</w> bar</w>
embeddings shape: (1, 4, 64)
joined shape: (1, 256)
hidden shape: (1, 256)
logits shape: (1, 4140)
vocabulary size: 4,140
parameters: 1,394,732
parameters in embedding: 264,960
parameters in hidden_w: 65,536
parameters in output_w: 1,059,840
P(stool</w> | patio bar): 0.63
P(with</w> | patio bar): 0.23
P(&</w> | patio bar): 0.05
```

The window is padded with start markers, because the name has only two tokens so far. Each of the four tokens becomes a vector of 64 numbers; joined, they make one vector of 256; the hidden layer turns that into 256 more; and the output layer gives one score for each of the 4,140 tokens the model knows, the store tokenizer's vocabulary plus the start and end markers.

A parameter is one of the numbers a model learns during training, such as a weight in a neural network. The count of parameters is the usual measure of a model's size. The window model has 1,394,732 of them. About three quarters are in the output layer's weights, 1,059,840, because it needs a column for every token, and most of the rest are in the embedding table.

The model's prediction is sensible: `stool` with probability 0.63, then `with` and `&`, which continue names such as `patio bar with stools`.

**Working rule:** Build the forward pass of any model you train by hand at least once, and print the shape of every intermediate array, as this example does: a wrong shape is a common bug in neural code, and the shapes say exactly what the model computes. Expect the output layer to hold most of the parameters whenever the vocabulary is large.

## Compute gradients by backpropagation {#compute-gradients}

A model with random weights predicts badly, and to improve it, training needs a measure of how badly. A **loss** is a number that measures how wrong a model's predictions are; training adjusts the model to make it smaller. For a language model, it's usually the negative log of the probability the model gave to the token that came next. This chapter uses that loss, L = −log P(next token). It is the surprise that [chapter 1](#score-with-perplexity) averaged into cross-entropy, so a lower average loss means a lower perplexity.

To lower the loss, you need to know what each weight does to it. A **gradient**, in training a model, is the rate at which the loss, the measure of the model's error, changes as each of its weights changes. A small enough step against it makes the loss smaller. For a weight w, it's written ∂L/∂w.

**Backpropagation** is a way to compute a neural network's gradient, the rate at which its error changes with each weight, in one pass. It applies the chain rule of calculus backwards, from the error through each layer to the first. In this model it goes from the loss to the logits, from the logits through the output layer to the hidden layer, through tanh, and back to the embeddings that were used ([Rumelhart et al., 1986](https://doi.org/10.1038/323533a0)). Two of its steps are worth knowing by heart. The gradient of the loss with respect to the logits is the softmax probabilities minus 1 at the true token. And the gradient through tanh is multiplied by 1 − h², which is small where h is near ±1. The book's shared module `lib.tinynet` writes the whole of it out, line by line, for a tiny version of the store's model, with 5 tokens, embeddings of 2 numbers, a window of 2 and 3 hidden units.

Backpropagation code often goes subtly wrong, so check it against a slower method that can't: nudge one weight up and down by a tiny amount, measure how the loss moves, and compare. The store's model would take more than a million nudges, so check every parameter of the tiny one:

Example `gradients-by-hand` (Python 3.12.15 · numpy 2.6.0), passing in Edition 2027.01.4:

```python
"""Backpropagation's gradients for the tiny model, checked against nudging every one of its parameters up and down.
The assert is the check the prose relies on: the two agree to six decimal places, for every parameter."""
import numpy as np

from lib.tinynet import backprop, forward, parameters

p = parameters()                                  # the tiny model: 5 tokens, a window of 2, 3 hidden units; seeded, so the same every run
context, target = np.array([1, 3]), 4             # the window: token ids 1 and 3; the token that came next is id 4

worst, step = 0.0, 1e-6                           # the nudge: small enough that the loss is nearly a straight line over it
gradients = backprop(p, context, target)
for name, value in p.items():                     # nudge each parameter both ways, and see how the loss moves
    for i in np.ndindex(value.shape):
        value[i] += step
        up = forward(p, context, target)[3]       # forward returns (joined, hidden, logits, loss): index 3 is the loss
        value[i] -= 2 * step                      # from up to down is two steps, so the estimate is centred on the value
        down = forward(p, context, target)[3]
        value[i] += step                          # back where it started
        worst = max(worst, abs((up - down) / (2 * step) - gradients[name][i]))
agrees = worst < 1e-6                             # the largest disagreement over all parameters, against six decimal places
assert agrees
print("loss:", round(float(forward(p, context, target)[3]), 4))
print("parameters checked:", sum(v.size for v in p.values()))
print("backprop agrees with nudging to 6 decimal places:", "yes" if agrees else "no")
```

Output:

```text
loss: 1.5293
parameters checked: 45
backprop agrees with nudging to 6 decimal places: yes
```

All 45 gradients from backpropagation agree with the nudged estimates to six decimal places, which the example asserts. The nudging method costs two forward passes per parameter, which is why no one trains with it, but on a tiny model it's the reference that tells you backpropagation is right.

**Working rule:** Check hand-written gradients against nudged estimates on a tiny model before trusting them. When you use a library that computes gradients for you, as the [PyTorch section](#train-with-pytorch) does, check the library's forward pass against your own instead.

## Take gradient descent steps {#take-gradient-descent-steps}

With gradients in hand, training is a loop. **Gradient descent** is a way to train a model: work out how the error changes as each weight changes, move every weight a small step in the direction that lowers the error, and repeat until the error stops falling. Here the error is the loss, and the direction that lowers it is against the gradient, so each step is w ← w − η · ∂L/∂w, where η is the step size. A step makes the loss a little smaller for the examples it was computed on, and repeated over many examples, the weights settle where the model predicts well.

The **step size**, or **learning rate**, is the number that sets how far a model's weights move at each training step. Too large and training becomes unstable; too small and it takes far longer than it should.

Twenty steps of gradient descent at a step size of 0.5, using `lib.tinynet`'s gradients, on three examples for the store's tiny model from the [previous section](#compute-gradients), show the loss falling:

Example `gradient-descent-by-hand` (Python 3.12.15 · numpy 2.6.0), passing in Edition 2027.01.4:

```python
"""Twenty steps of gradient descent on three examples of the tiny model, printing the average loss before training and
after one, five and twenty steps. The prose's point rests on the average loss at those four points."""
import numpy as np

from lib.tinynet import backprop, forward, parameters

p = parameters()                                             # seeded, so every run starts from the same weights
examples = [(np.array([1, 3]), 4), (np.array([0, 1]), 3), (np.array([3, 4]), 2)]     # three (window, next token) pairs: each window is two token ids, then the id of the token after it
rate = 0.5                                                   # the step size


def average_loss():
    return np.mean([forward(p, c, t)[3] for c, t in examples])


print("average loss before:", f"{average_loss():.3f}")
for step in range(1, 21):                                    # twenty steps, each one a pass over all three examples
    for c, t in examples:
        for name, gradient in backprop(p, c, t).items():
            p[name] -= rate * gradient / len(examples)       # w <- w - rate * dL/dw, with each gradient averaged over the examples
    if step in (1, 5, 20):
        print(f"average loss after {step} steps:", f"{average_loss():.3f}")
```

Output:

```text
average loss before: 1.568
average loss after 1 steps: 1.346
average loss after 5 steps: 0.646
average loss after 20 steps: 0.109
```

The average loss falls at each step the example prints, from 1.568 before training to 0.109 after twenty. With only three examples to learn, the tiny model can drive its loss close to zero, which is memorizing; the store's model learns from hundreds of thousands of examples, where the same loop has to find patterns that hold across them.

Real training changes two things about this loop. The first is how many examples each step uses. A **batch** is a small group of training examples used to compute one update of a model's weights, instead of the whole training set. Each step is then cheap, at the price of some variation from one step to the next. Here a batch is a few hundred examples. The second is the update itself, which is refined instead of using a fixed step size, as the next section describes.

**Working rule:** Start any new model by running a few steps on a handful of examples and checking that the loss falls: a loss that won't fall on three examples means a bug, not a hard problem. Choose the step size by trying a few: too small and the loss crawls, too large and it jumps around or grows.

## Train with PyTorch {#train-with-pytorch}

Writing backpropagation by hand for every model would be slow and error-prone. PyTorch, a widely used library for training neural networks, computes gradients automatically from the forward pass, and runs the arithmetic fast. The book trains its model with it, in `recordings/neural_lm.py`, which builds the same window model as the [first section](#predict-from-a-window): an embedding table, one tanh layer and an output layer, trained on the store's training names. The heart of the script is the loop of the [previous section](#take-gradient-descent-steps), on batches of 512 predictions:

```python
loss = loss_of(model(train_x[pick]), train_y[pick])   # forward pass and average loss on one batch
optimizer.zero_grad()                                  # clear the previous batch's gradients
loss.backward()                                        # backpropagation: a gradient for every weight
optimizer.step()                                       # move every weight against its gradient
```

The last line leaves the update to an optimizer, and the training script's is Adam. **Adam** is an optimizer, an algorithm that updates a neural network's weights during training. It refines gradient descent by keeping running averages of each weight's gradient and its square, and uses them to scale each weight's update separately. Each step is the first average divided by the square root of the second, times the step size you set ([Kingma and Ba, 2015](https://arxiv.org/abs/1412.6980)). A weight whose gradients are consistently large then gets steps of about the same size as one whose gradients are small, so one setting works for all of them.

Training depends on the machine's floating-point arithmetic, which [chapter 4](#compare-learned-and-counted) explains, so it runs once and the book's examples read the weights it saved, as they read every such result. The examples never import PyTorch: `lib.neural` recomputes the model's forward pass in NumPy, from those weights. That only works if the NumPy version computes what PyTorch computed, so the training script saved PyTorch's own logits for 64 validation contexts, and the next example compares:

Example `same-as-pytorch` (Python 3.12.15 · numpy 2.6.0), passing in Edition 2027.01.4:

```python
"""The trained model's logits, recomputed in NumPy from its saved weights and compared with the logits PyTorch computed
for the same saved validation contexts. The prose's point rests on the agreement, which the last line prints."""
import numpy as np

from lib import neural

weights, _, manifest = neural.load()
check = np.load("data/recorded/neural-lm/check.npz")                 # saved by the training script, so this runs without PyTorch: contexts, and PyTorch's logits for them

ours = neural.forward(weights, check["contexts"])
print("PyTorch version:", manifest["torch"])
print("contexts compared:", len(check["contexts"]))
print("logits compared:", f"{ours.size:,}")                          # every logit: one per context and per token in the vocabulary
print("same as PyTorch to 4 decimal places:", bool(np.abs(ours - check["logits"]).max() < 1e-4))   # 1e-4: four decimal places
```

Output:

```text
PyTorch version: 2.14.1+cpu
contexts compared: 64
logits compared: 264,960
same as PyTorch to 4 decimal places: True
```

The NumPy forward pass reproduces all 264,960 of PyTorch's logits to four decimal places, for the model trained with PyTorch 2.14.1+cpu. Every number this chapter reports about the trained model comes from that NumPy code, except the training curve, which the script recorded as it trained.

**Working rule:** Train with a library that computes gradients for you, and keep a short, independent forward pass of your own to check its outputs, as `lib.neural` does here. Record the library's outputs for a few inputs whenever you save weights, so the check can run anywhere, long after training.

## Stop when validation loss turns up {#stop-at-the-best-epoch}

A model with 1.4 million parameters, trained on a few hundred thousand tokens, can memorize its training text, as [chapter 3's 5-gram](#longer-contexts-fit-training) did. Training perplexity keeps falling as it does. Validation perplexity falls at first, while the model learns patterns that hold for new names, then rises, once it starts fitting quirks of the training names.

**Overfitting** is when a model fits its training data so closely, noise included, that it does worse on new data. The usual sign is a score that keeps improving on the training data while it gets worse on data held back. For this model, that's a validation perplexity that turns up while training perplexity keeps falling. The simplest defence is to keep the model from before that turn. **Early stopping** is a way to limit overfitting in a model trained in rounds: after each round, score it on data kept out of training, stop once the score no longer improves, and keep the model from the best round.

Here a round is an epoch, and the score is the validation loss. An **epoch** is one full pass over the training data, in which the model learns from every example once. Training can run for many, with the model scored after each to see whether it's still improving.

The training script went on for all twelve of its epochs, so the whole curve can be seen, and recorded both perplexities after each. Read them for where validation stops improving:

Example `training-curve` (Python 3.12.15), passing in Edition 2027.01.4:

```python
"""The training script's record of training and validation perplexity after each epoch, and the epoch whose weights were
kept. The prose's point rests on the validation column, and on the two validation figures printed after the table."""
import json
import math

curves = json.load(open("data/recorded/neural-lm/curves.json", encoding="utf-8"))
manifest = json.load(open("data/recorded/neural-lm/manifest.json", encoding="utf-8"))

print(f"{'epoch':>5}  {'training perplexity':>19}  {'validation perplexity':>21}")
for c in curves:                                             # losses are averages of log probabilities: exp turns them into perplexities
    print(f"{c['epoch']:>5}  {math.exp(c['train_loss']):>19.1f}  {math.exp(c['validation_loss']):>21.1f}")
best = min(curves, key=lambda c: c["validation_loss"])       # the epoch with the lowest validation loss, which the kept epoch should match
print("epoch kept:", manifest["kept_epoch"])
print("validation perplexity at the kept epoch:", f"{math.exp(best['validation_loss']):.1f}")
print("validation perplexity at the last epoch:", f"{math.exp(curves[-1]['validation_loss']):.1f}")   # curves[-1]: the final epoch's record, whatever was kept
```

Output:

```text
epoch  training perplexity  validation perplexity
    1                109.3                   51.4
    2                 37.6                   39.9
    3                 27.3                   37.3
    4                 22.4                   36.6
    5                 19.3                   36.4
    6                 17.2                   36.9
    7                 15.6                   37.8
    8                 14.4                   38.6
    9                 13.5                   39.7
   10                 12.7                   40.9
   11                 12.0                   42.1
   12                 11.5                   43.7
epoch kept: 5
validation perplexity at the kept epoch: 36.4
validation perplexity at the last epoch: 43.7
```

In epoch 1, training perplexity is higher than validation, because the training figure averages over the whole epoch, including its first batches, when the model was still untrained, while validation is measured at the epoch's end. Validation perplexity bottoms out at 36.4 in epoch 5 and climbs from there, to 43.7 by the last epoch, while training perplexity falls at every epoch after the first. The training script kept the weights from the best epoch, and every result in the rest of this chapter uses them.

The gap between the two curves is the model memorizing. It grows every epoch, because the training names repeat their product lines and phrasing, and nothing in this model's training holds it back. **Regularization** is anything added to training that discourages a model from memorizing its training data, so that it does better on new data. [Weight decay](#update-with-adamw), which shrinks the model's weights a little at each step, is one form. This model has none, so early stopping is its only defence.

**Working rule:** Always record validation loss per epoch and keep the best epoch's weights, never the last. When the curves part early, as they do here after a few epochs, the model has more capacity than its training text supports: regularize it, use a smaller model, or get more text of the same kind.

## Compare with the baseline {#compare-with-the-baseline}

The real test is the one every model in this book takes: perplexity per token on the validation names, against the [4-gram baseline](#the-baseline). Which matters more on these names: relating similar contexts, or exact counts? The neural model can relate similar contexts, which the 4-gram can't; the 4-gram has exact counts for every context it has seen.

Example `neural-vs-baseline` (Python 3.12.15 · numpy 2.6.0 · pandas 3.1.2), passing in Edition 2027.01.4:

```python
"""The window model and the 4-gram baseline, each scored by perplexity per token on the same validation names. The
prose's point rests on the two printed perplexities."""
from lib import neural
from lib.names import name_tokens
from lib.ngrams import KneserNey, perplexity

train, validation = name_tokens("train"), name_tokens("validation")     # both models are scored on the same tokens of the same names
print("window model validation perplexity:", f"{neural.perplexity(validation):.1f}")      # the window model, from its saved weights
print("4-gram baseline validation perplexity:", f"{perplexity(KneserNey(train, 4), validation):.1f}")   # a 4-gram: each token is predicted from the three before it
```

Output:

```text
window model validation perplexity: 36.4
4-gram baseline validation perplexity: 23.1
```

The counted model wins, by a wide margin: the window model's validation perplexity is 36.4, against the baseline's 23.1.

To see where, split the validation tokens by whether their three-token context occurs in the training names, and score both models on each part:

Example `seen-and-unseen-contexts` (Python 3.12.15 · numpy 2.6.0 · pandas 3.1.2), passing in Edition 2027.01.4:

```python
"""Splits the validation tokens by whether their three-token context occurs in the training names, and scores both models
on each part. The prose's point rests on the four perplexities printed for the two parts."""
import math

import numpy as np

from lib import neural
from lib.names import name_tokens
from lib.ngrams import KneserNey, ngrams, padded

train, validation = name_tokens("train"), name_tokens("validation")
counted = KneserNey(train, 4)
pairs = [(c, t) for text in validation for c, t in ngrams(padded(text, 4), 4)]   # padding gives each name's first tokens a context
seen = np.array([c in counted.totals[4] for c, _ in pairs])     # was this 3-token context in the training names?
from_counts = np.array([counted.probability(c, t) for c, t in pairs])
from_network = neural.token_probabilities(validation)           # in the same order as pairs, so each entry is for the same token

print("validation tokens with a context seen in training:", f"{seen.mean():.0%}")
for part, where in [("seen", seen), ("unseen", ~seen)]:                  # ~seen: the complement, the contexts the training names lack
    for model, p in [("4-gram", from_counts), ("network", from_network)]:
        print(f"{model} perplexity, {part} contexts: {math.exp(-np.log(p[where]).mean()):.1f}")   # exp of the average surprise, over this part
```

Output:

```text
validation tokens with a context seen in training: 70%
4-gram perplexity, seen contexts: 17.9
network perplexity, seen contexts: 26.1
4-gram perplexity, unseen contexts: 41.2
network perplexity, unseen contexts: 78.5
```

The network is worse on both parts, and by more on unseen contexts, where its ability to relate contexts should help most. There the 4-gram scores 41.2 and the network 78.5. On seen contexts, which make up 70% of the validation tokens, the 4-gram scores 17.9 and the network 26.1.

So this network doesn't lose only where counts are exact; it hasn't learned to generalize well either. Two features of this model and this text are the likeliest reasons. The network has no regularization and overfits after a few epochs, as the [training curve](#stop-at-the-best-epoch) showed. And the store's names are short and formulaic: three tokens of context cover most of what a name holds, which is the setting where Kneser-Ney's counts are strongest. Bengio and colleagues found the opposite on larger, more varied text: on the Brown corpus, about 800,000 training words, their best network alone had a test perplexity of 268, and mixed with a trigram model 252, against the best n-gram model's 312 ([Bengio et al., 2003](https://www.jmlr.org/papers/volume3/bengio03a/bengio03a.pdf), section 4.2 and table 1). A learned model isn't better because it's learned; it has to be measured.

**Working rule:** Always compare a learned model with a strong counted baseline on the same text and tokens before claiming it helps, and split the comparison by seen and unseen contexts to see where each model wins. Don't conclude from one small dataset that neural models don't work, or that they always do.

## Mix the network with the counts {#mix-with-the-counts}

A model that's worse on average can still be useful, if its mistakes differ from the better model's. When two models make different mistakes, mixing their probabilities can beat both, which is what Bengio and colleagues did with their network and a smoothed trigram model ([Bengio et al., 2003](https://www.jmlr.org/papers/volume3/bengio03a/bengio03a.pdf), section 4). The mix is a weighted average of the two models' probabilities for each token, as in [chapter 3's interpolation](#mix-short-and-long-contexts).

Does a mix beat both ends? Score the validation names with the network's share of the mix at 0, 0.2, 0.3, 0.5 and 1, where 0 is the counted model alone and 1 is the network alone:

Example `mix-neural-and-counts` (Python 3.12.15 · numpy 2.6.0 · pandas 3.1.2), passing in Edition 2027.01.4:

```python
"""Mixes the network's and the 4-gram's probability of every validation token, at five shares for the network, and prints
the validation perplexity of each mix. The prose's point rests on the printed perplexity at share 0.2, and at the two ends."""
import math

import numpy as np

from lib import neural
from lib.names import name_tokens
from lib.ngrams import KneserNey, ngrams, padded

train, validation = name_tokens("train"), name_tokens("validation")
from_network = neural.token_probabilities(validation)           # the network's probability of each actual next token, in order
counted = KneserNey(train, 4)
# the 4-gram's probability for the same tokens, in the same order: each name padded with three start markers first
from_counts = np.array([counted.probability(c, t) for text in validation for c, t in ngrams(padded(text, 4), 4)])

for share in [0.0, 0.2, 0.3, 0.5, 1.0]:                # the network's share of the mix; the counts get the rest
    mixed = share * from_network + (1 - share) * from_counts
    print(f"validation perplexity, network share {share:.1f}: {math.exp(-np.log(mixed).mean()):.1f}")
```

Output:

```text
validation perplexity, network share 0.0: 23.1
validation perplexity, network share 0.2: 21.9
validation perplexity, network share 0.3: 22.1
validation perplexity, network share 0.5: 22.9
validation perplexity, network share 1.0: 36.4
```

The mix beats both models. With a network share of 0.2, the validation perplexity is 21.9, better than the baseline's 23.1 and far better than the network's 36.4 alone. The network is worse on average, but where the counts give a token very little probability, the network's share keeps it from being tiny, and that lowers the average surprise.

*Figure 5.1. Validation perplexity of the mix at each network share from 0 to 1, with the counts alone dashed.*

![The mix scores best at a small network share, stays flat around it, and ends above the dashed counts-alone line](https://rollingedition.ai/books/language-models-from-the-ground-up/2027.01.4/figures/mixing-curve.svg)

Example `figure-mixing-curve` (Python 3.12.15 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2), passing in Edition 2027.01.4:

```python
"""Mixes the network's and the 4-gram's probability of every validation token at 21 shares for the network, from 0 to 1 in
steps of 0.05, and draws the validation perplexity of each mix against its share. The prose quotes the lowest share, the
counts alone and the gain over them, and the first and last shares of the flat bottom, all printed below."""
from lib import neural
from lib.names import name_tokens
from lib.ngrams import KneserNey, ngrams, padded
from lib.figures import ACCENT, INK, MUTED, new_figure, save
import math
import numpy as np

train, validation = name_tokens("train"), name_tokens("validation")
# each model's probability of every validation token is computed once, in order; the mixes below are then cheap
from_network = neural.token_probabilities(validation)
counted = KneserNey(train, 4)
from_counts = np.array([counted.probability(c, t) for text in validation for c, t in ngrams(padded(text, 4), 4)])

# round(...) keeps the shares exact (0.15, not 0.15000000000000002), so each one prints the same as the chapter's
shares = [round(s, 2) for s in np.linspace(0, 1, 21)]
perplexity = []
for share in shares:
    mixed = share * from_network + (1 - share) * from_counts
    perplexity.append(math.exp(-np.log(mixed).mean()))

low = min(range(len(shares)), key=lambda i: perplexity[i])
# the gain is measured against the counts alone (share 0), so the tolerance scales with how much the mix helps at all
tolerance = (perplexity[0] - perplexity[low]) / 10
# the flat bottom: the shares within a tenth of that gain of the lowest, so each keeps most of the gain over the counts
flat = [s for s, p in zip(shares, perplexity) if p <= perplexity[low] + tolerance]
print(f"share step: {shares[1] - shares[0]:.2f}")
print(f"lowest validation perplexity share: {shares[low]:.2f}")
print(f"validation perplexity, counts alone (share 0): {perplexity[0]:.1f}")
print(f"validation perplexity, network alone (share 1): {perplexity[-1]:.1f}")
print(f"gain of the lowest over the counts alone: {perplexity[0] - perplexity[low]:.1f}")
print(f"flat bottom tolerance, a tenth of the gain: {tolerance:.2f}")
print(f"flat bottom, first share within the tolerance: {flat[0]:.2f}")
print(f"flat bottom, last share within the tolerance: {flat[-1]:.2f}")
# the curve falls to its low point and rises after it, with no second dip on the grid
assert all(a > b for a, b in zip(perplexity[:low], perplexity[1:low + 1]))  # each point before the low is higher than the next
assert all(a < b for a, b in zip(perplexity[low:], perplexity[low + 1:]))  # each point from the low on is lower than the next
print("curve falls then rises: yes")

fig, ax = new_figure()
ax.plot(shares, perplexity, color=ACCENT, marker="o", markersize=3,
        label="mix of the network and the 4-gram counts")
ax.axhline(perplexity[0], color=MUTED, linestyle="--", linewidth=1, label="4-gram counts alone (share 0)")
ax.plot([shares[low]], [perplexity[low]], marker="o", markersize=6, color=INK, linestyle="none",
        label="lowest point on the grid")
ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_xlabel("network's share of the mix (0 = counts only, 1 = network only)")
ax.set_ylabel("validation perplexity per token")
ax.legend(loc="upper center")
save(fig, "mixing-curve")
```

Output:

```text
share step: 0.05
lowest validation perplexity share: 0.20
validation perplexity, counts alone (share 0): 23.1
validation perplexity, network alone (share 1): 36.4
gain of the lowest over the counts alone: 1.2
flat bottom tolerance, a tenth of the gain: 0.12
flat bottom, first share within the tolerance: 0.15
flat bottom, last share within the tolerance: 0.25
curve falls then rises: yes
figure: figures/mixing-curve.svg
```

Figure 5.1 draws the same mix at every share from 0 to 1, in steps of 0.05. The curve falls, then rises, and its lowest point is at a share of 0.20.

The dashed line is the counts alone, the baseline above, and the lowest point sits 1.2 below it. The bottom is flat: every share from 0.15 to 0.25 scores within 0.12 of that lowest perplexity, a tenth of the mix's gain over the counts alone, so the share can move across that range and keep most of the gain.

The kept epoch and the share were both chosen by looking at the validation names, so the gain is slightly optimistic; the book's final comparison, on the test names, will check it. And the mix only helps because the two models' errors differ: if they made the same mistakes, averaging them would gain nothing.

**Working rule:** When a learned model and a counted one are close, try mixing their probabilities before choosing one, and choose the share on held-out text. Keep the share small when one model is much stronger, and confirm the gain on a separate test set before relying on it.

## More text helps only if it's the same kind {#same-kind-of-text}

If the network overfits because it learned from too little text, the obvious fix is more text. The store has plenty: its product descriptions. The training script can train the same model on names and descriptions together, and the book recorded that version too, scored on the same validation names.

Compare the two recorded models on the validation names, one trained on names and one on names and descriptions:

Example `more-text-of-another-kind` (Python 3.12.15 · numpy 2.6.0 · pandas 3.1.2), passing in Edition 2027.01.4:

```python
"""Scores the window model trained on names alone against the one trained on names and descriptions, counts the training
tokens of each kind of text, and prints the second model's validation perplexity after each of its epochs. The prose's
point rests on the two validation perplexities, and on the training token counts printed beside them."""
import json
import math

from lib import neural
from lib.names import name_tokens

validation = name_tokens("validation")
for name in ["neural-lm", "neural-lm-all-text"]:               # the recorded runs: names alone, then names and descriptions
    manifest = json.load(open(f"data/recorded/{name}/manifest.json", encoding="utf-8"))
    print(f"learned from {manifest['settings']['text']}:", f"{neural.perplexity(validation, name):.1f}")

from lib import bpe
from lib.store import load_products

tokenizer = bpe.store_tokenizer()
names_tokens = sum(len(t) for t in name_tokens("train"))      # counted in the store's tokens, the ones the model reads
description_tokens = sum(len(tokenizer.encode(d)) for d in load_products("train")["description"])   # the training split only, as for names
print("training tokens, names:", f"{names_tokens:,}")
print("training tokens, names and descriptions:", f"{names_tokens + description_tokens:,}")
curve = json.load(open("data/recorded/neural-lm-all-text/curves.json", encoding="utf-8"))
print("all-text model, validation perplexity by epoch:", ", ".join(f"{math.exp(c['validation_loss']):.1f}" for c in curve))   # one per epoch, in order
```

Output:

```text
learned from names: 36.4
learned from all: 59.0
training tokens, names: 337,071
training tokens, names and descriptions: 2,744,320
all-text model, validation perplexity by epoch: 73.6, 64.0, 60.8, 59.0
```

Adding the descriptions makes the model worse at names. The training names hold 337,071 tokens, and names and descriptions together 2,744,320, about eight times as many. The model that learned from names alone scores 36.4, and the one that learned from names and descriptions scores 59.0. That second model trained for four epochs, and its validation perplexity was still falling when it stopped, by smaller steps each epoch: 73.6, 64.0, 60.8, 59.0. Our judgement is that more epochs wouldn't bring it near the names model.

Descriptions are a different kind of text. They're written in full sentences, with words such as `your`, `this` and `perfect` that names rarely contain, and a model that learns mostly from them predicts names as if they were descriptions. The added text taught the model the wrong distribution for the task. A model learns the text it's given, and its perplexity measures how well it predicts text like that: data of another kind can make it worse, and needs to be weighted or kept apart.

**Working rule:** Before adding training text, check that it resembles the text you'll predict; train on both and measure on the target text, rather than assuming more is better. When the extra text differs a lot, train on the target text alone, or lay out each text so the model can tell its kinds apart, as [chapter 8](#turn-products-into-batches) does with a separator between a product's name and its description.

## Suggest from similar contexts {#suggest-from-similar-contexts}

The network lost on average, including on contexts the training names lack, but averages hide single cases. [Chapter 3's autocomplete](#autocomplete-with-more-context) showed the 4-gram's worst case, `outdoor bar`, a context no training name contains, where it fell back to generic continuations.

Next, the network's three likeliest tokens after five name prefixes, and a few embeddings, tell whether `outdoor bar` gets the `stool` suggestion that `patio bar` does:

Example `neural-autocomplete` (Python 3.12.15 · numpy 2.6.0 · pandas 3.1.2), passing in Edition 2027.01.4:

```python
"""The network's three likeliest next tokens after five typed prefixes, its probability of `stool` after `outdoor bar`,
and the cosine similarity of `patio` with three other tokens in its embedding table. The prose's point rests on the
suggestions after each prefix, and on the three cosines printed last."""
import numpy as np

from lib import bpe, neural
from lib.ngrams import START

weights, vocabulary, manifest = neural.load()
index, width = {t: i for i, t in enumerate(vocabulary)}, manifest["settings"]["context"]
tokenizer = bpe.store_tokenizer()

for typed in ["bar", "patio bar", "outdoor bar", "kitchen bar", "wine bar"]:    # each typed prefix is read as the start of a name
    context = ([START] * width + tokenizer.encode(typed))[-width:]               # pad with start markers, keep the last width tokens
    logits = neural.forward(weights, np.array([[index[t] for t in context]]))[0]   # forward takes a batch: one row, so take row 0
    probabilities = np.exp(neural.log_softmax(logits[None])[0])                 # log_softmax wants a batch too: add an axis, then take it off
    best = np.argsort(-probabilities, kind="stable")[:3]                        # the three likeliest; a stable sort keeps ties in vocabulary order
    # the end-of-word marker </w> is shown as nothing, so the tokens read as the words they came from
    print(f"{typed:<12} -> " + ", ".join(f"{vocabulary[i].replace('</w>', '')} {probabilities[i]:.2f}" for i in best))

outdoor_bar = ([START] * width + tokenizer.encode("outdoor bar"))[-width:]      # the same padding as above
p_stool = np.exp(neural.log_softmax(neural.forward(weights, np.array([[index[t] for t in outdoor_bar]])))[0, index["stool</w>"]])
print("P(stool | outdoor bar):", f"{p_stool:.2f}")
table = weights["embedding"] / np.linalg.norm(weights["embedding"], axis=1, keepdims=True)   # unit-length rows, so a dot product is a cosine
for a, b in [("patio</w>", "outdoor</w>"), ("patio</w>", "kitchen</w>"), ("patio</w>", "wine</w>")]:
    print(f"cosine({a.replace('</w>', '')}, {b.replace('</w>', '')}) in the model's embeddings:", f"{float(table[index[a]] @ table[index[b]]):.2f}")
```

Output:

```text
bar          -> with 0.22, cabinet 0.14, cart 0.13
patio bar    -> stool 0.63, with 0.23, & 0.05
outdoor bar  -> stool 0.40, with 0.13, & 0.12
kitchen bar  -> & 0.53, with 0.17, cart 0.09
wine bar     -> with 0.23, cabinet 0.16, </s> 0.14
P(stool | outdoor bar): 0.40
cosine(patio, outdoor) in the model's embeddings: 0.16
cosine(patio, kitchen) in the model's embeddings: 0.07
cosine(patio, wine) in the model's embeddings: 0.10
```

After `outdoor bar`, the network suggests `stool` first, with probability 0.40, where the 4-gram put `&` and `with` ahead of it. The control prefixes show that `stool` isn't automatic after `bar`: after `bar` alone, `kitchen bar` and `wine bar`, it isn't among the network's three suggestions. And in the network's own embedding table, `patio` is a little closer to `outdoor`, with a cosine similarity of 0.16, than to `kitchen` or `wine`. That's consistent with the network having carried something from `patio bar` over to `outdoor bar`, though the similarity is weak, and one prefix proves little.

This is one case, not an average: the [seen and unseen split](#compare-with-the-baseline) showed the network worse on unseen contexts overall. It shows what a learned model can do that counting can't, and that this one does it only sometimes.

**Working rule:** Look at a learned model's predictions on contexts the training text lacks, with control prefixes beside them, but judge it by measurements over many contexts, not by examples. For autocomplete in production, use the mix, and test it on rare prefixes as well as common ones.

## What goes wrong in production {#neural-in-production}

A neural language model brings new failure modes with its new strengths:

- **Overfitting is silent.** Training loss always looks good. Without a validation curve, a model trained too long ships worse than one trained less. Keep the best epoch, and watch the gap.
- **Save the weights you ship.** Retraining on another processor gives slightly different weights, so keep the code and settings that made them, and the library's outputs for a few inputs, as the training script here does.
- **The output layer dominates.** Scoring every token in the vocabulary at every step is most of the computation and most of the parameters. A larger vocabulary costs here first.
- **Mismatched training text hurts.** Adding text unlike the target, as descriptions were for names, makes predictions worse while the training loss looks fine. Measure on the target text after every change to the training data.
- **Averages hide rare contexts.** A model can score well overall and still fail on the unusual prefixes that shoppers type when they look for something new. Score seen and unseen contexts separately, as this chapter did, and watch the unseen ones.
- **A mix needs both models at serving time.** Mixing a network with counts doubles what has to be loaded and kept current. Rebuild the counts whenever you retrain the network, so the two describe the same text.

## What this chapter decided {#neural-decisions}

- **The book's neural models are trained in PyTorch, once, in `recordings/`,** and the examples recompute them in NumPy from the saved weights. The NumPy forward pass reproduces PyTorch's logits to four decimal places, so the examples need no PyTorch.
- **Models keep the weights from their best validation epoch.** The window model's validation perplexity was lowest after epoch 5, and rose every epoch after, while training perplexity kept falling: the model was memorizing the training names.
- **On the store's names, the window model loses to the 4-gram baseline alone, on seen and unseen contexts alike, and beats it mixed.** A network share of 0.2 gives 21.9, the best of the book's models so far.
- **Learned models are compared with the baseline on seen and unseen contexts separately,** not only on average, because the two parts can tell different stories. Here the network lost on both, and by more on the unseen ones.
- **Training text must resemble the target text.** Adding the descriptions made the model worse at names, though names and descriptions together held about eight times as many tokens as the names alone, so every model's training text is chosen for the text it will be scored on.
- **Names are short, so from [chapter 8](#training-a-small-model) the book also measures models on the store's descriptions.**
