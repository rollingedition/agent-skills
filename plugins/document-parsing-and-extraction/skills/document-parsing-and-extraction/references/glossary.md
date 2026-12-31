---
title: "Glossary"
book: "Document Parsing and Extraction"
edition: "2026.12.20"
canonical: "https://rollingedition.com/document-parsing-and-extraction/glossary"
---

# Glossary of *Document Parsing and Extraction*

The 42 terms this book defines, as Edition 2026.12.20 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/document-parsing-and-extraction/glossary

## bootstrap

The interval here is a 95% percentile bootstrap over documents, which follows the companion book Evaluating LLM Applications, chapter 8: we draw the documents with replacement, 2,000 times, take the mean of each draw, and report the 2.5th and 97.5th percentiles of those means.

- A kind of: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap
- Close to: https://rollingedition.com/concepts/search-and-recommendation/bootstrap
- Close to: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval
- Defined in: [Put an interval on every score](score-extraction-by-field.md#intervals-over-documents)
- Address: https://rollingedition.com/concepts/document-parsing/bootstrap

## born-digital

A born-digital document has a text layer and no large image over it.

- Comes before: triage
- Contrasts with: scanned document
- Defined in: [Triage the inbox](read-born-digital-pdf.md#triage-the-inbox)
- Address: https://rollingedition.com/concepts/document-parsing/born-digital

## character error rate

The character error rate, or CER, is the number of edits needed to turn what the engine read into what the page printed, divided by the number of characters printed.

- Also: CER
- Measured from: optical character recognition
- Computed from: https://rollingedition.com/concepts/search-and-recommendation/edit-distance
- Defined in: [Character error rate](read-scans-with-ocr.md#character-error-rate)
- Address: https://rollingedition.com/concepts/document-parsing/character-error-rate

## confidence for each field

A confidence for each field ranks the fields, so that a queue can send the least certain ones to a person.

- Computed from: optical character recognition
- Computed from: https://rollingedition.com/concepts/large-language-models/log-probability
- Contrasts with: https://rollingedition.com/concepts/artificial-intelligence/calibrated
- Defined in: [A confidence for each field](check-values-against-the-page.md#a-confidence-for-each-field)
- Address: https://rollingedition.com/concepts/document-parsing/confidence-for-each-field

## constrained decoding

Constrained decoding means the model may choose only tokens that keep the reply valid against a grammar.

- Part of: route
- Contrasts with: free decoding
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/constrained-decoding

## content stream

A PDF file is a set of pages, and each page is drawn by a content stream: a list of operators that place text, paths and images at positions on the page.

- Comes before: text layer
- Comes before: triage
- Defined in: [What a PDF holds](read-born-digital-pdf.md#what-a-pdf-holds)
- Address: https://rollingedition.com/concepts/document-parsing/content-stream

## detector

A detector finds the regions of the page that hold text and draws a box around each one.

- Part of: optical character recognition
- Defined in: [Detect, rotate, recognize](read-scans-with-ocr.md#detect-rotate-recognize)
- Address: https://rollingedition.com/concepts/document-parsing/detector

## DoclingDocument

The DoclingDocument is a tree of elements.

- True for: docling-core 2.110.0
- Computed from: TableFormer
- Computed from: text layer
- Comes before: DocTags
- Defined in: [The DoclingDocument](recover-layout-and-tables.md#the-docling-document)
- Address: https://rollingedition.com/concepts/document-parsing/docling-document

## DocTags

DocTags, a markup that records each element with its content and its location

- Defined in: [Parse invoice pages with a vision model](read-pages-with-a-vision-model.md#a-vision-model-as-parser)
- Address: https://rollingedition.com/concepts/document-parsing/doctags

## document accuracy

Document accuracy is the share of scored fields that are right on each document, averaged over the documents.

- Defined in: [Put an interval on every score](score-extraction-by-field.md#intervals-over-documents)
- Address: https://rollingedition.com/concepts/document-parsing/document-accuracy

## extra value

An extra value is a value the truth does not have under that field.

- Contrasts with: wrong value
- Defined in: [Count missing, wrong and extra apart](score-extraction-by-field.md#missing-wrong-and-extra)
- Address: https://rollingedition.com/concepts/document-parsing/extra-value

## free decoding

Free decoding means nothing constrains the output: the prompt describes a JSON reply, and the model may write any token.

- Part of: route
- Close to: https://rollingedition.com/concepts/large-language-models/free-decoding
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/free-decoding

## gate

A gate is a rule that stops a change from merging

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

A grammar is a set of rules for which tokens may come next, so it changes what the model can write, not what it should write.

- Comes before: constrained decoding
- The same as: https://rollingedition.com/concepts/prompt-engineering/grammar
- Defined in: [Constrain decoding with a grammar](force-a-valid-schema.md#constrain-decoding-with-a-grammar)
- Address: https://rollingedition.com/concepts/document-parsing/grammar

## held-out set

The held-out set is the share of documents kept out of every choice: no rule or cut is set on it, and it is read only for the book's final check.

- Contrasts with: https://rollingedition.com/concepts/llm-evaluation/dev
- The same as: https://rollingedition.com/concepts/model-evaluation/held-out-set
- The same as: https://rollingedition.com/concepts/prompt-engineering/held-out
- Close to: https://rollingedition.com/concepts/llm-evaluation/held-out
- Defined in: [Report the held-out set once](choose-a-route.md#report-held-out-once)
- Address: https://rollingedition.com/concepts/document-parsing/held-out-set

## hidden text

Hidden text is text in a born-digital PDF's text layer that the page does not show.

- Defined in: [Hidden text](read-born-digital-pdf.md#hidden-text)
- Address: https://rollingedition.com/concepts/document-parsing/hidden-text

## image tokens

Image tokens are the units the model's processor makes from the picture before the text is read

- Part of: https://rollingedition.com/concepts/llm-observability/input-tokens
- Defined in: [Tokens the recordings count](read-pages-with-a-vision-model.md#seconds-and-tokens-per-page)
- Address: https://rollingedition.com/concepts/document-parsing/image-tokens

## interval

an interval says how far the score could move from one sample to another

- Comes before: bootstrap
- Close to: https://rollingedition.com/concepts/artificial-intelligence/interval
- Close to: https://rollingedition.com/concepts/llm-observability/interval
- Defined in: [Put an interval on every score](score-extraction-by-field.md#intervals-over-documents)
- Address: https://rollingedition.com/concepts/document-parsing/interval

## invalid reply

If the reply does not parse, or it breaks the schema, the reply is invalid

- Comes before: retry loop
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/invalid-reply

## late interaction

Late interaction keeps one vector per token instead and postpones the comparison until a query arrives.

- Comes before: MaxSim
- Comes before: pool factor
- Comes before: skipping extraction
- The same as: https://rollingedition.com/concepts/search-and-recommendation/late-interaction
- Defined in: [Late interaction on page images](retrieve-page-images.md#late-interaction-on-page-images)
- Address: https://rollingedition.com/concepts/document-parsing/late-interaction

## layout model

A layout model first draws a box around each block on the page and gives it a label, such as a section header, a text block, a list item, a table or a footnote.

- Comes before: DoclingDocument
- Comes before: TableFormer
- Defined in: [Docling's standard pipeline](recover-layout-and-tables.md#doclings-standard-pipeline)
- Address: https://rollingedition.com/concepts/document-parsing/layout-model

## line item

A line item is a description and an amount

- Defined in: [Match line items one to one](score-extraction-by-field.md#match-line-items-one-to-one)
- Address: https://rollingedition.com/concepts/document-parsing/line-item

## MaxSim

MaxSim is the score in which each query vector finds its best match among the page's vectors and the best matches are added up (the Primer's MaxSim).

- The same as: https://rollingedition.com/concepts/search-and-recommendation/maxsim
- Defined in: [Late interaction on page images](retrieve-page-images.md#late-interaction-on-page-images)
- Address: https://rollingedition.com/concepts/document-parsing/maxsim

## missing value

When the truth has a value and the reply has none, the field is missing.

- Also: missing field
- Contrasts with: extra value
- Defined in: [A match rule for each field](score-extraction-by-field.md#a-match-rule-for-each-field)
- Address: https://rollingedition.com/concepts/document-parsing/missing-value

## NFKC

Each text is folded with NFKC, a Unicode normalization that maps compatibility characters, such as ligatures, to the plain letters they stand for.

- A kind of: https://rollingedition.com/concepts/search-and-recommendation/text-normalization
- Defined in: [Reading order and ligatures](read-born-digital-pdf.md#reading-order-and-ligatures)
- Address: https://rollingedition.com/concepts/document-parsing/nfkc

## null

An optional field holds null, and null means one thing only: the value is not on the document.

- Also: optional key
- Contrasts with: required field
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/null

## optical character recognition

An optical character recognition (OCR) engine reads the text in a page image: a detector finds the text regions, a direction classifier turns any upside-down region, and a recognizer reads each one.

- Also: OCR
- Part of: route
- Contrasts with: text layer
- Implemented by: rapidocr 3.10.1
- Implemented by: tesserocr 2.13.0
- Defined in: [Detect, rotate, recognize](read-scans-with-ocr.md#detect-rotate-recognize)
- Address: https://rollingedition.com/concepts/document-parsing/ocr

## paired difference

Each document gives one difference, constrained minus free, in whether its reply is valid, and the mean of those differences is the paired difference.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/paired-difference
- Close to: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Close to: https://rollingedition.com/concepts/llm-evaluation/paired-difference
- Defined in: [Constrain decoding with a grammar](force-a-valid-schema.md#constrain-decoding-with-a-grammar)
- Address: https://rollingedition.com/concepts/document-parsing/paired-difference

## pool factor

The pool factor says how many page vectors are merged into each stored vector: factor 2 keeps about half of them, and factor 4 about a quarter.

- Defined in: [The index size](retrieve-page-images.md#the-index-size)
- Address: https://rollingedition.com/concepts/document-parsing/pool-factor

## provenance

An element's page number and box are its provenance.

- True for: docling-core 2.110.0
- Part of: DoclingDocument
- Close to: https://rollingedition.com/concepts/data-governance/provenance
- Defined in: [The DoclingDocument](recover-layout-and-tables.md#the-docling-document)
- Address: https://rollingedition.com/concepts/document-parsing/provenance

## Recall at five

Recall at five is the share of a query's relevant pages that land in the top five (the Primer's recall at k).

- Also: recall@5
- Close to: https://rollingedition.com/concepts/search-and-recommendation/recall-at-k
- Defined in: [One model, two inputs](retrieve-page-images.md#one-model-two-inputs)
- Address: https://rollingedition.com/concepts/document-parsing/recall-at-five

## required field

A required field must hold a value.

- Also: required key
- Comes before: invalid reply
- Defined in: [Ask a model for fields](receipt-to-checked-fields.md#ask-a-model-for-fields)
- Address: https://rollingedition.com/concepts/document-parsing/required-field

## retry loop

The retry loop sends a failed reply back with pydantic's error message and asks again, until a reply validates or the caller's limit runs out.

- True for: instructor 1.18.0
- Contrasts with: constrained decoding
- Implemented by: instructor 1.18.0
- Defined in: [Validate and retry with Instructor](force-a-valid-schema.md#validate-and-retry-with-instructor)
- Address: https://rollingedition.com/concepts/document-parsing/retry-loop

## route

A way to read the page, a model and a decoding, joined together, make a route.

- Comes before: router
- Defined in: [The rough pipeline](receipt-to-checked-fields.md#the-rough-pipeline)
- Address: https://rollingedition.com/concepts/document-parsing/route

## router

A router is a rule that reads a document's class and sends it to one route.

- Computed from: document accuracy
- Defined in: [Route with triage](choose-a-route.md#route-with-triage)
- Address: https://rollingedition.com/concepts/document-parsing/router

## scanned document

A scanned document is a page image with no text layer.

- Comes before: triage
- Defined in: [Triage the inbox](read-born-digital-pdf.md#triage-the-inbox)
- Address: https://rollingedition.com/concepts/document-parsing/scanned-document

## skipping extraction

Skipping extraction means indexing the page image instead of the text that parsing writes out.

- Also: skip extraction
- Contrasts with: optical character recognition
- Defined in: [When to skip extraction](retrieve-page-images.md#when-to-skip-extraction)
- Address: https://rollingedition.com/concepts/document-parsing/skipping-extraction

## TableFormer

TableFormer, the accurate variant used here, predicts each table's cells from the table's image.

- True for: docling-ibm-models 4.0.5
- Defined in: [Table structure](recover-layout-and-tables.md#table-structure)
- Address: https://rollingedition.com/concepts/document-parsing/tableformer

## text layer

A born-digital PDF stores its characters with their positions on the page, and that stored set of characters is the text layer.

- Comes before: born-digital
- Comes before: hidden text
- Comes before: scanned document
- Defined in: [The rough pipeline](receipt-to-checked-fields.md#the-rough-pipeline)
- Address: https://rollingedition.com/concepts/document-parsing/text-layer

## triage

Triage sorts each document as born-digital or scanned, from two things it reads on each page with pdfplumber: the number of text characters on the page, and the share of the page the largest image covers.

- True for: pdfplumber 0.11.11
- Defined in: [Triage the inbox](read-born-digital-pdf.md#triage-the-inbox)
- Address: https://rollingedition.com/concepts/document-parsing/triage

## untrusted file

An untrusted file, such as an invoice from a supplier, is one whose page count, size and reading time the pipeline cannot vouch for, so it must reject the file or stop reading it.

- Defined in: [Limit untrusted files](keep-the-pipeline-right.md#limit-untrusted-files)
- Address: https://rollingedition.com/concepts/document-parsing/untrusted-file

## wrong value

When both have values and the values differ, the field is wrong.

- Also: wrong field
- Contrasts with: invalid reply
- Defined in: [A match rule for each field](score-extraction-by-field.md#a-match-rule-for-each-field)
- Address: https://rollingedition.com/concepts/document-parsing/wrong-value
