---
title: "Glossary"
book: "Document Parsing and Extraction"
edition: "2027.01.2"
canonical: "https://rollingedition.com/document-parsing-and-extraction/glossary"
---

# Glossary of *Document Parsing and Extraction*

The 42 terms this book defines, as Edition 2027.01.2 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/document-parsing-and-extraction/glossary

## bootstrap

The bootstrap is a way to measure the uncertainty of an estimate: draw many samples of the same size from the data, with replacement, and recompute the estimate each time. The spread of the results gives a confidence interval.

- A kind of: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap
- Close to: https://rollingedition.com/concepts/search-and-recommendation/bootstrap
- Close to: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval
- Defined in: [Put an interval on every score](score-extraction-by-field.md#intervals-over-documents)
- Address: https://rollingedition.com/concepts/document-parsing/bootstrap

## born-digital

A born-digital document is one that was created on a computer, such as a PDF exported from a word processor, and not scanned or photographed from paper. It usually holds its text as characters, which a program can read directly without optical character recognition (OCR).

- Comes before: triage
- Contrasts with: scanned document
- Defined in: [Triage the inbox](read-born-digital-pdf.md#triage-the-inbox)
- Address: https://rollingedition.com/concepts/document-parsing/born-digital

## character error rate

The character error rate (CER) measures the mistakes in text recognized from an image or from speech. It is the smallest number of characters to insert, delete or replace to turn the output into the correct text, divided by the number of characters in the correct text.

- Also: CER
- Measured from: optical character recognition
- Computed from: https://rollingedition.com/concepts/search-and-recommendation/edit-distance
- Defined in: [Character error rate](read-scans-with-ocr.md#character-error-rate)
- Address: https://rollingedition.com/concepts/document-parsing/character-error-rate

## confidence for each field

A confidence for each field is a score given to every field extracted from a document, used to rank the fields so that a person can check the least certain ones. By itself, it gives an order, not the chance that a value is right.

- Computed from: optical character recognition
- Computed from: https://rollingedition.com/concepts/large-language-models/log-probability
- Contrasts with: https://rollingedition.com/concepts/artificial-intelligence/calibrated
- Defined in: [A confidence for each field](check-values-against-the-page.md#a-confidence-for-each-field)
- Address: https://rollingedition.com/concepts/document-parsing/confidence-for-each-field

## constrained decoding

Constrained decoding is generating text from a language model while blocking every token that would break a required format, such as a JSON schema. A reply that isn't cut off then has the right form, but its values can still be wrong.

- Part of: route
- Contrasts with: free decoding
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/constrained-decoding

## content stream

A content stream is the list of instructions in a PDF file that draws a page, placing text, shapes and images at set positions. It records where text goes, not which words or paragraphs it forms, so a program reading it has to work those out.

- Comes before: text layer
- Comes before: triage
- Defined in: [What a PDF holds](read-born-digital-pdf.md#what-a-pdf-holds)
- Address: https://rollingedition.com/concepts/document-parsing/content-stream

## detector

A detector, in text recognition, is the model that finds where text sits in an image and draws a box around each piece. It doesn't read the text: another model, the recognizer, does that.

- Part of: optical character recognition
- Defined in: [Detect, rotate, recognize](read-scans-with-ocr.md#detect-rotate-recognize)
- Address: https://rollingedition.com/concepts/document-parsing/detector

## DoclingDocument

A DoclingDocument is the structured form that the open-source library Docling gives a parsed file. It is a tree of elements in reading order, such as headings, paragraphs, tables and pictures, and it records each one's position on the page where that is known.

- True for: docling-core 2.110.0
- Computed from: TableFormer
- Computed from: text layer
- Comes before: DocTags
- Defined in: [The DoclingDocument](recover-layout-and-tables.md#the-docling-document)
- Address: https://rollingedition.com/concepts/document-parsing/docling-document

## DocTags

DocTags is a markup format that records the elements of a page, such as paragraphs and tables, each with its content and its location. It was introduced in the SmolDocling paper as what a vision-language model writes when it converts a page image.

- Defined in: [Parse invoice pages with a vision model](read-pages-with-a-vision-model.md#a-vision-model-as-parser)
- Address: https://rollingedition.com/concepts/document-parsing/doctags

## document accuracy

In this book, document accuracy is the share of each document's fields that a system got right, averaged over all the documents. The share of documents with every field right is a stricter measure.

- Defined in: [Put an interval on every score](score-extraction-by-field.md#intervals-over-documents)
- Address: https://rollingedition.com/concepts/document-parsing/document-accuracy

## extra value

In this book, an extra value is an extraction error in which the system returned a value for a field where the correct answer has none. It is the opposite of a missing value.

- Contrasts with: wrong value
- Defined in: [Count missing, wrong and extra apart](score-extraction-by-field.md#missing-wrong-and-extra)
- Address: https://rollingedition.com/concepts/document-parsing/extra-value

## free decoding

Free decoding, or unconstrained decoding, is generating text from a language model with no limit on which token it may pick next. A prompt can describe a format, such as JSON, but nothing forces the output to follow it.

- Part of: route
- Close to: https://rollingedition.com/concepts/large-language-models/free-decoding
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/free-decoding

## gate

A gate is an automated check that a change must pass before it can merge or be released. If the check fails, the change is blocked until someone fixes it or approves an exception.

- Computed from: paired difference
- Computed from: interval
- Computed from: document accuracy
- Computed from: Recall at five
- The same as: https://rollingedition.com/concepts/llm-evaluation/gate
- The same as: https://rollingedition.com/concepts/prompt-engineering/gate
- Close to: https://rollingedition.com/concepts/data-governance/gate
- Defined in: [Gate on field accuracy and recall](keep-the-pipeline-right.md#gate-on-field-accuracy-and-recall)
- Address: https://rollingedition.com/concepts/document-parsing/gate

## grammar

A grammar, for a language model's output, is a set of rules for which tokens may come next, used to force a reply into a format such as valid JSON. It controls the form of the answer, not whether the answer is right.

- Comes before: constrained decoding
- The same as: https://rollingedition.com/concepts/prompt-engineering/grammar
- Defined in: [Constrain decoding with a grammar](force-a-valid-schema.md#constrain-decoding-with-a-grammar)
- Address: https://rollingedition.com/concepts/document-parsing/grammar

## held-out set

A held-out set, also called a test split, is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data.

- Contrasts with: https://rollingedition.com/concepts/llm-evaluation/dev
- The same as: https://rollingedition.com/concepts/model-evaluation/held-out-set
- The same as: https://rollingedition.com/concepts/prompt-engineering/held-out
- Close to: https://rollingedition.com/concepts/llm-evaluation/held-out
- Defined in: [Report the held-out set once](choose-a-route.md#report-held-out-once)
- Address: https://rollingedition.com/concepts/document-parsing/held-out-set

## hidden text

Hidden text, in a PDF, is text stored in the file that a person looking at the page doesn't see, such as white text on white or text under an image. A program that extracts text can return it with no sign that it was hidden.

- Defined in: [Hidden text](read-born-digital-pdf.md#hidden-text)
- Address: https://rollingedition.com/concepts/document-parsing/hidden-text

## image tokens

Image tokens are the units that a vision-language model turns a picture into, so that it can process the picture alongside text. Like text tokens, they count toward the length of the prompt.

- Part of: https://rollingedition.com/concepts/llm-observability/input-tokens
- Defined in: [Tokens the recordings count](read-pages-with-a-vision-model.md#seconds-and-tokens-per-page)
- Address: https://rollingedition.com/concepts/document-parsing/image-tokens

## interval

An interval, short for confidence interval, is a range of plausible values for the true figure behind a measurement, such as a system's pass rate. It allows for chance in which cases were sampled, and a wider range means less certainty.

- Comes before: bootstrap
- Close to: https://rollingedition.com/concepts/artificial-intelligence/interval
- Close to: https://rollingedition.com/concepts/llm-observability/interval
- Defined in: [Put an interval on every score](score-extraction-by-field.md#intervals-over-documents)
- Address: https://rollingedition.com/concepts/document-parsing/interval

## invalid reply

An invalid reply is output from a language model that fails the required format: it can't be parsed, as JSON for example, or it breaks a rule of the schema it had to follow. A valid reply can still hold wrong values.

- Comes before: retry loop
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/invalid-reply

## late interaction

Late interaction is a retrieval method that stores one vector per token of a document, instead of one for the whole document, and compares them with the query's token vectors at search time. It keeps more detail but needs a larger index.

- Comes before: MaxSim
- Comes before: pool factor
- Comes before: skipping extraction
- The same as: https://rollingedition.com/concepts/search-and-recommendation/late-interaction
- Defined in: [Late interaction on page images](retrieve-page-images.md#late-interaction-on-page-images)
- Address: https://rollingedition.com/concepts/document-parsing/late-interaction

## layout model

A layout model is a trained model that finds the blocks on a page, such as headings, paragraphs, tables and footnotes, and gives each one a box and a label. It says what each part of the page is, not what its text says.

- Comes before: DoclingDocument
- Comes before: TableFormer
- Defined in: [Docling's standard pipeline](recover-layout-and-tables.md#doclings-standard-pipeline)
- Address: https://rollingedition.com/concepts/document-parsing/layout-model

## line item

A line item is one entry in the list of goods or services on an invoice, receipt or order, with details such as its description, quantity and amount.

- Defined in: [Match line items one to one](score-extraction-by-field.md#match-line-items-one-to-one)
- Address: https://rollingedition.com/concepts/document-parsing/line-item

## MaxSim

MaxSim is the score used in late-interaction search, where queries and documents keep one vector per token. For each query vector it takes the highest similarity to any document vector, then adds up those maxima.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/maxsim
- Defined in: [Late interaction on page images](retrieve-page-images.md#late-interaction-on-page-images)
- Address: https://rollingedition.com/concepts/document-parsing/maxsim

## missing value

A missing value, in document extraction, is an error in which the correct answer has a value for a field and the system returned none. In data work generally, it means any empty entry in a dataset.

- Also: missing field
- Contrasts with: extra value
- Defined in: [A match rule for each field](score-extraction-by-field.md#a-match-rule-for-each-field)
- Address: https://rollingedition.com/concepts/document-parsing/missing-value

## NFKC

NFKC is a Unicode normalization form that replaces variant forms of characters, such as a ligature stored as one symbol, with the plain characters they stand for. Two texts that differ only in such forms then compare as equal.

- A kind of: https://rollingedition.com/concepts/search-and-recommendation/text-normalization
- Defined in: [Reading order and ligatures](read-born-digital-pdf.md#reading-order-and-ligatures)
- Address: https://rollingedition.com/concepts/document-parsing/nfkc

## null

Null is the marker for a field that holds no value, written null in JSON. Zero and an empty string are values, so null isn't the same as either.

- Also: optional key
- Contrasts with: required field
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/null

## optical character recognition

Optical character recognition (OCR) is turning the text in a picture, such as a scan or a photo of a page, into characters that a program can read. It works from pixels, so it can misread characters or miss them.

- Also: OCR
- Part of: route
- Contrasts with: text layer
- Implemented by: rapidocr 3.10.1
- Implemented by: tesserocr 2.13.0
- Defined in: [Detect, rotate, recognize](read-scans-with-ocr.md#detect-rotate-recognize)
- Address: https://rollingedition.com/concepts/document-parsing/ocr

## paired difference

A paired difference is the gap between two systems' scores, or two versions' of one system, on the same item, usually averaged over all the items. Because both versions face the same items, differences in how hard the items are cancel out.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/paired-difference
- Close to: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Close to: https://rollingedition.com/concepts/llm-evaluation/paired-difference
- Defined in: [Constrain decoding with a grammar](force-a-valid-schema.md#constrain-decoding-with-a-grammar)
- Address: https://rollingedition.com/concepts/document-parsing/paired-difference

## pool factor

The pool factor, in search that stores many vectors for each document, says roughly how many of them are merged into each stored vector. A factor of 2 keeps about half the vectors, and 4 about a quarter, which shrinks the index.

- Defined in: [The index size](retrieve-page-images.md#the-index-size)
- Address: https://rollingedition.com/concepts/document-parsing/pool-factor

## provenance

Provenance is the record of where a piece of data or an answer came from and how it was produced: its source, the steps that made it and when. It lets someone check the result or trace a mistake back.

- True for: docling-core 2.110.0
- Part of: DoclingDocument
- Close to: https://rollingedition.com/concepts/data-governance/provenance
- Defined in: [The DoclingDocument](recover-layout-and-tables.md#the-docling-document)
- Address: https://rollingedition.com/concepts/document-parsing/provenance

## Recall at five

Recall at five (recall@5) is the share of all the documents relevant to a query that appear in its first five results, usually averaged over queries. It measures how much was found, not how well those five are ordered.

- Also: recall@5
- Close to: https://rollingedition.com/concepts/search-and-recommendation/recall-at-k
- Defined in: [One model, two inputs](retrieve-page-images.md#one-model-two-inputs)
- Address: https://rollingedition.com/concepts/document-parsing/recall-at-five

## required field

A required field is one that must hold a value for a record to be valid, such as an invoice's total. In JSON Schema, required means less: the field has to be present, and whether it may be null is a separate rule.

- Also: required key
- Comes before: invalid reply
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/required-field

## retry loop

A retry loop is code that repeats a failed request until it succeeds or a set limit is reached. With a language model, it can send the invalid reply back with the error message, so that the model can correct it.

- True for: instructor 1.18.0
- Contrasts with: constrained decoding
- Implemented by: instructor 1.18.0
- Defined in: [Validate and retry with Instructor](force-a-valid-schema.md#validate-and-retry-with-instructor)
- Address: https://rollingedition.com/concepts/document-parsing/retry-loop

## route

In this book, a route is one way to get fields out of a document, made of three choices: how the page is read, which model answers, and which decoding method controls how the model writes its reply.

- Comes before: router
- Defined in: [The rough pipeline](receipt-to-checked-fields.md#the-rough-pipeline)
- Address: https://rollingedition.com/concepts/document-parsing/route

## router

A router is the part of a system that looks at each input, such as a message or a document, and sends it to one of several handlers: a model, a processing pipeline, a team or a person.

- Computed from: document accuracy
- Defined in: [Route with triage](choose-a-route.md#route-with-triage)
- Address: https://rollingedition.com/concepts/document-parsing/router

## scanned document

A scanned document is a file of page pictures made by a scanner, so its words are shapes in an image and not characters that a program can read. Unless the file also has a text layer, text recognition has to turn them into characters first.

- Comes before: triage
- Defined in: [Triage the inbox](read-born-digital-pdf.md#triage-the-inbox)
- Address: https://rollingedition.com/concepts/document-parsing/scanned-document

## skipping extraction

In this book, skipping extraction means indexing a picture of each page for search instead of the text that parsing writes out. Charts and layout that the text would lose then stay in what is searched.

- Also: skip extraction
- Contrasts with: optical character recognition
- Defined in: [When to skip extraction](retrieve-page-images.md#when-to-skip-extraction)
- Address: https://rollingedition.com/concepts/document-parsing/skipping-extraction

## TableFormer

TableFormer is a model that recovers the structure of a table from its picture: where the rows, columns, headers and merged cells are. The open-source parser Docling uses it to read the tables in PDFs.

- True for: docling-ibm-models 4.0.5
- Defined in: [Table structure](recover-layout-and-tables.md#table-structure)
- Address: https://rollingedition.com/concepts/document-parsing/tableformer

## text layer

A text layer is the text stored in a PDF as characters with positions on the page, and not as part of a picture. A program can read it directly, while a scan without one needs text recognition first.

- Comes before: born-digital
- Comes before: hidden text
- Comes before: scanned document
- Defined in: [The rough pipeline](receipt-to-checked-fields.md#the-rough-pipeline)
- Address: https://rollingedition.com/concepts/document-parsing/text-layer

## triage

Triage, in document processing, is a first check that sorts incoming files by how each should be handled, such as separating PDFs that already hold text from scans that need text recognition. Each file then goes to a method that suits it.

- True for: pdfplumber 0.11.11
- Defined in: [Triage the inbox](read-born-digital-pdf.md#triage-the-inbox)
- Address: https://rollingedition.com/concepts/document-parsing/triage

## untrusted file

An untrusted file is one from a source that a system doesn't control, such as an invoice sent by a supplier. It may be far larger or slower to read than expected, or made to cause harm, so a program should limit what it spends on reading it.

- Defined in: [Limit untrusted files](keep-the-pipeline-right.md#limit-untrusted-files)
- Address: https://rollingedition.com/concepts/document-parsing/untrusted-file

## wrong value

A wrong value, in document extraction, is an error in which the system returned a value for a field and the correct answer has a different one.

- Also: wrong field
- Contrasts with: invalid reply
- Defined in: [A match rule for each field](score-extraction-by-field.md#a-match-rule-for-each-field)
- Address: https://rollingedition.com/concepts/document-parsing/wrong-value
