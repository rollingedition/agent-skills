---
title: "Document Parsing and Extraction"
chapter: "Read scans and photos with OCR"
chapter_id: read-scans-with-ocr
book: document-parsing-and-extraction
edition: 2027.01.2
verified: 2027-01-01
edition_code: KA5Q-3D4V
canonical: https://rollingedition.com/document-parsing-and-extraction/read-scans-with-ocr
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Read scans and photos with OCR,” chapter 5 of Document Parsing and Extraction, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/document-parsing-and-extraction/read-scans-with-ocr. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Read scans and photos with OCR

A scan or a photograph has no text layer, so an [OCR](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#read-a-receipt-with-ocr) engine has to supply its text, and how much of that text is right depends on the size the page is read at. We score the engine's text against the printed rows it came from, and decide how far a word's confidence score is worth trusting. Every example reads the [dev](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#what-this-chapter-decided) receipts, which are CORD's photographs of printed receipts, and we use them as stand-ins for the field offices' expenses. Every number here says how the engines do on that set; [chapter 2](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/02-score-extraction-by-field.md#intervals-over-documents) says how far a sample this size goes.

[Chapter 4](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/04-read-born-digital-pdf.md#triage-the-inbox) sorted the finance desk's inbox and found the scanned invoices. Chapter 1's rough pipeline reads its receipt photographs with RapidOCR and passes the text on to the model. This chapter measures how much of that text is right, which rows it misses, and how far the engine's own scores can be relied on for the words it gets wrong. It measures the receipt photographs because a photograph is the harder page image: light, angle and paper all vary. The scanned invoices go through the same engine. Their fields are scored with the other routes in chapter 9's [routes side by side](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/09-choose-a-route.md#routes-side-by-side).

## Detect, rotate, recognize {#detect-rotate-recognize}

Optical character recognition (OCR) is turning the text in a picture, such as a scan or a photo of a page, into characters that a program can read. It works from pixels, so it can misread characters or miss them. An OCR engine does this in three stages: it finds the regions that hold text, turns any that are upside down, and reads each one. RapidOCR is our default engine, pinned and licensed as [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#the-rough-pipeline) describes. This chapter runs it on onnxruntime at 1.32.0, which is published under MIT. The models ship inside the RapidOCR wheel.

The models belong to the PP-OCR family. The first PP-OCR paper gives the overall model size of that system, which is small enough to matter here: 3.5M for recognizing 6,622 Chinese characters and 2.8M for recognizing 63 alphanumeric symbols ([Du and colleagues, PP-OCR, arXiv preprint](https://arxiv.org/abs/2009.09941)). PP-OCRv3 later upgraded both the detection and the recognition model of PP-OCRv2 in nine aspects ([Li and colleagues, PP-OCRv3, arXiv preprint](https://arxiv.org/abs/2206.03001)). The pinned release's configuration loads the PP-OCRv6 small detector and recognizer, with the mobile v2.0 direction classifier, and its wheel bundles only those three models.

The engine runs one model for each stage, and the first is the detector. A detector, in text recognition, is the model that finds where text sits in an image and draws a box around each piece. It doesn't read the text: another model, the recognizer, does that. Between the two, a direction classifier tests whether each region's text is upside down, and turns it if so. The recognizer then reads the text in each box. The engine returns, for every box, its text, a score and its position. The rough pipeline joins those boxes into lines, as the boxes-into-lines section describes. This chapter's measurements use the boxes directly, because the measurement needs each box's position.

The pipeline does not turn the page for the engine. The classifier only tells upright text from upside-down text. It does nothing for a page turned a quarter. A photograph taken sideways reads badly, and the section on rotation measures how badly and how far a simple rule can recover it.

Tesseract is here as a second, older engine to measure against. We run it at page segmentation mode 6, which the Tesseract documentation describes as "Assume a single uniform block of text" ([Tesseract command-line usage](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html)). It reads with the tessdata_fast files for English and Indonesian, pinned to a commit that we record beside the files, and those files are Apache-2.0 licensed ([tessdata_fast repository](https://github.com/tesseract-ocr/tessdata_fast)). We ship both files in our examples data folder, so the Tesseract route runs offline. It is called through tesserocr at 2.13.0, which is published under the MIT license.

## Character error rate {#character-error-rate}

To say how wrong a reading is, compare what the engine read with what the page printed, and count the edits that turn one into the other. An edit is one character inserted, deleted or replaced. The character error rate (CER) measures the mistakes in text recognized from an image or from speech. It is the smallest number of characters to insert, delete or replace to turn the output into the correct text, divided by the number of characters in the correct text. Here the output is what the engine read, and the correct text is what the page printed. A CER of 6.2% means about six edits for every hundred printed characters. Because inserted characters count too, the rate can go above 1 (100%).

This chapter defines CER in our own metrics code. Spaces are removed from both sides before counting, so a line break or a column gap does not count as an error. The same score also measures a scan with an OCR layer, a page whose text an engine wrote earlier, against the page, so the desk has the choice of trusting that text or reading the page again.

The rate can be measured in two ways, and they answer different questions. A whole-page CER puts the whole page into one string and compares it with the whole printed page, so it counts the order the boxes are put in. A line-matched CER compares each printed row with the boxes that sit on it, so it measures whether each row was read correctly, and the order of rows does not enter. The headline number in this chapter is line-matched.

The pairing rule is short. Each OCR box is assigned to the one printed row it overlaps most. A box that overlaps no row is assigned to none. A printed row takes every box assigned to it, and its characters are compared with those boxes' text, read left to right. A row that gets no box counts all its characters as deletions. A box with no row counts all its characters as insertions.

Each box goes to one row only, so every character is counted once. A box that counted against two rows would have its characters counted twice, and the rate would rise for reasons that have nothing to do with the engine.

The printed rows come from CORD's annotations, and those split a printed row into segments: one for the item count, one for the name and one for the price. An OCR engine often reads the whole row as one box. The pairing therefore merges segments that share more than half the height of the shorter one into one printed row, so the row is the unit on both sides of the comparison. CORD's boxes are in the pixels of the source image, which is larger than the copy we ship, so our `lib` scales them to the copy before it pairs anything.

Example `cer-two-engines` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · rapidocr 3.10.1 · scipy 1.18.1 · tesserocr 2.13.0), passing in Edition 2027.01.2:

```python
"""Scores RapidOCR's text boxes on 20 dev receipts against CORD's printed rows, with each box paired to the row it overlaps
most. The point rests on the line-matched CER: each row is compared with the text of the boxes that sit on it, so the
order of the rows does not enter. Tesseract (PSM 6) uses the same pairing; its tessdata ships in the book, and a missing
file is named in the output."""
from lib import cases, ocr, metrics  # first: lib fixes the threads and seeds before RapidOCR loads

docs = cases.load_receipts("dev")[:20]  # dev receipts 0 to 19 in sorted order
print("receipts:", len(docs))
totals = {"ref_lines": 0, "ref_chars": 0, "edits": 0, "unpaired": 0, "unmatched": 0}
for doc in docs:
    ref = ocr.cord_rows(doc)
    hyp = ocr.ocr_text_boxes(doc["image_path"])
    result = metrics.line_matched_cer(ref, ocr.boxed(hyp))
    totals["ref_lines"] += len(ref)
    for key in ("ref_chars", "edits", "unpaired", "unmatched"):
        totals[key] += result[key]  # CER pools the counts over documents; it doesn't average the rates

print("reference lines (printed rows):", totals["ref_lines"])
print("reference characters:", totals["ref_chars"])
print("RapidOCR edits:", totals["edits"])
print("reference lines with no OCR box:", totals["unpaired"])
print("OCR boxes with no reference line:", totals["unmatched"])
print("RapidOCR line-matched CER:", f"{totals['edits'] / totals['ref_chars']:.1%}")
tesseract = ocr.tesseract_cer(docs)  # None when tessdata is missing, and the reason is printed
if tesseract is not None:
    print("Tesseract line-matched CER:", f"{tesseract[0]:.1%}")
```

Output:

```text
receipts: 20
reference lines (printed rows): 129
reference characters: 1746
RapidOCR edits: 109
reference lines with no OCR box: 0
OCR boxes with no reference line: 6
RapidOCR line-matched CER: 6.2%
Tesseract line-matched CER: 78.9%
```

That pairing runs on 20 dev receipts. They have 129 printed rows and 1746 characters between them.

RapidOCR gets most characters right when each box is compared with its own row: its line-matched CER is 6.2%. No printed row went unread (0 rows without a box), but 6 boxes fell on no printed row, and their characters count as insertions. Line-matched CER measures what the engine read, and the [boxes into lines](#boxes-into-lines) section measures what the order adds.

Tesseract's line-matched CER is 78.9%, far higher. This is Tesseract at one setting, with no preprocessing, on color photographs: its documentation advises binarizing and deskewing first, and this chapter tried neither, nor any other page segmentation mode. The number says how far apart the two engines are as run here, not how good Tesseract can be made.

Two engines are shown because they are far apart, and a weaker one shows what a poor fit looks like in the numbers: a high rate at every size, and rows that get no box at all. A desk that picks an engine from a published benchmark should see the gap on its own documents. We use RapidOCR as the default because, run as here, it makes under a tenth of Tesseract's errors on these receipts. Measure both on your own documents before you switch, in the same way.

## Boxes into lines {#boxes-into-lines}

The engine returns boxes with no order, so the pipeline has to impose one. The obvious order is a sort by box center, top to bottom and then left to right. On a receipt it fails: boxes on one printed row come out in the order of their small height differences, so the row is scrambled. On these receipts the whole page in center order scores 21.1%, against a line-matched rate of 6.2%.

The row join from [chapter 1](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/01-receipt-to-checked-fields.md#read-a-receipt-with-ocr) restores the order. It groups the boxes whose tops fall within half a line height of each other into one row, and it reads each row left to right. In that row order the whole page scores 5.5%, a little below the line-matched rate. This chapter gives no reason for that difference. So on a one-column receipt the join solves reading order, and the error that is left is recognition: which characters the engine read wrong.

Example `boxes-in-row-order` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Reads the same 20 dev receipts and compares the orders in which their boxes can be put into a page. The engine returns
boxes with no order, so the pipeline imposes one. A sort by box center scrambles each printed row; the row join of chapter 1
restores the order. The join keeps rows and loses columns, so a joined line can carry more than one printed row. The point
rests on the whole-page CER under each order, and on the joined lines that span more than one printed row."""
from lib import cases, ocr, metrics  # first: lib fixes the threads and seeds before RapidOCR loads


def owner(ref, box):
    """The printed row a box is paired with, as line_matched_cer pairs it; None when it overlaps no row."""
    best = max(range(len(ref)), key=lambda r: metrics.overlap_area(ref[r][1], box[2:]), default=None)
    return best if best is not None and metrics.overlap_area(ref[best][1], box[2:]) > 0 else None


docs = cases.load_receipts("dev")[:20]  # dev receipts 0 to 19 in sorted order
print("receipts:", len(docs))
ref_chars = edits = center_edits = row_edits = joined = spanning = 0
example = None
for doc in docs:
    ref = ocr.cord_rows(doc)
    boxes = ocr.ocr_text_boxes(doc["image_path"])
    result = metrics.line_matched_cer(ref, ocr.boxed(boxes))
    ref_chars += result["ref_chars"]
    edits += result["edits"]
    page_ref = metrics.without_spaces("".join(text for text, _ in ref))
    by_center = sorted(boxes, key=lambda t: ((t[3] + t[5]) / 2, t[2]))  # the plain sort by box center
    center_edits += metrics.edit_distance(page_ref, metrics.without_spaces("".join(t[0] for t in by_center)))
    rows = ocr.box_rows(boxes)  # the chapter 1 join's rows, each left to right
    row_edits += metrics.edit_distance(page_ref, metrics.without_spaces("".join(t[0] for r in rows for t in r)))
    for row in rows:
        printed = {owner(ref, box) for box in row} - {None}
        joined += 1
        spanning += len(printed) > 1
        if example is None and doc["id"] == "rcp-dev-0007" and len(printed) > 1:
            example = (" ".join(box[0] for box in row), len(printed))

print("RapidOCR line-matched CER:", f"{edits / ref_chars:.1%}")
print("whole-page CER, boxes sorted by center:", f"{center_edits / ref_chars:.1%}")
print("whole-page CER, boxes in row order:", f"{row_edits / ref_chars:.1%}")
print("joined lines:", joined)
print("joined lines spanning more than one printed row:", spanning)
if example is not None:
    print("rcp-dev-0007, joined line spanning printed rows:", example[0])
    print("printed rows on that joined line:", example[1])
```

Output:

```text
receipts: 20
RapidOCR line-matched CER: 6.2%
whole-page CER, boxes sorted by center: 21.1%
whole-page CER, boxes in row order: 5.5%
joined lines: 136
joined lines spanning more than one printed row: 2
rcp-dev-0007, joined line spanning printed rows: SubTotal: 63,636 epes
printed rows on that joined line: 2
```

The join keeps rows and loses columns. The run makes 136 joined lines from the 20 receipts, and 2 of them carry more than one printed row. The line that the rcp-dev-0007 receipt sends the model is one of those: it carries 2 printed rows, and the model reads it as one row.

The model gets lines, and the measurement uses boxes, so the measurement pairs the engine's boxes with the printed rows, not the joined lines, as the CER section describes. The join is right for the model's input, because a line is the unit a person and a model both read, and joining keeps that input short on long receipts. Where a page has columns and tables, its rows and columns carry the meaning, and that is where order costs most. [Chapter 6](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/06-recover-layout-and-tables.md#where-layout-helps) takes up that layout question.

## Render a page at a chosen resolution {#render-a-page-at-a-chosen-resolution}

An OCR engine reads pixels. A letter drawn in few pixels has fewer edges for the engine to tell apart from its neighbors, and the same letter drawn larger has more. Resizing a scan therefore changes what the engine has to work with. Shrinking a scan loses detail the engine cannot get back, even though RapidOCR scales every page to a working size of its own before it detects text. How small a file can go before characters are lost depends on the engine and the scans, so it has to be measured.

Example `resolution-sweep` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · rapidocr 3.10.1 · scipy 1.18.1 · tesserocr 2.13.0), passing in Edition 2027.01.2:

```python
"""Reads 10 dev receipts, the scans of this sweep, at four sizes: longest side 320, 480 and 640 pixels, and each receipt's
own size. Both engines read each size, and each is paired with CORD's printed rows as cer-two-engines pairs it. The point
rests on the line-matched CER at each size, and on the reference lines that get no OCR box. The sizes are a fixed LANCZOS
resize, the only change to the image."""
from lib import cases, ocr, metrics  # first: lib fixes the threads and seeds before the OCR engines load
from lib.figures import ACCENT, INK, MUTED, new_figure, save

SIZES = (320, 480, 640, None)  # longest side in pixels; None keeps each receipt's own size
LABELS = ("320 px", "480 px", "640 px", "own size")
ENGINES = {"RapidOCR": ocr.ocr_text_boxes, "Tesseract": ocr.tesseract_boxes}
docs = cases.load_receipts("dev")[:10]  # the 10 scans: dev receipts 0 to 9
print("scans in the sweep:", len(docs))

cers = {name: [] for name in ENGINES}
for name, read in ENGINES.items():
    for longest, label in zip(SIZES, LABELS):
        totals = {"ref_chars": 0, "edits": 0, "unpaired": 0}
        for doc in docs:
            orig_w, orig_h = doc["image"]["size"]
            image = ocr.scaled(doc["image_path"], longest or max(orig_w, orig_h))
            factor = image.size[0] / orig_w  # the reference boxes are in the original file's pixels
            ref = [(text, tuple(v * factor for v in box)) for text, box in ocr.cord_rows(doc)]
            result = metrics.line_matched_cer(ref, ocr.boxed(read(image)))
            for key in totals:
                totals[key] += result[key]
        cers[name].append(totals["edits"] / totals["ref_chars"])
        print(f"{name}, {label}, line-matched CER:", f"{cers[name][-1]:.1%}")
        print(f"{name}, {label}, reference lines with no OCR box:", totals["unpaired"])
    print(f"{name}, reference characters (the same at every size):", totals["ref_chars"])

fig, ax = new_figure()
for (name, values), color in zip(cers.items(), (ACCENT, INK)):
    ax.plot(range(len(SIZES)), values, marker="o", color=color, label=name)
ax.set_xticks(range(len(SIZES)), LABELS)
ax.set_xlabel("image size read")
ax.set_ylabel("line-matched CER")
ax.set_ylim(0, max(max(v) for v in cers.values()) * 1.2)
ax.axhline(0, color=MUTED, linewidth=0.8)
ax.legend()
save(fig, "cer-by-resolution")
```

Output:

```text
scans in the sweep: 10
RapidOCR, 320 px, line-matched CER: 20.6%
RapidOCR, 320 px, reference lines with no OCR box: 6
RapidOCR, 480 px, line-matched CER: 10.0%
RapidOCR, 480 px, reference lines with no OCR box: 1
RapidOCR, 640 px, line-matched CER: 8.5%
RapidOCR, 640 px, reference lines with no OCR box: 0
RapidOCR, own size, line-matched CER: 10.0%
RapidOCR, own size, reference lines with no OCR box: 0
RapidOCR, reference characters (the same at every size): 850
Tesseract, 320 px, line-matched CER: 98.2%
Tesseract, 320 px, reference lines with no OCR box: 54
Tesseract, 480 px, line-matched CER: 84.5%
Tesseract, 480 px, reference lines with no OCR box: 38
Tesseract, 640 px, line-matched CER: 80.4%
Tesseract, 640 px, reference lines with no OCR box: 18
Tesseract, own size, line-matched CER: 82.6%
Tesseract, own size, reference lines with no OCR box: 19
Tesseract, reference characters (the same at every size): 850
figure: figures/cer-by-resolution.svg
```

The sweep reads ten scans, the first ten dev receipts in sorted order, at four sizes. Each scan is resized so that its longer side is 320, 480 or 640 pixels, with a fixed LANCZOS filter. The fourth size keeps the file's own size. That resize is the only change to the image. RapidOCR then scales each one up to 736 pixels on its shorter side, as it does every page, so the sizes differ only in the detail they keep. Both engines read every size, and each read is scored against the printed rows as [character error rate](#character-error-rate) describes. The reference stays fixed across sizes: the same 850 reference characters are scored at every size, so the numbers differ only because the engine read differently.

Read the RapidOCR line first. Its line-matched CER falls from 20.6% at 320 pixels to 10.0% at 480 pixels, and after that it changes far less: 8.5% at 640 pixels and 10.0% at the file's own size.

Unread rows follow the same shape. There were 6 of them at 320 pixels, 1 at 480, and 0 at 640.

*Figure 5.1. Line-matched CER by image size for each engine.*

![Line-matched character error rate at four sizes, one line for RapidOCR and one for Tesseract: the RapidOCR line levels off from 480 pixels, and the Tesseract line stays high at every size](https://rollingedition.ai/books/document-parsing-and-extraction/2027.01.2/figures/cer-by-resolution.svg)

Figure 5.1 draws those four sizes for each engine. The RapidOCR line drops steeply from the smallest size and is close to flat from 480 pixels on, with a shallow dip at 640. The Tesseract line stays high at every size.

Tesseract does not recover at any size here. Its line-matched CER is 98.2% at 320 pixels and 80.4% at 640, and its rates at 480 pixels and at the file's own size sit in the same range. Its unread rows fall with size too, from 54 at 320 pixels to 18 at 640, which still leaves it far behind RapidOCR at every size.

The decision this gives is about what to keep. Store or send scans no smaller than the start of the flat part of the curve, which is 480 pixels for RapidOCR on these scans, and measure again when the scans or the engine change. The sweep covers ten scans and gives no interval, so it cannot say whether 640 pixels beats 480. The gap between the two is a small part of the drop from 320 pixels, and this sweep cannot separate them.

The own-size column is the baseline a desk gets from files like these by doing nothing. It is our shipped copy, already reduced from CORD's photographs, not a camera's capture. For RapidOCR it lands on the flat part of the curve, beside the 480-pixel and 640-pixel rates, which shows that these scans do not starve the engine at the size of the shipped copy. That holds for these ten scans and nothing wider: the sweep does not test scans from other sources, and a desk with a different camera should run it again on its own images.

## Turn a sideways photograph before reading it {#resolution-and-rotation-measured}

The direction classifier in [detect, rotate, recognize](#detect-rotate-recognize) turns lines upside down and never turns a page a quarter, so this section measures the quarter turn.

Photographs do not always come in upright. A receipt photographed with the camera turned sideways gives the engine text that runs up the page instead of across it.

Example `rotate-before-reading` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Reads 10 dev receipts photographed sideways, a quarter turn clockwise, and reads each of the four turns of the photo.
The pick is the turn whose read keeps the most characters at confidence 0.8 or more; that rule is this example's, not a
standard. The point rests on the whole-page CER of the sideways read, of the picked read, and of the unrotated photo, and on
how many picks undo the sideways turn."""
from lib import cases, ocr, metrics  # first: lib fixes the threads and seeds before RapidOCR loads

CUT = 0.8  # the confidence a box needs to count as read; the chapter's illustrative line


def page_text(boxes):
    """The read's text in reading order: row by row from the top, left to right within each row (ocr.reading_order)."""
    return "".join(text for text, *_ in ocr.reading_order(boxes))


docs = cases.load_receipts("dev")[:10]  # dev receipts 0 to 9 in sorted order
print("receipts:", len(docs))
edits = {"sideways": 0, "picked": 0, "unrotated": 0}
ref_chars = 0
undone = 0
for doc in docs:
    reference = metrics.without_spaces("".join(text for text, _ in ocr.cord_rows(doc)))
    ref_chars += len(reference)
    sideways = ocr.turned(doc["image_path"], 1)
    reads = {}
    for turn in range(4):  # the turns that could undo the sideways one, each read in full
        reads[turn] = ocr.ocr_text_boxes(ocr.turned(sideways, turn))
    pick = max(range(4), key=lambda t: (sum(len(text) for text, s, *_ in reads[t] if s >= CUT), -t))
    undone += (pick == 3)  # turning three more quarters undoes the one the photo was taken with
    edits["sideways"] += metrics.edit_distance(reference, metrics.without_spaces(page_text(reads[0])))
    edits["picked"] += metrics.edit_distance(reference, metrics.without_spaces(page_text(reads[pick])))
    edits["unrotated"] += metrics.edit_distance(reference, metrics.without_spaces(
        page_text(ocr.ocr_text_boxes(doc["image_path"]))))

print("whole-page CER, photo as taken sideways:", f"{edits['sideways'] / ref_chars:.1%}")
print("whole-page CER, after the picked turn:", f"{edits['picked'] / ref_chars:.1%}")
print("whole-page CER, unrotated photo:", f"{edits['unrotated'] / ref_chars:.1%}")
print("picks that undo the sideways turn:", undone)
```

Output:

```text
receipts: 10
whole-page CER, photo as taken sideways: 75.4%
whole-page CER, after the picked turn: 50.4%
whole-page CER, unrotated photo: 8.5%
picks that undo the sideways turn: 4
```

Each of 10 dev receipts is turned a quarter turn clockwise, as a sideways photograph would be, and the sideways image is read in all four quarter turns. A rule then picks one of the four reads: the turn whose read keeps the most characters at confidence 0.8 or more. The rule belongs to this example. No standard supplies it, and the chapter does not present it as the right way to do this.

Whole pages are scored here, not rows, because the rule judges a whole read. Each page is put in the row order of [boxes into lines](#boxes-into-lines) before it is scored.

The result is weak. Against the unrotated photograph's 8.5%, the sideways photograph scores 75.4%. The rule brings that to 50.4%. That is better, but it is still well short of the unrotated photograph.

The rule undid the sideways turn on 4 of the 10 receipts. On the others it picked a turn that left the text wrong.

So the rule lowers the total error only part of the way back, and it does not recover the page. A rule that picks the right turn on four receipts in ten is not a fix. A method that detects orientation separately, such as Tesseract's orientation and script detection, is the next thing to test. **Working rule:** Ask for upright capture where you control it, and where you don't, test an orientation detector before trusting this rule.

## Trust OCR confidence {#trust-ocr-confidence}

Every box comes with a score from the engine. It is tempting to read the score as the chance that the box is right. A score is not that chance. Guo and colleagues showed that neural networks often state confidences that do not match how often they are right, and they used expected calibration error (ECE), from earlier work, as the summary of the gap ([Guo and colleagues, ICML 2017](https://arxiv.org/abs/1706.04599)). This chapter does not compute ECE. Its question is simpler: how many wrong boxes sit in each band of score?

Example `confidence-against-errors` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Reads 20 dev receipts with RapidOCR and counts how many text boxes read wrong at each confidence band. A box is right
when its text, without spaces, appears in its printed row's reference text, and a box that overlaps no row is wrong. The
point rests on the wrong counts in the top band, where a confidence score is high and the box is still wrong, and on what a
cut at 0.95 would send to a person. The bands are the chapter's, not a tuned cut-off."""
from lib import cases, ocr, metrics  # first: lib fixes the threads and seeds before RapidOCR loads

BANDS = ((0.0, 0.8), (0.8, 0.95), (0.95, 1.01))  # 0.8 is the chapter's illustrative line, not a standard
NAMES = ("below 0.80", "from 0.80 to below 0.95", "0.95 or more")
docs = cases.load_receipts("dev")[:20]  # dev receipts 0 to 19 in sorted order
print("receipts:", len(docs))

boxes = [0] * len(BANDS)
wrong = [0] * len(BANDS)
near = 0  # boxes within 0.02 of the 0.8 line: a small score change moves them across it
for doc in docs:
    rows = ocr.cord_rows(doc)
    for text, score, x0, y0, x1, y1 in ocr.ocr_text_boxes(doc["image_path"]):
        # the row the box overlaps most, as line_matched_cer pairs it; a box that overlaps no row is wrong
        best = max(range(len(rows)), key=lambda r: metrics.overlap_area(rows[r][1], (x0, y0, x1, y1)), default=None)
        is_right = (best is not None and metrics.overlap_area(rows[best][1], (x0, y0, x1, y1)) > 0
                    and metrics.without_spaces(text) in metrics.without_spaces(rows[best][0]))
        band = next(i for i, (lo, hi) in enumerate(BANDS) if lo <= score < hi)
        boxes[band] += 1
        wrong[band] += not is_right
        near += abs(score - 0.8) <= 0.02

for i, name in enumerate(NAMES):
    print(f"boxes with confidence {name}:", boxes[i])
    print(f"wrong boxes with confidence {name}:", wrong[i])
print("boxes with confidence within 0.02 of 0.80:", near)
print("boxes in all:", sum(boxes))
# a cut at 0.95 sends every box below it to a person and passes the rest
print("boxes below 0.95 sent to a person:", boxes[0] + boxes[1])
print("of those, wrong:", wrong[0] + wrong[1])
print("of those, right:", boxes[0] + boxes[1] - wrong[0] - wrong[1])
print("wrong boxes at 0.95 or more that pass:", wrong[2])
```

Output:

```text
receipts: 20
boxes with confidence below 0.80: 3
wrong boxes with confidence below 0.80: 3
boxes with confidence from 0.80 to below 0.95: 16
wrong boxes with confidence from 0.80 to below 0.95: 10
boxes with confidence 0.95 or more: 246
wrong boxes with confidence 0.95 or more: 11
boxes with confidence within 0.02 of 0.80: 0
boxes in all: 265
boxes below 0.95 sent to a person: 19
of those, wrong: 13
of those, right: 6
wrong boxes at 0.95 or more that pass: 11
```

The run reads 20 dev receipts with RapidOCR and counts the 265 boxes in three bands. A box counts as right when its text, with spaces removed, appears in the text of the printed row it overlaps most. A box that overlaps no row is wrong. The bands are below 0.80, from 0.80 to below 0.95, and 0.95 or more. Their edges are the chapter's own choice and not a standard. RapidOCR drops any box it scores below 0.5 before returning, so the lowest band runs from 0.50, and the engine's least sure reads appear in this chapter as missing characters, not as wrong boxes.

The check is loose both ways: a box of one or two characters can match its row by chance and count as right, and a right box that spans two rows matches neither and counts as wrong.

The higher the band, the smaller the share of wrong boxes: all 3 of 3 boxes below 0.80 are wrong, 10 of 16 in the middle band, and 11 of 246 at 0.95 or more. Even among the boxes the engine is surest of, some are wrong.

In this run, boxes with higher scores were wrong less often, though only 19 of the 265 boxes fall below 0.95, so the order is a reading of these counts, not a measured property. The counts do not support reading a score as a probability. A box at 0.97 can still be wrong, and a field read from one box needs a check against the page before anyone relies on it. [Chapter 8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/08-check-values-against-the-page.md#a-confidence-for-each-field) turns OCR confidence into a [confidence for each field](#a-confidence-for-each-field), and that is where this matters most.

A threshold is the point where the system stops trusting a box. Chapter 8 uses one to send doubtful documents to a person. A cut at 0.95 would send 19 boxes to a person, 13 of them wrong and 6 right, and it would let 11 wrong boxes through.

**Working rule:** A box score can order the review queue, but no cut on it catches every wrong box, so amounts still go through the arithmetic in [chapter 8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/08-check-values-against-the-page.md#check-the-arithmetic).

## The characters money breaks {#the-characters-money-breaks}

A character error rate counts every character the same. A wrong letter in a supplier's name and a wrong digit in a total each count as one edit. Only one of them changes what the desk pays.

In an amount, the characters carry the value. Our amount rules read a dot or a comma as either a thousands separator or a decimal mark, and the normalizer's rule for each currency settles which. An engine that loses one digit after a separator can turn `45.500` into `45.50`. The IDR rule reads that as a decimal part, so the amount goes from IDR 45500 to IDR 46. A single wrong digit can change an amount by any amount at all. Dropping or swapping a thousands separator changes nothing in IDR, since `45.500`, `45,500` and `45500` are all the same amount. Either error is one edit in the count, and the count gives no sign that it cost money.

Example `amounts-misread` (Python 3.13.16 · numpy 2.6.0 · pillow 13.0.0 · pydantic 2.14.4 · rapidocr 3.10.1 · scipy 1.18.1), passing in Edition 2027.01.2:

```python
"""Reads the same 20 dev receipts and checks the amounts the engine reads. An amount is a CORD segment that the IDR money
rules accept and that has a thousands or decimal mark, so a bare quantity does not count. The engine's text on each segment
is parsed the same way and compared with the printed value. The point rests on the share of amounts read to the wrong value,
and on the line-matched CER of amount segments against the other segments. The mechanism is shown on one example."""
from lib import cases, ocr, metrics, money  # first: lib fixes the threads and seeds before RapidOCR loads


def value(text):
    """The IDR value a string reads as, or None when the money rules reject it."""
    try:
        return money.parse_amount(text, "IDR")
    except ValueError:
        return None


docs = cases.load_receipts("dev")[:20]  # dev receipts 0 to 19 in sorted order
print("receipts:", len(docs))
print("mechanism, 45.500 reads as:", value("45.500"))
print("mechanism, 45.50 reads as:", value("45.50"))
amounts = right = 0
edits = {True: 0, False: 0}
chars = {True: 0, False: 0}
for doc in docs:
    segs = ocr.cord_lines(doc)  # CORD's segments: a price is its own segment, where a row can hold name and count too
    hyp = metrics.row_hypotheses(segs, ocr.boxed(ocr.ocr_text_boxes(doc["image_path"])))
    for (text, _), read in zip(segs, hyp):
        is_amount = money.is_amount(text, "IDR") and any(mark in text for mark in ".,")
        chars[is_amount] += len(metrics.without_spaces(text))
        edits[is_amount] += metrics.edit_distance(metrics.without_spaces(text), read)
        if is_amount:
            amounts += 1
            right += value(read) is not None and value(read) == value(text)

print("amount segments on the page:", amounts)
print("amount segments read to the right value:", right)
print("share of amount segments read wrong:", f"{(amounts - right) / amounts:.1%}")
print("line-matched CER, amount segments:", f"{edits[True] / chars[True]:.1%}")
print("line-matched CER, other segments:", f"{edits[False] / chars[False]:.1%}")
```

Output:

```text
receipts: 20
mechanism, 45.500 reads as: 45500
mechanism, 45.50 reads as: 46
amount segments on the page: 43
amount segments read to the right value: 41
share of amount segments read wrong: 4.7%
line-matched CER, amount segments: 2.4%
line-matched CER, other segments: 6.4%
```

This check takes the price segments on the 20 dev receipts that the IDR rules accept and that carry a thousands or decimal mark. CORD splits a price from its name, so a price is its own segment, where a printed row can hold a name and a count as well. Of the 43 amount segments, 41 were read to the right value, so 4.7% were read wrong.

Their line-matched CER was 2.4%, against 6.4% on the other segments. A low rate on amounts does not make them safe: the rate says how many characters are wrong, not which amounts are, and a single wrong digit is enough to change an amount.

**Working rule:** Use OCR text for a receipt's amounts only after the arithmetic checks them: the line amounts have to add up to the subtotal, and the total has to be found on the page. Send any amount that fails either check to a person. [Chapter 8](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/08-check-values-against-the-page.md#check-the-arithmetic) builds the arithmetic check, and its [find-each-value check](https://github.com/rollingedition/book-document-parsing-and-extraction/blob/8344bd3487f8ecf70fb962d55590da365343f31d/08-check-values-against-the-page.md#find-each-value-on-the-page) finds the total on the page. Those are the points where the amounts that OCR gets wrong are caught.
