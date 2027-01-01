---
title: "Glossary"
book: "Language Models from the Ground Up"
edition: "2027.01.2"
canonical: "https://rollingedition.com/language-models-from-the-ground-up/glossary"
---

# Glossary of *Language Models from the Ground Up*

The 134 terms this book defines, as Edition 2027.01.2 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/language-models-from-the-ground-up/glossary

## <unk>

A word the training text doesn't contain at all is counted as one more vocabulary entry, <unk>, for unknown, so the probabilities still sum to one.

- Also: unknown token
- Part of: vocabulary
- Defined in: [Give unseen pairs a little probability](predicting-the-next-word.md#smooth-unseen-pairs)
- Address: https://rollingedition.com/concepts/natural-language-processing/unk

## ablation

Leaving a part out allows a simple experiment, called an ablation: remove one part, and measure what the model loses.

- Close to: https://rollingedition.com/concepts/llm-evaluation/ablation
- Measured from: perplexity
- Defined in: [Leave out a block to see what it does](the-transformer-block.md#leave-out-a-block)
- Address: https://rollingedition.com/concepts/artificial-intelligence/ablation

## Adam

Adam is an optimizer, an algorithm that updates a neural network's weights during training. It refines gradient descent by keeping running averages of each weight's gradient and its square, and uses them to scale each weight's update separately.

- A kind of: gradient descent
- Defined in: [Train with PyTorch](a-neural-language-model.md#train-with-pytorch)
- Address: https://rollingedition.com/concepts/deep-learning/adam

## AdamW

AdamW is an optimizer for training neural networks. It is Adam, which scales each weight's update separately, with weight decay, a small pull of every weight towards zero, applied directly to the weights instead of through the gradient.

- A kind of: Adam
- Defined in: [Update with AdamW and clipped gradients](training-a-small-model.md#update-with-adamw)
- Address: https://rollingedition.com/concepts/deep-learning/adamw

## add-one smoothing

Add-one smoothing is a way to keep a language model built on word counts from giving zero probability to sequences it never saw: add one to every possible count before turning counts into probabilities. It's also called Laplace smoothing.

- Formula: `P(v | w) = (count(w v) + 1) / (count(w) + V)`
- A kind of: smoothing
- Computed from: vocabulary
- Defined in: [Give unseen pairs a little probability](predicting-the-next-word.md#smooth-unseen-pairs)
- Address: https://rollingedition.com/concepts/natural-language-processing/add-one-smoothing

## analogy

An analogy, for word vectors, is a question of the form: a is to b as c is to what? It's answered by the word, other than those three, whose vector is nearest to b − a + c, and it tests whether the vectors capture relationships between words.

- Computed from: embedding
- Defined in: [Analogies, and where they fail](words-as-vectors.md#analogies-and-where-they-fail)
- Address: https://rollingedition.com/concepts/natural-language-processing/analogy

## attention

Attention is a step in a neural network that lets each token draw on other tokens in the text. It gives each of them a weight, worked out from their contents, and mixes in their information by those weights.

- Contrasts with: input window
- Part of: transformer block
- Defined in: [Attention](attention.md)
- Address: https://rollingedition.com/concepts/deep-learning/attention

## attention score

An attention score says how relevant one position in a text is to another. It's usually the dot product of one position's query vector and the other's key vector, divided by the square root of how many numbers each vector holds, and the scores are then turned into weights.

- Computed from: query
- Computed from: key
- Computed from: https://rollingedition.com/concepts/search-and-recommendation/dot-product
- Part of: attention
- Defined in: [Look back with a weighted average](attention.md#look-back-with-a-weighted-average)
- Address: https://rollingedition.com/concepts/deep-learning/attention-score

## attention sink

Xiao and colleagues found that language models put large weights on the first tokens of a text whatever they are, calling them attention sinks (Xiao et al., 2024).

- Also: attention sinks
- Measured from: head
- Contrasts with: even spread
- Defined in: [Reach past the window](attention.md#reach-past-the-window)
- Address: https://rollingedition.com/concepts/large-language-models/attention-sink

## backpropagation

Backpropagation computes all the gradients at once, by applying the chain rule of calculus backwards through the forward pass

- Defined in: [Compute gradients by backpropagation](a-neural-language-model.md#compute-gradients)
- Address: https://rollingedition.com/concepts/deep-learning/backpropagation

## base model

A base model is a language model that has been trained only to predict the next token, before any further training to follow instructions or chat. Given a question, it tends to continue the text, not answer it.

- A kind of: language model
- Close to: https://rollingedition.com/concepts/fine-tuning/base-model
- Defined in: [Inside an open model](inside-an-open-model.md)
- Address: https://rollingedition.com/concepts/large-language-models/base-model

## baseline

a baseline, a fixed yardstick: one model, one text, one tokenizer and one measure that every later model is compared against

- Close to: https://rollingedition.com/concepts/llm-evaluation/baseline
- Close to: https://rollingedition.com/concepts/search-and-recommendation/baseline
- Close to: https://rollingedition.com/concepts/model-evaluation/baseline
- Close to: https://rollingedition.com/concepts/supervised-learning/baseline
- Defined in: [The baseline every later model is measured against](counting-further-back.md#the-baseline)
- Address: https://rollingedition.com/concepts/artificial-intelligence/baseline

## batch

A batch is a small group of training examples used to compute one update of a model's weights, instead of the whole training set. Each step is then cheap, at the price of some variation from one step to the next.

- Part of: gradient descent
- Defined in: [Take gradient descent steps](a-neural-language-model.md#take-gradient-descent-steps)
- Address: https://rollingedition.com/concepts/deep-learning/batch

## beam search

Beam search is a way to generate text that keeps the k most likely partial texts at every step, instead of only one, and extends each of them. It can find a likelier whole text than always taking the likeliest next token.

- Contrasts with: greedy decoding
- Defined in: [Search for the likeliest text](choosing-the-next-token.md#search-for-the-likeliest-text)
- Address: https://rollingedition.com/concepts/large-language-models/beam-search

## bigram

A bigram is a pair of adjacent words, such as coffee table.

- Defined in: [Count which word follows which](predicting-the-next-word.md#count-word-pairs)
- Address: https://rollingedition.com/concepts/natural-language-processing/bigram

## byte

A byte is a unit of eight bits that can hold one of 256 values. UTF-8, the usual text encoding, stores every character in every language as one to four bytes, so 256 symbols, one for each value, are enough to spell any text.

- Defined in: [Characters cover everything](tokens.md#characters-cover-everything)
- Address: https://rollingedition.com/concepts/natural-language-processing/byte

## byte-pair encoding

Byte-pair encoding, or BPE, starts from characters and builds bigger tokens out of the pairs that occur most often.

- Also: BPE
- Implemented by: tokenizers 1.0.1
- Defined in: [Merge the most frequent pair, again and again](tokens.md#merge-frequent-pairs)
- Address: https://rollingedition.com/concepts/natural-language-processing/byte-pair-encoding

## calibrated

A model whose confidence matches how often it's right is calibrated

- Also: calibration
- Contrasts with: https://rollingedition.com/concepts/model-evaluation/poorly-calibrated
- Defined in: [Check whether confidence warns you](from-predicting-to-following.md#check-confidence)
- Address: https://rollingedition.com/concepts/artificial-intelligence/calibrated

## causal mask

A causal mask is the rule in a language model's attention that stops each token from seeing the tokens after it. The scores for later positions are set to minus infinity before softmax, so their weights become zero.

- Part of: attention
- Defined in: [Hide the future with a causal mask](attention.md#hide-the-future)
- Address: https://rollingedition.com/concepts/deep-learning/causal-mask

## chat template

A tuned model's chat template is the layout it learned: special tokens that mark where a system message, instructions placed before the user's request, the request itself and the model's reply begin and end.

- Defined in: [Format the request as the model was tuned](from-predicting-to-following.md#format-the-request)
- Address: https://rollingedition.com/concepts/large-language-models/chat-template

## co-occurrence window

A co-occurrence window is the number of words on either side of a word that count as its neighbours when you tally which words appear together.

- Comes before: pointwise mutual information
- Defined in: [Describe a token by the tokens around it](words-as-vectors.md#describe-by-neighbours)
- Address: https://rollingedition.com/concepts/natural-language-processing/co-occurrence-window

## confidence per token

Confidence per token is a measure of how sure a language model was of its own text: the geometric mean of the probabilities it gave each token. Averaging this way lets short and long answers be compared fairly.

- Formula: `confidence per token = exp((log p₁ + … + log pₙ) / n)`
- Computed from: total log-probability
- Defined in: [Check whether confidence warns you](from-predicting-to-following.md#check-confidence)
- Address: https://rollingedition.com/concepts/large-language-models/confidence-per-token

## context

The tokens before the one being predicted are its context.

- Comes before: n-gram model
- Defined in: [Longer contexts fit the training text better](counting-further-back.md#longer-contexts-fit-training)
- Address: https://rollingedition.com/concepts/natural-language-processing/context

## continuation count

A continuation count is the number of different tokens that a given token follows in the training text. A language model built on counts can use it to judge how likely the token is to turn up in a new context.

- Comes before: Kneser-Ney smoothing
- Defined in: [Count the contexts a token follows](counting-further-back.md#count-contexts-a-token-follows)
- Address: https://rollingedition.com/concepts/natural-language-processing/continuation-count

## cosine decay

Cosine decay is a learning-rate schedule: after any warm-up, the size of each training step falls along half a cosine curve from its peak to a small value. Large early steps cover ground, and small late ones let the model settle.

- Formula: `rate = peak × (0.1 + 0.9 × ½ (1 + cos(π × progress)))`
- Part of: schedule
- Defined in: [Warm up, then decay the step size](training-a-small-model.md#warm-up-then-decay)
- Address: https://rollingedition.com/concepts/deep-learning/cosine-decay

## cosine similarity

To measure how alike two vectors are, this book uses cosine similarity: the cosine of the angle between them, 1 when they point the same way, 0 when they're at right angles.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/cosine-similarity
- Computed from: vector
- Defined in: [One-hot vectors know nothing](words-as-vectors.md#one-hot-vectors-know-nothing)
- Address: https://rollingedition.com/concepts/artificial-intelligence/cosine-similarity

## cross-entropy

Cross-entropy is a measure of how badly a model predicts a text: the average, over the words or pieces of words in it, of the negative logarithm of the probability the model gave each one. Lower is better, and language models are trained to reduce it.

- Formula: `cross-entropy = −(1/N) Σ log P(next word | the words before it)`
- Computed from: surprise
- Close to: https://rollingedition.com/concepts/model-evaluation/log-loss
- Defined in: [Score a model with perplexity](predicting-the-next-word.md#score-with-perplexity)
- Address: https://rollingedition.com/concepts/natural-language-processing/cross-entropy

## declined answer

A declined answer is a reply in which a system says it doesn't have the information to answer, instead of guessing. It is the right reply when the answer isn't in the data it was given.

- Contrasts with: made-up answer
- Defined in: [Measure made-up product details](from-predicting-to-following.md#measure-made-up-details)
- Address: https://rollingedition.com/concepts/large-language-models/declined-answer

## decoding

Turning a model's probabilities into text, one chosen token at a time, is called decoding

- Kinds: greedy decoding
- Kinds: beam search
- Kinds: sampling
- Computed from: language model
- Defined in: [Choosing the next token](choosing-the-next-token.md)
- Address: https://rollingedition.com/concepts/large-language-models/decoding

## Direct Preference Optimization

Direct Preference Optimization, DPO, does preference tuning without a reward model, with a simple loss on the preference pairs themselves

- Also: DPO
- A kind of: preference tuning
- Comes before: SmolLM2-360M-Instruct
- Defined in: [From predicting to following instructions](from-predicting-to-following.md)
- Address: https://rollingedition.com/concepts/large-language-models/direct-preference-optimization

## discount

A discount, in a language model built from word counts, is a small fixed amount subtracted from the count of every word sequence seen in training. The probability it frees is shared among all the words that could come next, so sequences never seen get some of it.

- Part of: Kneser-Ney smoothing
- Defined in: [Smooth with Kneser-Ney](counting-further-back.md#smooth-with-kneser-ney)
- Address: https://rollingedition.com/concepts/natural-language-processing/discount

## DPO loss

The DPO loss (direct preference optimization) trains a language model on pairs of responses to one request, one preferred and one rejected. It falls as the preferred response gains probability over the rejected one, measured against a frozen copy of the model.

- Also: DPO's loss
- Formula: `loss = −log σ(margin)`
- Part of: Direct Preference Optimization
- Computed from: reference model
- Computed from: logistic function
- A kind of: loss
- Defined in: [Build the two training losses by hand](from-predicting-to-following.md#build-the-losses)
- Address: https://rollingedition.com/concepts/large-language-models/dpo-loss

## early stopping

Early stopping is a way to limit overfitting in a model trained in rounds: after each round, score it on data kept out of training, stop once the score no longer improves, and keep the model from the best round.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/early-stopping
- Measured from: validation split
- Defined in: [Stop when validation loss turns up](a-neural-language-model.md#stop-at-the-best-epoch)
- Address: https://rollingedition.com/concepts/deep-learning/early-stopping

## embedding

an embedding, a dense vector that stands for a token

- Also: token embedding, word embedding
- A kind of: vector
- Computed from: singular value decomposition
- Computed from: skip-gram with negative sampling
- Part of: embedding table
- Defined in: [Compress counts into dense vectors](words-as-vectors.md#compress-into-dense-vectors)
- Address: https://rollingedition.com/concepts/natural-language-processing/embedding

## embedding table

An embedding table is a matrix with one row of numbers for each token in a model's vocabulary. The model looks up a token's row to turn the token into a vector, and the rows are learned during training.

- Part of: neural language model
- Defined in: [Predict from a window of embeddings](a-neural-language-model.md#predict-from-a-window)
- Address: https://rollingedition.com/concepts/deep-learning/embedding-table

## epoch

epoch, one full pass over the training text

- Comes before: early stopping
- Defined in: [Stop when validation loss turns up](a-neural-language-model.md#stop-at-the-best-epoch)
- Address: https://rollingedition.com/concepts/deep-learning/epoch

## even spread

In this book, an even spread is attention shared equally among all the tokens a position can see, so that each counts the same.

- Formula: `1 / (i + 1)`
- Defined in: [Some heads attend to the previous token](attention.md#attend-to-the-previous-token)
- Address: https://rollingedition.com/concepts/deep-learning/even-spread

## feed-forward layer

A feed-forward layer is a small neural network inside each block of a transformer. Attention moves information between positions in the text; the feed-forward layer then transforms what each position holds, separately and with the same weights.

- Part of: transformer block
- Contrasts with: attention
- Defined in: [Transform each position with a gated feed-forward layer](the-transformer-block.md#transform-each-position)
- Address: https://rollingedition.com/concepts/deep-learning/feed-forward-layer

## fine-tuning

Fine-tuning is continuing to train an already trained model on a smaller set of examples from a particular task or domain. It starts from the model's existing weights instead of random ones, so it needs far less data and computing than training from scratch.

- Contrasts with: instruction tuning
- Defined in: [Adapt a model to your text](from-predicting-to-following.md#adapt-a-model)
- Address: https://rollingedition.com/concepts/large-language-models/fine-tuning

## full fine-tuning

Full fine-tuning updates every weight, which for a model of hundreds of millions of parameters takes time and memory.

- A kind of: fine-tuning
- The same as: https://rollingedition.com/concepts/fine-tuning/full-fine-tuning
- Defined in: [Adapt a model to your text](from-predicting-to-following.md#adapt-a-model)
- Address: https://rollingedition.com/concepts/large-language-models/full-fine-tuning

## gated feed-forward layer

A gated feed-forward layer is a part of a transformer that computes two vectors from its input and multiplies them number by number, so one controls how much of the other gets through. SwiGLU, common in recent language models, is one version.

- Also: SwiGLU
- Formula: `FFN(x) = (SiLU(x W_gate) ⊙ (x W_up)) W_down`
- A kind of: feed-forward layer
- Defined in: [Transform each position with a gated feed-forward layer](the-transformer-block.md#transform-each-position)
- Address: https://rollingedition.com/concepts/deep-learning/gated-feed-forward-layer

## generation

Generation is a language model writing text one token, a word or piece of a word, at a time. It gives each possible next token a probability, picks one, adds it to the text and repeats until an end mark or a length limit.

- Also: generate
- Close to: https://rollingedition.com/concepts/llm-observability/generation
- Defined in: [Generate names one word at a time](predicting-the-next-word.md#generate-one-word-at-a-time)
- Address: https://rollingedition.com/concepts/natural-language-processing/generation

## gradient

To lower the loss, each weight needs a gradient: how much the loss would change if that weight changed a little, written ∂L/∂w.

- Comes before: backpropagation
- Comes before: gradient descent
- Defined in: [Compute gradients by backpropagation](a-neural-language-model.md#compute-gradients)
- Address: https://rollingedition.com/concepts/deep-learning/gradient

## gradient clipping

Gradient clipping is a training safeguard that shrinks the gradients, the signals that update a model's weights, whenever their combined size passes a set limit. It stops one unusual batch from making an update so large that it harms the model.

- Also: clipping
- Computed from: gradient
- Defined in: [Update with AdamW and clipped gradients](training-a-small-model.md#update-with-adamw)
- Address: https://rollingedition.com/concepts/deep-learning/gradient-clipping

## gradient descent

Gradient descent is a way to train a model: work out how the error changes as each weight changes, move every weight a small step in the direction that lowers the error, and repeat until the error stops falling.

- Formula: `w ← w − η · ∂L/∂w`
- Defined in: [Take gradient descent steps](a-neural-language-model.md#take-gradient-descent-steps)
- Address: https://rollingedition.com/concepts/deep-learning/gradient-descent

## greedy decoding

The simplest decoder is greedy: at every step, take the single likeliest token.

- Also: greedy
- Contrasts with: sampling
- The same as: https://rollingedition.com/concepts/data-engineering/greedy-decoding
- Defined in: [Choose the likeliest token](choosing-the-next-token.md#choose-the-likeliest-token)
- Address: https://rollingedition.com/concepts/large-language-models/greedy-decoding

## grouped-query attention

Grouped-query attention is a form of attention in which several query heads share one set of keys and values. It shrinks the store of keys and values that a model keeps while generating, so long texts take less memory.

- Also: GQA
- A kind of: multi-head attention
- Defined in: [Count the parameters at scale](inside-an-open-model.md#parameters-at-scale)
- Address: https://rollingedition.com/concepts/large-language-models/grouped-query-attention

## hallucination

A hallucination is output from a language model that reads as fact but is false or isn't supported by the source it was given, such as an invented quotation. The model predicts likely text, and likely text isn't always true.

- Defined in: [Measure made-up product details](from-predicting-to-following.md#measure-made-up-details)
- Address: https://rollingedition.com/concepts/large-language-models/hallucination

## head

A head, or attention head, is a single attention computation with its own learned query matrix and, usually, its own key and value matrices. A model runs several on the same text, so that each can relate tokens in a different way.

- Also: heads, attention head
- Part of: multi-head attention
- Defined in: [Several heads look for different things](attention.md#several-heads)
- Address: https://rollingedition.com/concepts/deep-learning/head

## hidden layer

A hidden layer is a layer of a neural network between its input and its output. It multiplies its input by learned weights, adds learned offsets and applies a function that isn't a straight line, which lets the network learn patterns that weighted sums alone can't fit.

- Formula: `h = tanh(xW + b)`
- Part of: neural language model
- Defined in: [Predict from a window of embeddings](a-neural-language-model.md#predict-from-a-window)
- Address: https://rollingedition.com/concepts/deep-learning/hidden-layer

## induction head

An induction head is an attention head that continues repeated patterns: it finds where the current token appeared before, looks at what came next, and predicts the same again. It's one way a model picks up a pattern from the text it's reading.

- Also: induction heads
- A kind of: head
- Defined in: [Read what trained heads attend to](attention.md#read-trained-heads)
- Address: https://rollingedition.com/concepts/large-language-models/induction-head

## input window

An input window, or context window, is the number of previous tokens a language model can look at when it predicts the next one. Anything earlier has no effect on the prediction.

- Part of: neural language model
- A kind of: context
- Defined in: [Predict from a window of embeddings](a-neural-language-model.md#predict-from-a-window)
- Address: https://rollingedition.com/concepts/natural-language-processing/input-window

## inputs

Inputs, in training a language model to predict the next token, are a text's tokens without the last one. Each is paired with the token that follows it, the answer the model is trained to give, and the last token has none.

- Contrasts with: targets
- Computed from: token
- Defined in: [Turn products into batches](training-a-small-model.md#turn-products-into-batches)
- Address: https://rollingedition.com/concepts/natural-language-processing/input

## instruction tuning

Instruction tuning, or supervised fine-tuning, continues training a model on examples of requests paired with good responses, so that predicting the next token of such a pair means answering the request.

- Also: supervised fine-tuning, instruction-tuned
- Comes before: preference tuning
- Comes before: reference model
- Comes before: SmolLM2-360M-Instruct
- Comes before: chat template
- Defined in: [From predicting to following instructions](from-predicting-to-following.md)
- Address: https://rollingedition.com/concepts/large-language-models/instruction-tuning

## interpolation

Interpolation, in an n-gram language model, is a weighted mix of the probabilities given by longer and shorter word sequences. When a long sequence is rare or unseen, the shorter ones still give the next word a usable probability.

- Formula: `P(token | a b) = λ₃ · P₃(token | a b) + λ₂ · P₂(token | b) + λ₁ · P₁(token)`
- A kind of: smoothing
- Contrasts with: add-one smoothing
- Comes before: Kneser-Ney smoothing
- Computed from: maximum likelihood estimation
- Computed from: n-gram model
- Defined in: [Mix short and long contexts](counting-further-back.md#mix-short-and-long-contexts)
- Address: https://rollingedition.com/concepts/natural-language-processing/interpolation

## key

In attention, a key is a vector computed for each token that says what it offers to the tokens that look at it. The better it matches another token's query, the more that token takes from it.

- Part of: attention
- A kind of: vector
- Computed from: embedding
- Comes before: rotary position embeddings
- Defined in: [Look back with a weighted average](attention.md#look-back-with-a-weighted-average)
- Address: https://rollingedition.com/concepts/deep-learning/key

## key and value cache

The key and value cache, or KV cache, is memory in which a language model keeps each layer's keys and values for the tokens already processed. Generating the next token then doesn't recompute them, but the cache grows with the length of the text.

- Also: KV cache
- Formula: `cache per token, in bytes = layers × 2 × key and value heads × head size × 2`
- Computed from: key
- Computed from: value
- Defined in: [Count what it costs to run](inside-an-open-model.md#cost-to-run)
- Address: https://rollingedition.com/concepts/large-language-models/key-and-value-cache

## Kneser-Ney smoothing

Kneser-Ney smoothing is a way for an n-gram language model to give sensible probabilities to word sequences it has rarely or never seen. It moves some probability from seen sequences to others, favouring words that appear in many different contexts.

- Also: Kneser-Ney, interpolated Kneser-Ney
- Formula: `P(w | h) = max(c(h w) − d, 0) / c(h) + d · N(h) / c(h) · P(w | shorter h)`
- A kind of: smoothing
- Defined in: [Smooth with Kneser-Ney](counting-further-back.md#smooth-with-kneser-ney)
- Address: https://rollingedition.com/concepts/natural-language-processing/kneser-ney-smoothing

## language model

A language model is a program that assigns a probability to every word that could come next, given the words so far.

- Comes before: generation
- Kinds: https://rollingedition.com/concepts/search-and-recommendation/large-language-model
- Defined in: [Predicting the next word](predicting-the-next-word.md)
- Address: https://rollingedition.com/concepts/natural-language-processing/language-model

## layer normalization

Layer normalization is a common form of normalization in neural networks: it rescales each vector to a mean of zero and a standard deviation of one, then applies a learned scale and shift.

- Defined in: [Normalize before each part](the-transformer-block.md#normalize-before-each-part)
- Address: https://rollingedition.com/concepts/deep-learning/layer-normalization

## logistic function

the logistic function, σ(s) = 1 / (1 + e⁻ˢ), which turns a score into a probability

- Also: sigmoid
- Formula: `σ(s) = 1 / (1 + e⁻ˢ)`
- Defined in: [Learn vectors by predicting neighbours](words-as-vectors.md#learn-by-predicting-neighbours)
- Address: https://rollingedition.com/concepts/artificial-intelligence/logistic-function

## logits

Logits are the raw scores a model gives to each possible output before they're turned into probabilities. In a language model there's one for each token in the vocabulary, the highest for the token it rates likeliest.

- Also: logit
- Comes before: softmax
- Comes before: temperature
- Comes before: repetition penalty
- Comes before: minimum length
- Computed from: output layer
- Defined in: [Predict from a window of embeddings](a-neural-language-model.md#predict-from-a-window)
- Address: https://rollingedition.com/concepts/deep-learning/logit

## LoRA

LoRA, low-rank adaptation, is a way to fine-tune a large model cheaply: the original weights stay frozen, and training changes only small added matrices beside some of them. The result is a small file that can be stored and swapped separately from the model.

- Also: low-rank adaptation
- Formula: `W + BA`
- A kind of: fine-tuning
- Contrasts with: full fine-tuning
- The same as: https://rollingedition.com/concepts/fine-tuning/lora
- Defined in: [Adapt a model to your text](from-predicting-to-following.md#adapt-a-model)
- Address: https://rollingedition.com/concepts/large-language-models/lora

## loss

A loss is a number that measures how wrong a model's predictions are; training adjusts the model to make it smaller. For a language model, it's usually the negative log of the probability the model gave to the token that came next.

- Formula: `L = −log P(next token)`
- Comes before: gradient
- Comes before: instruction tuning
- Computed from: surprise
- Computed from: targets
- Defined in: [Compute gradients by backpropagation](a-neural-language-model.md#compute-gradients)
- Address: https://rollingedition.com/concepts/deep-learning/loss

## made-up answer

A made-up answer is one that states something the source text the model was given doesn't contain, however plausible it sounds.

- A kind of: hallucination
- Defined in: [Measure made-up product details](from-predicting-to-following.md#measure-made-up-details)
- Address: https://rollingedition.com/concepts/large-language-models/made-up-answer

## maximum likelihood estimation

Maximum likelihood estimation is a way to fit a model to data: of all the numbers the model could use, choose the ones that make the observed data most probable. For a coin, it sets the chance of heads to the fraction of flips that came up heads.

- Also: maximum likelihood, MLE
- Formula: `P(v | w) = count(w v) / count(w)`
- Computed from: bigram
- Defined in: [Turn counts into probabilities](predicting-the-next-word.md#counts-to-probabilities)
- Address: https://rollingedition.com/concepts/artificial-intelligence/maximum-likelihood-estimation

## minimum length

A minimum length is a text-generation setting that stops a model from ending its output before a set number of tokens. It works by giving the end-of-text token zero probability until then.

- Part of: decoding
- Defined in: [Forbid an empty description](choosing-the-next-token.md#forbid-an-empty-description)
- Address: https://rollingedition.com/concepts/large-language-models/minimum-length

## modified Kneser-Ney

Modified Kneser-Ney is a version of Kneser-Ney smoothing for n-gram language models. It takes different discounts off word sequences seen once, twice, and three or more times, where the original takes one discount off them all.

- A kind of: Kneser-Ney smoothing
- Defined in: [Smooth with Kneser-Ney](counting-further-back.md#smooth-with-kneser-ney)
- Address: https://rollingedition.com/concepts/natural-language-processing/modified-kneser-ney

## multi-head attention

Multi-head attention runs several attention computations, called heads, side by side, each with its own query, key and value matrices, and each in a share of the vector's numbers

- A kind of: attention
- Defined in: [Several heads look for different things](attention.md#several-heads)
- Address: https://rollingedition.com/concepts/deep-learning/multi-head-attention

## n-gram model

An n-gram model predicts each token from the n − 1 tokens before it

- Also: n-gram, n-gram language model
- A kind of: language model
- Defined in: [Longer contexts fit the training text better](counting-further-back.md#longer-contexts-fit-training)
- Address: https://rollingedition.com/concepts/natural-language-processing/n-gram-model

## neural language model

A neural language model reads the previous tokens as vectors, combines them with learned arithmetic, and produces a probability for every token in the vocabulary.

- A kind of: language model
- Contrasts with: n-gram model
- Defined in: [A neural language model](a-neural-language-model.md)
- Address: https://rollingedition.com/concepts/natural-language-processing/neural-language-model

## noise token

A noise token is a token drawn at random from the vocabulary and used as a wrong answer when training word embeddings. The model learns to score real neighbours high and noise tokens low, a method called negative sampling.

- Part of: skip-gram with negative sampling
- Computed from: vocabulary
- Defined in: [Learn vectors by predicting neighbours](words-as-vectors.md#learn-by-predicting-neighbours)
- Address: https://rollingedition.com/concepts/natural-language-processing/noise-token

## normalization

Normalization, in a neural network, is a step that rescales the numbers passed between layers to a standard size. Each layer then reads values in a steady range, however large or small they had become, which keeps training stable.

- Part of: transformer block
- Kinds: layer normalization
- Kinds: RMSNorm
- Defined in: [Normalize before each part](the-transformer-block.md#normalize-before-each-part)
- Address: https://rollingedition.com/concepts/deep-learning/normalization

## one-hot encoding

a one-hot encoding, in which each token gets a vector as long as the vocabulary, with a 1 in its own position and 0 everywhere else

- Also: one-hot, one-hot vector
- Contrasts with: embedding
- A kind of: vector
- Computed from: vocabulary
- Defined in: [One-hot vectors know nothing](words-as-vectors.md#one-hot-vectors-know-nothing)
- Address: https://rollingedition.com/concepts/natural-language-processing/one-hot-encoding

## out-of-vocabulary

An out-of-vocabulary (OOV) word is one that isn't in the fixed list of words a model was built with, so the model has no entry for it. Systems swap it for a placeholder or split it into smaller known pieces.

- Also: OOV
- Defined in: [Words leave gaps](tokens.md#words-leave-gaps)
- Address: https://rollingedition.com/concepts/natural-language-processing/out-of-vocabulary

## output layer

An output layer is the last layer of a neural network. It turns the final hidden values into the network's answer, such as one score per class or one per word in the vocabulary.

- Formula: `z = hU + c`
- Part of: neural language model
- Defined in: [Predict from a window of embeddings](a-neural-language-model.md#predict-from-a-window)
- Address: https://rollingedition.com/concepts/deep-learning/output-layer

## output projection

The heads' outputs are joined side by side and mixed back together by one more learned matrix, the output projection

- Part of: multi-head attention
- Defined in: [Several heads look for different things](attention.md#several-heads)
- Address: https://rollingedition.com/concepts/deep-learning/output-projection

## overfitting

A validation perplexity that turns up while training perplexity keeps falling is the sign of overfitting: the model fits its training text, noise included, so closely that it does worse on new text.

- Measured from: perplexity
- Measured from: validation split
- Measured from: training split
- Comes before: early stopping
- Comes before: regularization
- Defined in: [Stop when validation loss turns up](a-neural-language-model.md#stop-at-the-best-epoch)
- Address: https://rollingedition.com/concepts/artificial-intelligence/overfitting

## packing

In training a language model, packing is placing several short texts end to end in one fixed-length sequence, so that less of each batch is wasted on padding.

- Contrasts with: padding
- Defined in: [Turn products into batches](training-a-small-model.md#turn-products-into-batches)
- Address: https://rollingedition.com/concepts/deep-learning/packing

## padding

Padding is filler tokens added to shorter texts so that every text in a batch has the same length, which lets them be processed together as one block of numbers. Training leaves the filler out of the loss, so the model isn't taught to predict it.

- Also: padding token
- Part of: batch
- Defined in: [Count where the parameters go](the-transformer-block.md#count-the-parameters)
- Address: https://rollingedition.com/concepts/natural-language-processing/padding

## parameter

A parameter is one of the numbers a model learns during training, such as a weight in a neural network. The count of parameters is the usual measure of a model's size.

- Also: parameters
- The same as: https://rollingedition.com/concepts/large-language-models/parameter
- Part of: neural language model
- Defined in: [Predict from a window of embeddings](a-neural-language-model.md#predict-from-a-window)
- Address: https://rollingedition.com/concepts/deep-learning/parameter

## perplexity

Perplexity measures how well a language model predicts a text, and lower is better: a perplexity of 20 means it did as well, on average, as if it had been choosing among 20 equally likely options at each step. It is the exponential of the model's cross-entropy on that text.

- Formula: `perplexity = exp(cross-entropy)`
- Computed from: cross-entropy
- Defined in: [Score a model with perplexity](predicting-the-next-word.md#score-with-perplexity)
- Address: https://rollingedition.com/concepts/natural-language-processing/perplexity

## perplexity per word

Perplexity per word measures how well a language model predicts a text, lower being better, averaged over words instead of tokens. Because models split text into tokens differently, it lets models with different tokenizers be compared.

- Also: per-word perplexity
- Formula: `perplexity per word = exp(−(log p₁ + … + log pₙ) / W)`
- A kind of: perplexity
- Computed from: total log-probability
- Defined in: [Score the store's text with a general model](inside-an-open-model.md#score-the-store-text)
- Address: https://rollingedition.com/concepts/natural-language-processing/perplexity-per-word

## pinned revision

A pinned revision is one exact version of a repository, such as a published model's files, named by its full commit hash instead of a branch or tag. It makes sure that a later download gets the same files.

- Also: revision
- The same as: https://rollingedition.com/concepts/artificial-intelligence/pinned-revision
- Defined in: [Inside an open model](inside-an-open-model.md)
- Address: https://rollingedition.com/concepts/large-language-models/pinned-revision

## pointwise mutual information

Pointwise mutual information, or PMI, measures how far the real count departs from chance: the log of the ratio between how often two tokens co-occur and how often they would by chance

- Also: PMI
- Formula: `PMI(a, b) = log [ P(a, b) / (P(a) · P(b)) ]`
- Defined in: [Weigh co-occurrence by surprise](words-as-vectors.md#weigh-by-surprise)
- Address: https://rollingedition.com/concepts/natural-language-processing/pointwise-mutual-information

## positive PMI

Positive PMI (PPMI, from pointwise mutual information) is a score of how much more often two words appear together than chance would predict, with every negative score set to zero. Negative scores are dropped because a pair that scores below chance has usually been seen too rarely to trust.

- Also: PPMI, positive pointwise mutual information
- Computed from: pointwise mutual information
- Defined in: [Weigh co-occurrence by surprise](words-as-vectors.md#weigh-by-surprise)
- Address: https://rollingedition.com/concepts/natural-language-processing/positive-pmi

## pre-tokenizer

A pre-tokenizer is an early stage of a tokenizer: it splits text into rough pieces, such as words and punctuation, before the main step turns each piece into tokens. No token can then cross from one piece to the next.

- Part of: tokenizer
- Implemented by: tokenizers 1.0.1
- Defined in: [Apply SmolLM2's merges by hand](tokens.md#apply-merges-by-hand)
- Address: https://rollingedition.com/concepts/natural-language-processing/pre-tokenizer

## preference tuning

Preference tuning then trains a model to prefer the better of two responses to the same request.

- Defined in: [From predicting to following instructions](from-predicting-to-following.md)
- Address: https://rollingedition.com/concepts/large-language-models/preference-tuning

## query

In attention, a query is a vector computed for each token that says what it's looking for in the others. It's compared with the other tokens' keys, which say what they offer, to set how much it takes from each.

- Part of: attention
- A kind of: vector
- Computed from: embedding
- Comes before: rotary position embeddings
- Defined in: [Look back with a weighted average](attention.md#look-back-with-a-weighted-average)
- Address: https://rollingedition.com/concepts/deep-learning/query

## reference model

A reference model, in preference tuning, is a frozen copy of the model as it was before that tuning began. Training compares the tuned model's probabilities with it, so the model learns the preferences without drifting far from where it started.

- Defined in: [Build the two training losses by hand](from-predicting-to-following.md#build-the-losses)
- Address: https://rollingedition.com/concepts/large-language-models/reference-model

## regularization

regularization, which is anything in training that discourages memorizing

- Defined in: [Stop when validation loss turns up](a-neural-language-model.md#stop-at-the-best-epoch)
- Address: https://rollingedition.com/concepts/artificial-intelligence/regularization

## repetition

Repetition, as a measure of generated text, is the share of short phrases, such as runs of four tokens, that already appeared earlier in the same text. A high value is a sign that the model is stuck in a loop.

- Measured from: generation
- Defined in: [Measure what each setting writes](choosing-the-next-token.md#measure-each-setting)
- Address: https://rollingedition.com/concepts/large-language-models/repetition

## repetition penalty

Keskar and colleagues proposed a repetition penalty: divide the logit of every token already generated by a factor θ above 1, so that, where the logit is positive, it becomes less likely

- Part of: decoding
- Defined in: [Penalize repetition](choosing-the-next-token.md#penalize-repetition)
- Address: https://rollingedition.com/concepts/large-language-models/repetition-penalty

## residual connection

A residual connection adds the input of a layer or block in a neural network to its output, instead of passing on the output alone. Each layer then learns a change to what it's given, which makes deep networks easier to train.

- Formula: `x ← x + attention(x), then x ← x + feed-forward(x)`
- Part of: transformer block
- Comes before: residual stream
- Contrasts with: hidden layer
- Defined in: [Add each part's output to a residual stream](the-transformer-block.md#add-to-the-residual-stream)
- Address: https://rollingedition.com/concepts/deep-learning/residual-connection

## residual stream

The residual stream is the running vector for each token as it passes through a transformer. Every layer reads from it and adds its output back to it, so later layers can use what earlier ones found.

- Computed from: embedding
- Defined in: [Add each part's output to a residual stream](the-transformer-block.md#add-to-the-residual-stream)
- Address: https://rollingedition.com/concepts/deep-learning/residual-stream

## RMSNorm

RMSNorm drops the mean: it divides each vector by its root mean square, the square root of the average of its squared numbers, and multiplies each dimension by a learned gain

- Formula: `RMSNorm(x) = x / √(mean(x²) + ε) · g`
- Computed from: root mean square
- Contrasts with: layer normalization
- Defined in: [Normalize before each part](the-transformer-block.md#normalize-before-each-part)
- Address: https://rollingedition.com/concepts/deep-learning/rmsnorm

## root mean square

root mean square, the square root of the average of its squared numbers

- Computed from: vector
- Defined in: [Normalize before each part](the-transformer-block.md#normalize-before-each-part)
- Address: https://rollingedition.com/concepts/artificial-intelligence/root-mean-square

## rotary position embeddings

Rotary position embeddings (RoPE) are a way to tell a transformer the order of its tokens. Each query and key vector is rotated by angles that grow with its position, so attention scores depend on how far apart two tokens are.

- Also: RoPE
- Formula: `(a, b) → (a cos pθᵢ − b sin pθᵢ, a sin pθᵢ + b cos pθᵢ)`
- Part of: transformer block
- Defined in: [Give attention positions with rotations](the-transformer-block.md#rotary-positions)
- Address: https://rollingedition.com/concepts/large-language-models/rotary-position-embedding

## sampling

Sampling is generating text by drawing each next token at random, in proportion to the probability the model gives it, instead of always taking the likeliest. A token with probability 0.2 is chosen about one time in five.

- Kinds: top-k
- Kinds: top-p
- Part of: generation
- Defined in: [Sample, with a temperature](choosing-the-next-token.md#sample-with-a-temperature)
- Address: https://rollingedition.com/concepts/large-language-models/sampling

## schedule

A schedule, or learning-rate schedule, is a plan for how large each update to a model's weights should be as training goes on. A common one rises over the first steps, then falls slowly so that the model settles.

- Also: learning-rate schedule
- Defined in: [Warm up, then decay the step size](training-a-small-model.md#warm-up-then-decay)
- Address: https://rollingedition.com/concepts/deep-learning/schedule

## shared module

In this book, a shared module is a short code file that holds setup code many of the examples need, kept in one folder and open to read.

- The same as: https://rollingedition.com/concepts/data-engineering/shared-module
- Defined in: [Load the store's text](predicting-the-next-word.md#load-the-store-text)
- Address: https://rollingedition.com/concepts/artificial-intelligence/shared-module

## SiLU

SiLU is an activation function, the step in a neural network that lets it learn more than straight-line relationships. It passes large positive numbers almost unchanged and turns large negative ones to nearly zero, with a smooth curve between.

- Formula: `SiLU(z) = z · σ(z)`
- Comes before: gated feed-forward layer
- Computed from: logistic function
- Defined in: [Transform each position with a gated feed-forward layer](the-transformer-block.md#transform-each-position)
- Address: https://rollingedition.com/concepts/deep-learning/silu

## singular value decomposition

Singular value decomposition (SVD) is a way to break a table of numbers into a set of directions, ordered by how much of the data each explains. Keeping only the first few gives a smaller table that loses as little as possible.

- Also: SVD
- Computed from: positive PMI
- Defined in: [Compress counts into dense vectors](words-as-vectors.md#compress-into-dense-vectors)
- Address: https://rollingedition.com/concepts/natural-language-processing/singular-value-decomposition

## skip-gram loss

The skip-gram loss is the error that training lowers when word embeddings are learned by predicting each word's neighbours. With negative sampling, it's low when the model rates real neighbours as likely and randomly drawn words as unlikely.

- Formula: `L = −log σ(v·u) − Σₙ log σ(−v·uₙ)`
- Part of: skip-gram with negative sampling
- Computed from: logistic function
- Computed from: noise token
- Computed from: surprise
- A kind of: loss
- Defined in: [Learn vectors by predicting neighbours](words-as-vectors.md#learn-by-predicting-neighbours)
- Address: https://rollingedition.com/concepts/natural-language-processing/skip-gram-loss

## skip-gram with negative sampling

Skip-gram with negative sampling, the method behind word2vec, gives each token two vectors, one for when it's the centre token and one for when it's a neighbour, and trains them on one task: given a token, tell its real neighbours apart from random tokens

- Also: skip-gram, SGNS
- Contrasts with: singular value decomposition
- Defined in: [Learn vectors by predicting neighbours](words-as-vectors.md#learn-by-predicting-neighbours)
- Address: https://rollingedition.com/concepts/natural-language-processing/skip-gram-with-negative-sampling

## SmolLM2-360M

SmolLM2-360M is a small open language model from Hugging Face with about 360 million parameters, released under the Apache 2.0 licence. It's small enough to run on a laptop without a graphics card. It continues text, and wasn't trained to follow instructions.

- A kind of: base model
- Part of: https://rollingedition.com/concepts/artificial-intelligence/smollm2
- Defined in: [Inside an open model](inside-an-open-model.md)
- Address: https://rollingedition.com/concepts/large-language-models/smollm2-360m

## SmolLM2-360M-Instruct

SmolLM2-360M-Instruct is a small open language model from Hugging Face, with about 360 million parameters, trained to follow instructions. It is small enough to run on an ordinary laptop.

- Computed from: SmolLM2-360M
- Defined in: [From predicting to following instructions](from-predicting-to-following.md)
- Address: https://rollingedition.com/concepts/large-language-models/smollm2-360m-instruct

## smoothing

smoothing, which gives unseen pairs some probability by taking a little away from the pairs the model has seen

- Defined in: [Unseen word pairs break the model](predicting-the-next-word.md#unseen-pairs-break-the-model)
- Address: https://rollingedition.com/concepts/natural-language-processing/smoothing

## softmax

Softmax exponentiates every logit and divides by the sum, so the results are positive and sum to one, and a higher score means a higher probability

- Formula: `P(token i) = exp(zᵢ) / Σⱼ exp(zⱼ)`
- Comes before: attention
- Comes before: attention sink
- The same as: https://rollingedition.com/concepts/large-language-models/softmax
- Defined in: [Predict from a window of embeddings](a-neural-language-model.md#predict-from-a-window)
- Address: https://rollingedition.com/concepts/deep-learning/softmax

## special token

Open models mark the start or end of a text, or a turn in a conversation, with special tokens written as strings such as <|endoftext|>.

- A kind of: token
- Part of: chat template
- Defined in: [What goes wrong in production](tokens.md#tokens-in-production)
- Address: https://rollingedition.com/concepts/large-language-models/special-token

## step size

The step size, or learning rate, is the number that sets how far a model's weights move at each training step. Too large and training becomes unstable; too small and it takes far longer than it should.

- Also: learning rate
- Part of: gradient descent
- Comes before: schedule
- Defined in: [Take gradient descent steps](a-neural-language-model.md#take-gradient-descent-steps)
- Address: https://rollingedition.com/concepts/deep-learning/step-size

## supported answer

A supported answer is one in which everything it states can be found in the source text the model was given. An answer that's true but not in the source still counts as unsupported.

- Contrasts with: made-up answer
- Defined in: [Measure made-up product details](from-predicting-to-following.md#measure-made-up-details)
- Address: https://rollingedition.com/concepts/large-language-models/supported-answer

## surprise

If the model gave the actual next word probability p, its surprise at that word is −log p: zero when it was certain (p = 1) and larger the less it expected the word.

- Comes before: cross-entropy
- Computed from: language model
- Computed from: https://rollingedition.com/concepts/large-language-models/log-probability
- Defined in: [Score a model with perplexity](predicting-the-next-word.md#score-with-perplexity)
- Address: https://rollingedition.com/concepts/natural-language-processing/surprise

## system message

a system message, instructions placed before the user's request

- Part of: chat template
- Close to: https://rollingedition.com/concepts/llm-evaluation/system-text
- Defined in: [Format the request as the model was tuned](from-predicting-to-following.md#format-the-request)
- Address: https://rollingedition.com/concepts/large-language-models/system-message

## tanh

tanh, a function that squashes any number into the range from −1 to 1

- Part of: hidden layer
- Defined in: [Predict from a window of embeddings](a-neural-language-model.md#predict-from-a-window)
- Address: https://rollingedition.com/concepts/deep-learning/tanh

## targets

Targets are the correct outputs a model is trained to predict. For a language model they're the training text moved along by one token, so that at each position the target is the token that comes next.

- Close to: https://rollingedition.com/concepts/feature-engineering/target
- Computed from: token
- Defined in: [Turn products into batches](training-a-small-model.md#turn-products-into-batches)
- Address: https://rollingedition.com/concepts/natural-language-processing/target

## temperature

Before sampling, the distribution can be made sharper or flatter with a temperature, T: divide every logit by T before the softmax.

- Formula: `P(token i) = exp(zᵢ / T) / Σⱼ exp(zⱼ / T)`
- Part of: sampling
- Defined in: [Sample, with a temperature](choosing-the-next-token.md#sample-with-a-temperature)
- Address: https://rollingedition.com/concepts/large-language-models/temperature

## test split

A test split is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data.

- The same as: https://rollingedition.com/concepts/llm-evaluation/held-out
- The same as: https://rollingedition.com/concepts/model-evaluation/held-out-set
- The same as: https://rollingedition.com/concepts/prompt-engineering/held-out
- Close to: https://rollingedition.com/concepts/model-evaluation/test-split
- Close to: https://rollingedition.com/concepts/document-parsing/held-out-set
- Contrasts with: validation split
- Defined in: [Load the store's text](predicting-the-next-word.md#load-the-store-text)
- Address: https://rollingedition.com/concepts/artificial-intelligence/test-split

## token

A token is the unit a language model reads and predicts: whatever the text is cut into before the model sees it.

- Comes before: vocabulary
- The same as: https://rollingedition.com/concepts/large-language-models/token
- The same as: https://rollingedition.com/concepts/semantic-search/token
- Computed from: tokenizer
- Defined in: [Tokens](tokens.md)
- Address: https://rollingedition.com/concepts/natural-language-processing/token

## token type

A token type is a distinct token, counted once however often it appears. Cut into words, the sentence "the cat saw the dog" has five tokens but four token types, because "the" appears twice.

- A kind of: token
- Defined in: [Choose how many merges](tokens.md#choose-how-many-merges)
- Address: https://rollingedition.com/concepts/natural-language-processing/token-type

## tokenizer

A tokenizer is the fixed procedure that cuts text into tokens, the units a language model reads, and turns the model's output back into text. Models use different ones, so the same text can give different token counts.

- Implemented by: tokenizers 1.0.1
- Close to: https://rollingedition.com/concepts/large-language-models/tokenizer
- Computed from: byte-pair encoding
- Defined in: [Merge the most frequent pair, again and again](tokens.md#merge-frequent-pairs)
- Address: https://rollingedition.com/concepts/natural-language-processing/tokenizer

## top-k

Top-k keeps only the k likeliest tokens and renormalizes their probabilities to sum to one

- Also: top-k sampling
- Defined in: [Sample, and cut the tail](choosing-the-next-token.md#sample-and-cut-the-tail)
- Address: https://rollingedition.com/concepts/large-language-models/top-k

## top-p

Top-p, also called nucleus sampling, keeps the smallest set of likeliest tokens whose probabilities reach at least p

- Also: nucleus sampling, top-p sampling
- Contrasts with: top-k
- Defined in: [Sample, and cut the tail](choosing-the-next-token.md#sample-and-cut-the-tail)
- Address: https://rollingedition.com/concepts/large-language-models/top-p

## total log-probability

total log-probability, the sum of the logarithms of a text's token probabilities, where higher means likelier

- Comes before: beam search
- Defined in: [Search for the likeliest text](choosing-the-next-token.md#search-for-the-likeliest-text)
- Address: https://rollingedition.com/concepts/large-language-models/total-log-probability

## training split

A training split, or training set, is the part of a dataset that a model learns from. It is kept apart from the data used to tune and test the model, so that scores on those reflect new cases.

- Comes before: epoch
- Close to: https://rollingedition.com/concepts/model-evaluation/training-set
- Defined in: [Load the store's text](predicting-the-next-word.md#load-the-store-text)
- Address: https://rollingedition.com/concepts/artificial-intelligence/training-split

## transformer block

A transformer block is the unit a transformer model repeats: an attention layer, which lets tokens exchange information, then a small network applied to each token on its own. Rescaling the vectors and adding each part's output to its input keep a deep stack of blocks trainable.

- Part of: neural language model
- Defined in: [The transformer block](the-transformer-block.md)
- Address: https://rollingedition.com/concepts/large-language-models/transformer-block

## validation split

A validation split, or dev split, is the part of a dataset used to compare versions and choose settings while a system is being built. It's kept apart from the training data and from the test split, which gives the final score.

- The same as: https://rollingedition.com/concepts/model-evaluation/dev-split
- Close to: https://rollingedition.com/concepts/llm-evaluation/dev
- Close to: https://rollingedition.com/concepts/model-evaluation/validation-set
- Defined in: [Load the store's text](predicting-the-next-word.md#load-the-store-text)
- Address: https://rollingedition.com/concepts/artificial-intelligence/validation-split

## value

A value, in attention, is the vector that a token passes on to the tokens that look at it. Queries and keys set how much each token gets from the others; values are what it gets.

- Part of: attention
- A kind of: vector
- Computed from: embedding
- Defined in: [Look back with a weighted average](attention.md#look-back-with-a-weighted-average)
- Address: https://rollingedition.com/concepts/deep-learning/value

## vector

a vector, a list of numbers

- Defined in: [Words as vectors](words-as-vectors.md)
- Address: https://rollingedition.com/concepts/artificial-intelligence/vector

## vector length

A vector's length here is the square root of the sum of its squared numbers

- Computed from: vector
- Defined in: [Add each part's output to a residual stream](the-transformer-block.md#add-to-the-residual-stream)
- Address: https://rollingedition.com/concepts/artificial-intelligence/vector-length

## vocabulary

A model can only predict tokens in its vocabulary, the set of tokens it learned from training text

- Comes before: out-of-vocabulary
- Part of: tokenizer
- Defined in: [Words leave gaps](tokens.md#words-leave-gaps)
- Address: https://rollingedition.com/concepts/natural-language-processing/vocabulary

## warm-up

Warm-up is the opening stretch of training in which the learning rate rises gradually from near zero to its full value. It keeps the first updates small, when they're at their least reliable.

- Part of: schedule
- Defined in: [Warm up, then decay the step size](training-a-small-model.md#warm-up-then-decay)
- Address: https://rollingedition.com/concepts/deep-learning/warm-up

## weight decay

Weight decay is a training technique that shrinks every weight of a model slightly at each step, in proportion to its size. It keeps weights from growing large, which helps the model avoid memorizing its training data.

- A kind of: regularization
- Comes before: AdamW
- Computed from: step size
- Defined in: [Update with AdamW and clipped gradients](training-a-small-model.md#update-with-adamw)
- Address: https://rollingedition.com/concepts/deep-learning/weight-decay

## weight tying

weight tying: the output layer reuses the embedding table, turned on its side, instead of learning a matrix of its own.

- Also: tied embeddings
- Computed from: embedding table
- Defined in: [Tie the output layer to the embeddings](the-transformer-block.md#tie-the-output)
- Address: https://rollingedition.com/concepts/deep-learning/weight-tying
