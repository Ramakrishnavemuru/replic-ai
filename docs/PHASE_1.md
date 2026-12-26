# Using paper intelligence

1. Create an account and a workspace. A workspace is the existing project with additional topic, description and tags. Search and edit it under Research Workspaces. Open it to view its papers.
2. Drop up to five PDFs at once by default, each up to 50,000,000 bytes and 200 pages. A mixed batch lists rejected files while retaining successful ones. The importer supports direct public PDF URLs, arXiv abstract/PDF URLs and DOI resolution with Crossref metadata. Restricted publishers or landing pages require an authorized local copy. Edit metadata to look up a DOI before saving changes.
3. Open Preview to navigate the server-rendered PDF pages. Page text lists the extraction method, section, confidence and warnings. Inspect ambiguous tables against the PDF before exporting CSV. Captions come from nearby labeled text. No chart values are inferred from images.
4. Read Overview for the abstract and model findings. Missing information remains unreported. The server skips AI if disabled or unconfigured. Settings shows availability. After configuration use Extract claims. On failed or partial documents inspect Processing and retry once the cause has been addressed.
5. Open Scientific Claims to filter, inspect literal evidence, navigate to its source page, edit, accept or reject. Corrections reset review to pending. History retains the original and successive snapshots. Numbers and units must be supported by the original citation. Repeated identical extractions keep the earlier correction and review.

## Processing states

Uploaded → queued → parsing → OCR processing when needed → extracting metadata → extracting claims when enabled → completed, partially completed or failed. Status includes elapsed milliseconds after completion, events and a safe error when applicable. Completion with AI unconfigured refers to deterministic work. Processing warnings and errors remain visible. Uploaded and queued events are recorded together. Imported or uploaded documents that fail preflight are rejected before a job exists.

## Reading the checklist

Each of 11 checks counts once. The fields are dataset name, source, version, algorithm details, preprocessing, hyperparameters, train/test split, random seed, evaluation metrics, implementation or code, and hardware. The engine searches explicit labels and patterns and uses reported model fields only when the field value occurs in its checked quotation. Inferred facts are excluded. Each match includes the passage and page. Missing means the engine did not find sufficient evidence in the extracted text.

All 11 matches produce **Sufficiently specified**, 4–10 produce **Partially specified**, and 0–3 produce **Insufficiently specified**. This is a reporting checklist. It neither measures scientific validity nor proves a runnable reproduction. The dashboard counts papers without a complete checklist under Needs more information, including pending or legacy documents.

## Extraction limits

- Reading order, heading recognition and caption association use heuristics. Uncertain sections keep their source text. Metadata uses PDF fields, explicit DOI/language, initial text and Crossref when requested. Unreported venue, date or author fields can remain empty.
- English OCR renders only text-deficient pages. Confidence below 70 produces a warning. Full-page scans, vector drawings and borderless tables may not yield separate figures or structured cells. CSV keeps empty fields and escapes spreadsheet formula prefixes. Use JSON for original cell strings.
- Native extraction limits include 4 million text characters, 40,000 elements, 250 tables, 100 figure crops and 20 MB of figure bytes. Preview pages are rasterized. Download the original for selectable text or native PDF controls.
- Standard AI processing uses up to 12 chunks of 12,000 characters by default. Compact mode uses 4,000-character chunks, selects up to four claims and eight field labels per request and recognizes a limited set of metrics and literal percentages. Long documents can produce a partial result. Model output can omit information or misclassify genuine text. Check every citation.
- Valid scientific evidence can span multiple blocks. When an exact passage spans elements the page is still recorded and section may be unknown. Structured output, numeric matching and quote occurrence cannot guarantee that a passage entails a claim.

[Dashboard example](phase-1/dashboard.png) · [Source and claim example](phase-1/claim.png). Both use a controlled synthetic fixture.
