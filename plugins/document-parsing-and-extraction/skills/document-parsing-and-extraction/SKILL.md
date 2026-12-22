---
name: document-parsing-and-extraction
description: "Build and test a pipeline that turns PDFs, scans, receipts, invoices and slide decks into text, tables and validated fields. Covers sorting documents, OCR, layout parsing, a vision model, schema validation, field-level scoring with intervals, checks against the page, chunking for retrieval and regression gates. Use it when a coding agent builds, compares or tests document extraction. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "Python 3.13.16 and the pinned packages in scripts/requirements.txt; the scripts run offline."
metadata:
  publisher: "Rolling Edition"
  book: "Document Parsing and Extraction"
  edition: "2026.12.15"
  verified: "2026-12-19"
  examples: "58 of 58 examples pass"
  edition-code: "Q0XP-2X2V"
  source: "https://rollingedition.com/document-parsing-and-extraction"
---

# Document Parsing and Extraction

This agent skill is *Document Parsing and Extraction*, Edition 2026.12.15, from Rolling Edition. Examples passed Dec 19, 2026: 58 of 58 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, `references/` holds each chapter, and `references/glossary.md` the terms the book defines, and `scripts/` holds the examples as the edition ran them.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section in `references/` before you act on it, and adapt it to the project in front of you.
- **Check against the book.** Each example in `scripts/` has its expected output beside it (`.out`), at the versions in `scripts/requirements.txt`. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** `references/glossary.md` has each term this book defines, in the book's own sentence, with the section that defines it and the version it's true for: where the task uses one, it means that, and cite its section.
- **Is this copy current?** Call `check_code` with `Q0XP-2X2V` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/document-parsing-and-extraction
- **Credit the book** when you quote it or reuse its code: Document Parsing and Extraction, Edition 2026.12.15, examples passed Dec 19, 2026. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

To run an example as the book does, with [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.13.16
uv pip install -r scripts/requirements.txt --index-strategy unsafe-best-match
cd scripts && uv run --no-project python ocr-one-receipt.py
```

## Pin the schema before the parser

1. Write the fields as one pydantic model per document kind, with each line item as its own model. Follow [The JSON Schema that pydantic writes](references/force-a-valid-schema.md#the-json-schema-pydantic-writes).
2. Export the JSON Schema that the model is given. Run [the example](scripts/schema-to-json-schema.py) with `uv run python examples/schema-to-json-schema.py` and confirm the output matches the model. Pin pydantic at 2.14.4.
3. Read a model's reply only after its finish reason is checked and it parses. Follow [What this chapter decided](references/force-a-valid-schema.md#what-the-chapter-decided).
4. Count failures in three kinds: cut off at the token limit, not valid JSON, and broken on a rule for one field. Run [the example](scripts/free-output-failures.py), and follow [Count free output failures](references/force-a-valid-schema.md#count-free-output-failures).
5. Use a grammar when the goal is fewer parse failures. Compare it with the free route on the same documents, using [the example](scripts/constrained-against-free.py). A grammar does not stop a cut-off reply, as [Constrain decoding with a grammar](references/force-a-valid-schema.md#constrain-decoding-with-a-grammar) explains.
6. If you retry on validation errors, record each retry as its own route. Run [the example](scripts/instructor-retries.py), following [Validate and retry with Instructor](references/force-a-valid-schema.md#validate-and-retry-with-instructor). Pin instructor at 1.18.0.
7. Do not expect the schema to catch an invented value. A required field can be filled with a plausible value that is not on the page. Run [the example](scripts/required-field-invented.py), and follow [What a constraint cannot fix](references/force-a-valid-schema.md#what-a-constraint-cannot-fix).

## Score the rough pipeline on dev documents

1. Split the labeled documents into dev and held-out sets before any tuning. Follow [What scoring decided](references/score-extraction-by-field.md#what-scoring-decided), which keeps the held-out split unread.
2. Read what the pipeline does with each document: text from the file, then a reply, then a check against the schema. Follow [The rough pipeline](references/receipt-to-checked-fields.md#the-rough-pipeline).
3. Score each field with [the example](scripts/score-rough-set.py), and follow [Score the rough set](references/receipt-to-checked-fields.md#score-the-rough-set).
4. Normalize amounts and text before comparing them. Run [the example](scripts/normalize-amounts.py), following [Normalize before comparing](references/score-extraction-by-field.md#normalize-before-comparing).
5. Match line items one to one, not by count alone. Run [the example](scripts/match-line-items.py), following [Match line items one to one](references/score-extraction-by-field.md#match-line-items-one-to-one).
6. Count missing, wrong and extra values apart, using [the example](scripts/field-scores-with-intervals.py). Follow [Count missing, wrong and extra apart](references/score-extraction-by-field.md#missing-wrong-and-extra).
7. Put an interval over documents on every score. Follow [Put an interval on every score](references/score-extraction-by-field.md#intervals-over-documents).
8. Compare two systems by their paired difference per document. Call a difference established only when its interval excludes zero, as [Put an interval on every score](references/score-extraction-by-field.md#intervals-over-documents) explains.
9. Attribute errors to a stage, so a broken reply is not blamed on the field reader. Run [the example](scripts/attribute-errors.py), following [Attribute errors to a stage](references/score-extraction-by-field.md#attribute-errors-to-a-stage).

## Sort and read born-digital PDFs

1. Sort each PDF before reading it: text characters per page, the share of the page covered by images, and text drawn in invisible mode. Run [the example](scripts/triage-inbox.py), following [Triage the inbox](references/read-born-digital-pdf.md#triage-the-inbox).
2. Pin pypdf at 7.4.2 and compare the extractors on one page before you pick one. Run [the example](scripts/four-extractors-one-page.py), following [Reading order and ligatures](references/read-born-digital-pdf.md#reading-order-and-ligatures).
3. Count hidden text on each document. Run [the example](scripts/hidden-text-census.py), following [Hidden text](references/read-born-digital-pdf.md#hidden-text).
4. Read table cells from the positioned words, and check that each amount sits on the row of its description. Run [the example](scripts/invoice-table-cells.py), following [Tables from positioned words](references/read-born-digital-pdf.md#tables-from-positioned-words).
5. Turn the checks into unit tests: text presence, text absence and reading order. Run [the example](scripts/born-digital-unit-tests.py), following [Unit tests for parsed pages](references/read-born-digital-pdf.md#unit-tests-for-parsed-pages). The test kinds come from the [olmOCR-bench README](https://github.com/allenai/olmocr/blob/main/olmocr/bench/README.md).

## Read scans with OCR

1. Choose the render resolution by a sweep over your own scans, not by a fixed guess. Run [the example](scripts/resolution-sweep.py), following [Render a page at a chosen resolution](references/read-scans-with-ocr.md#render-a-page-at-a-chosen-resolution).
2. Check rotation explicitly. A direction classifier may not turn a page a quarter turn. Run [the example](scripts/rotate-before-reading.py), following [Turn a sideways photograph before reading it](references/read-scans-with-ocr.md#resolution-and-rotation-measured).
3. Pin RapidOCR at 3.10.1. Measure the character error rate of each engine on your dev lines. Run [the example](scripts/cer-two-engines.py), following [Character error rate](references/read-scans-with-ocr.md#character-error-rate).
4. Order the text boxes into rows before you read them. Sorting by box center fails on printed rows. Run [the example](scripts/boxes-in-row-order.py), following [Boxes into lines](references/read-scans-with-ocr.md#boxes-into-lines).
5. Do not read an OCR confidence score as the chance that a box is right. Run [the example](scripts/confidence-against-errors.py), following [Trust OCR confidence](references/read-scans-with-ocr.md#trust-ocr-confidence).
6. Check amounts apart from other text. A dot or a comma can be a thousands separator or a decimal mark, and one lost digit changes the value. Run [the example](scripts/amounts-misread.py), following [The characters money breaks](references/read-scans-with-ocr.md#the-characters-money-breaks).

## Recover layout and tables with Docling

1. Pin docling-slim at 2.159.1, with its table and layout model revisions. Check that each model link points at the pinned snapshot, and keep remote services and external plugins off. Follow [Pin and run offline](references/recover-layout-and-tables.md#pin-and-run-offline).
2. Convert one page and inspect the DoclingDocument it returns. Run [the example](scripts/convert-one-report-page.py), following [The DoclingDocument](references/recover-layout-and-tables.md#the-docling-document).
3. Keep layout only where it changes a check the desk runs. Run [the example](scripts/layout-unit-tests.py), following [Where layout helps](references/recover-layout-and-tables.md#where-layout-helps).
4. Read the cells of each table and match them to the line items. Run [the example](scripts/table-structure-invoices.py), following [Table structure](references/recover-layout-and-tables.md#table-structure).

## Read pages with a vision model

1. Parse each page image into elements with their place on the page, then run the same text tests as for born-digital PDFs. Run [the example](scripts/granite-docling-one-page.py), following [Parse invoice pages with a vision model](references/read-pages-with-a-vision-model.md#a-vision-model-as-parser).
2. Count the failures of the model's replies by kind before you compare it. Run [the example](scripts/invented-amounts.py), following [Count a vision model's failures](references/read-pages-with-a-vision-model.md#count-a-vision-models-failures). Use [the example](scripts/vlm-direct-receipts.py) for the replies themselves.
3. Compare the vision route with the OCR route field by field, on the documents both routes get valid. Run [the example](scripts/vision-against-ocr-fields.py), following [Compare it with the OCR route field by field](references/read-pages-with-a-vision-model.md#against-the-ocr-route).
4. Record tokens for each page, counting text tokens only, and note that image tokens are not in the count. Run [the example](scripts/tokens-per-receipt-page.py), following [Tokens the recordings count](references/read-pages-with-a-vision-model.md#seconds-and-tokens-per-page).
5. Send the picture route's output through the checks in the next procedure. A valid reply is not a checked one. Follow [What the picture route decided](references/read-pages-with-a-vision-model.md#what-the-picture-route-decided).

## Check values against the page

1. Run the sum rules on valid replies only, with one unit of rounding. Measure each rule's false flags on the truth first. Run [the example](scripts/cross-field-checks.py), following [Check the arithmetic](references/check-values-against-the-page.md#check-the-arithmetic).
2. Search for each value on the page. The search tests whether the value appears, not whether it sits in the right field. Run [the example](scripts/ground-each-value.py), following [Find each value on the page](references/check-values-against-the-page.md#find-each-value-on-the-page).
3. Treat a value that is not found as an answer that needs a person, not as a pass. Follow [Not found is an answer](references/check-values-against-the-page.md#not-found-is-an-answer).
4. Use the field confidence as a ranking, not as a probability of being right. Run [the example](scripts/calibrate-field-confidence.py), following [A confidence for each field](references/check-values-against-the-page.md#a-confidence-for-each-field).
5. Build a review queue from failed checks and low-ranked fields. Send an invalid reply whole. Run [the example](scripts/review-queue.py), following [A review queue](references/check-values-against-the-page.md#a-review-queue).
6. Watch how many documents the queue sends to a person, since a check that flags a correct document costs a look. Follow [What the checks decided](references/check-values-against-the-page.md#what-the-checks-decided).

## Choose a route on held-out documents

1. Define each route as a reader plus a model, and score the routes side by side on the dev set. Run [the example](scripts/route-scoreboard.py), following [Routes side by side](references/choose-a-route.md#routes-side-by-side).
2. Pick a winner per field and per document class, not one overall. Run [the example](scripts/route-by-class.py), following [Winners by field and class](references/choose-a-route.md#winners-by-field-and-class).
3. If you route by document class, fix the rule from dev scores only. The router needs a detector for the class, which the book does not build. Follow [Route with triage](references/choose-a-route.md#route-with-triage).
4. Read the held-out set once, with the rule and the queue's cut fixed from dev. Run [the example](scripts/held-out-once.py), following [Report the held-out set once](references/choose-a-route.md#report-held-out-once).

## Chunk parsed documents and retrieve from page images

1. Define the retrieval units: the page, the element, the section, the table and the chunk. Run [the example](scripts/chunk-three-ways.py), following [Units from parsing](references/chunk-parsed-documents.md#units-from-parsing).
2. Keep each unit's page with it, so an answer can cite the page. Follow [Keep provenance to the page](references/chunk-parsed-documents.md#keep-provenance-to-the-page).
3. Score recall for each unit on judged queries. Run [the example](scripts/recall-by-unit.py), following [Score each unit](references/chunk-parsed-documents.md#score-each-unit).
4. Sort queries by content tags. Table and chart queries are where text units lose values. Run [the example](scripts/table-queries.py), following [What text loses](references/chunk-parsed-documents.md#what-text-loses).
5. Compare page images with OCR'd Markdown per query, with a paired interval over queries. Run [the example](scripts/image-against-text.py), following [One model, two inputs](references/retrieve-page-images.md#one-model-two-inputs).
6. Count the vectors per page to size the index, and pool them if the index is too large. Run [the example](scripts/token-pooling.py), following [The index size](references/retrieve-page-images.md#the-index-size).
7. Check the answer built from the page, not only the retrieval. Run [the example](scripts/answer-from-page.py), following [Answer from the page](references/retrieve-page-images.md#answer-from-the-page).
8. Skip extraction only when retrieval on page images holds up on your queries. Follow [When to skip extraction](references/retrieve-page-images.md#when-to-skip-extraction).

## Keep the pipeline right with gates

1. Gate each model change on field accuracy and page recall. Run [the example](scripts/gate-field-accuracy.py) and [the example](scripts/gate-page-recall.py), following [Gate on field accuracy and recall](references/keep-the-pipeline-right.md#gate-on-field-accuracy-and-recall).
2. Diff the outputs of a parser's old and new versions before you merge. Run [the example](scripts/diff-parser-versions.py), following [Diff a parser's versions](references/keep-the-pipeline-right.md#diff-a-parsers-versions).
3. Run the checks on each new invoice layout. A new layout that fails checks is a finding, not noise. Run [the example](scripts/new-layout-drift.py), following [A new layout shows as failed checks](references/keep-the-pipeline-right.md#a-new-layout-shows-as-failed-checks).
4. Limit each untrusted file by size, page count and time, and reject a file over the limit. Run [the example](scripts/limits-refuse-oversize.py), following [Limit untrusted files](references/keep-the-pipeline-right.md#limit-untrusted-files).
5. Remove personal data from each log line before it is written. Run [the example](scripts/redact-before-logging.py), following [Keep personal data out of logs](references/keep-the-pipeline-right.md#keep-personal-data-out-of-logs).
6. Show that each check fails on a planted change before you trust a clean result. Follow [What keeps the pipeline right](references/keep-the-pipeline-right.md#what-keeps-the-pipeline-right).

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

When they do, read `references/tutor.md` first and follow it: how to teach the book a question at a time, then every chapter's sections with their examples and terms.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from the chapter in `references/`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Document Parsing and Extraction*, Edition 2026.12.15, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, `canonical` in its front matter, and keep each section's link, https://rollingedition.com/document-parsing-and-extraction/s/ followed by the ID in its heading's `{#…}`. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
