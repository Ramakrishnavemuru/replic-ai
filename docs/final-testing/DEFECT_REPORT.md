# Defect and retest log

Twelve corrections are documented below. Five were high priority, six medium and one low. H01 and H02 describe separate test harness errors. No critical defect was confirmed. This classification describes consequences for these QA workflows. It is not a vulnerability rating.

The [before](records/baseline.json) and [after](records/observed.json) records are independent ingestions. [Automated outcomes](records/automated.json) include the [new scientific regression cases](../../backend/tests/test_clustering_evidence.py). The API, UI and offline checks below identify exactly which path was retested.

## D01 · Medium · Document identity and missing tables

Drop both PDFs in Paper Library. The initial result used the running fixture banners as titles, missed numbered section variants and recovered zero tables. The parser favored early text and ruled tables. In [parser.py](../../backend/app/intelligence/parser.py), fallback titles now use consecutive display lines, heading detection includes the supported aliases and aligned numeric rows can produce explicitly flagged inferred tables. Metadata titles still have priority. The generated title/table regression passed. Fresh ingestion returned both true titles and four tables. [Processing snapshot](records/observed.json) · [Library](screenshots/processed.png).

## D02 · High · Numerical claims lost during extraction

Open Scientific Claims after the first upload. Only one generic performance sentence survived, with no usable four-by-two result set. The small local model did not connect repeated measurements to the complete protocol. [Clustering evidence parsing](../../backend/app/intelligence/clustering.py) and [pipeline selection](../../backend/app/intelligence/pipeline.py) now use literal, page-cited declarations when the required protocol is available. Unitless values must be in range. Conflicting declarations, percentages, negation and ambiguous cases are rejected or left to normal extraction. The branch does not execute PDF code. Synthetic alternate settings and invalid reports passed. The [retest](records/claims.json) yielded eight measurements with page 2 quotes and page 1 details. This is a narrow English-language parser. It does not establish arbitrary PDF extraction accuracy.

## D03 · High · Planning and measurement context

Select different k values for the same dataset or a raw-feature claim. A paper-wide default could erase the particular k or preprocessing setting. Matching on metric alone could also combine different experiments. [Planning](../../backend/app/intelligence/planning.py) now uses reported settings from the chosen claim, bounds declared seeds and respects registry choices. [Protocol](../../backend/app/intelligence/protocol.py), [entity extraction](../../backend/app/intelligence/entities.py) and [comparison](../../backend/app/intelligence/comparison.py) keep configuration context. Absent matches remain unpaired. Both variant-plan tests passed. The eight [approved configurations](benchmark-artifacts/review/README.md) used the intended representation and k. [Retested matrix](exports/matrix.json) contains four aligned pairs.

## D04 · High · Assistant returned broad or missing passages

Ask Q4–Q7 and Q10. The initial answers missed preprocessing, shared settings and extensions, or offered an entire mixed result passage. [Research search](../../backend/app/intelligence/research_search.py) restricts unambiguous printed paper aliases, prioritizes matching dataset and k excerpts and selects relevant protocol sentences. The repeated [browser questions](records/ragAfter.json) yielded precise Q5 and Q6 citations on page 2. [Direct API checks](records/assistant-checks.json) also abstained on an unknown alias and absent k. The synthetic regression uses different data and k.

## D05 · High · Negative evidence looked like an accuracy answer

Ask the classification accuracy question. The [initial series](records/ragBefore.json) treated descriptive or negative accuracy text as sufficient. The quote-selection path now requires numerical support for a classification-accuracy answer and returns an empty citation set when unsupported. Empty output is labeled no_evidence even when no model was called. The [targeted API retest](records/assistant-checks.json) and negative unit cases passed. Both the optimizer and accuracy questions returned insufficient evidence. The current message does not explicitly teach why backpropagation is inapplicable.

## D06 · Medium · Gaps called a method difference contradictory

Create a comparison and analyze gaps. The [earlier findings](records/gaps.json) categorized an explicitly methodological difference as contradictory evidence and missed the reproduction-code section. The comparison path used one category for all disagreements and lacked the question and code headings. The [comparison module](../../backend/app/intelligence/comparison.py) now retains the difference type and cites explicit questions and implementation headings. A scaling-gap regression passed. Chromium generated [four methodological assessments](records/comparison-retest.json) and [12 scoped findings](records/gaps-retest.json), with no contradiction or missing-code warning. Saved historical analyses were kept intact.

## D07 · Medium · Equivalent protocol language flagged as a mismatch

Inspect [a verification report](benchmark-artifacts/runs/A-Iris-2/verification.json). The earlier verifier compared a complete metric function call, split sentence and preprocessing description against serialized settings as plain strings. [Verification](../../backend/app/intelligence/verification.py) now recognizes explicit Euclidean silhouette and full-data declarations. It compares declared scaling separately while keeping undocumented pipeline details unresolved. Both same-scaling and changed-scaling regressions passed. A [read-only replay of condition matching](records/verification-retest.json) on all eight stored configurations retains the software difference and grades the method information insufficient. Immutable saved reports still show the original explanations. There was no new execution or retrospective change of verdict.

## D08 · High · Classification hypothesis generated for clustering

Generate a hypothesis with the two papers and no baseline. The [first proposal](records/workflow-unmeasured.json) assumed logistic regression and accuracy. The [hypothesis generator](../../backend/app/intelligence/agents/hypotheses.py) now uses available reported claims and a rank-based scaling question for this use case. The proposed rank comparison is not eligible for automatic scalar-pair evaluation. A synthetic two-source regression and [fresh workflow](records/workflow-both.json) yielded the intended K-means question, two supporting paper IDs and no evaluation. The [candidate](records/both-hypothesis.json) remains unevaluated in the application. A separately reviewed [external ranking analysis](follow-up/ranking/analysis.json) now covers its question.

## D09 · Low · Reader test emitted a React key warning

Open the summary citation in the reader unit test. The mocked page omitted its page number, so the outline key was undefined. The [fixture and assertion](../../frontend/unit/lab.test.tsx) now include a page number and verify the outline entry. All 26 unit cases passed without the key warning. [Actual browser check](records/preview-check.json) confirmed decoding and resizing. This was a test fixture defect. A Node local-storage option warning remains.

## D10 · Medium · Workflow presentation implied publication

Inspect the workflow report and agent screen. The heading presumed all uploaded evidence was published, including synthetic fixtures. The [UI](../../frontend/src/lab/Autonomous.tsx), [report headings](../../backend/app/intelligence/agents/reports.py) and [graph fallback](../../backend/app/intelligence/network.py) use neutral reported-evidence wording. The existing internal field names remain compatible. A heading regression, refreshed [workflow PDF](exports/workflow.pdf), JSON, CSV, Markdown, typecheck and build passed. The new heading was inspected in the exported document. The specific UI heading was not independently sampled after this wording change.

## D11 · Medium · Keyboard access and accessible names

On Dataset Intelligence or Evaluation, try to focus a wide data table and use arrow keys. The [first scan](follow-up/access-before.json) found four inaccessible scroll regions and a prohibited label on the graph container. [Laboratory](../../frontend/src/lab/Laboratory.tsx) and [Portfolio](../../frontend/src/lab/Portfolio.tsx) now expose named, focusable table regions. [Network](../../frontend/src/lab/Network.tsx) exposes the graph as a named image alongside entity controls. Histogram bins have graphic roles inside a named group. The [final scans](follow-up/access-final.json) found no violations or unresolved label rules, and keyboard scrolling moved the results table. Contrast checks still need manual review. [Browser regression](../../frontend/acceptance/laboratory.spec.ts)

## D12 · Medium · Command palette lost focus

Open the palette from its trigger. The [initial interaction check](follow-up/keyboard-before.json) found that the combobox stayed inactive because focus ran before modal display. The [shared dialog](../../frontend/src/lab/Shell.tsx) now applies initial focus after opening and closes before unmount. The [retest](follow-up/keyboard.json) and [browser regression](../../frontend/acceptance/research.spec.ts) confirmed that typing can start in the palette and Escape restores focus to the trigger.

## Follow-up harness corrections

* **H01 · Medium.** A cancellation client sent an empty object, triggering decision validation and [HTTP 422](follow-up/cancellation/outcome.json). Both original jobs finished. The corrected no-body client returned 200 against [a copy with no active job](follow-up/cancellation/control-client.json), then interrupted a live trial under a [new decision](follow-up/interrupt/decision.json). The [cancelled run](follow-up/interrupt/outcome.json) has no score. No API changes were required.
* **H02 · Low.** The [first UI rerun](follow-up/automated.json) had one strict locator failure because two result cards offered the same action. The [acceptance check](../../frontend/acceptance/research.spec.ts) now scopes the action and status to the Statistical reporting card. Three subsequent sets passed all four cases. The [legacy UI tests](../../frontend/tests/workspace.spec.ts) also expand the relevant sections before inspection and save output outside the historical gallery.

## Harness issues and retained limitations

* The initial automation lacked the active-session marker, one helper used a malformed workspace route, and one response reader tried to use a streaming response body directly. The corrected scripts used the normal sign-in flow, valid URL and saved chat history. The first negative lookup used a snapshot ID. The valid plan ID was then checked separately. Browser selection errors for the reader, dataset and evaluation labels were corrected and [retested](records/panel-check.json).
* The first follow-up clone pointed absolute file references at a different storage root. Four 404 preview requests exposed that the page label could display without decoded pixels. The matching QA root produced the [decoded image](screenshots/reader-retest.png) and a clean final [response log](records/network-last.json). A reported histogram button count of zero in the probe counts button elements. Histogram bins are focusable div elements. See the [profile](screenshots/wine-profile.png).
* The initial Markdown checker missed eight pairs of numeric fields because Markdown escaped decimal points. Decoding those escapes fixed the validation. The export payloads did not require a numeric correction. [Original checks](records/export-checks.json) · [Result validation](records/export-validation.json).
* An early hypothesis regression fixture lacked its workflow plan. The fixture was completed and the full backend suite rerun successfully. No validation checks were disabled.
* The [dashboard](records/preview-check.json) counts stored gap rows across analyses. Repeating the same pair can count related findings again. Treat 25 as a count of records. The latest analysis has 12 candidates. The initial reports and live hypothesis history still contain earlier observations. Regeneration and independent human review remain distinct actions.
