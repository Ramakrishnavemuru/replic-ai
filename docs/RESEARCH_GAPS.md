# Research gap review

Choose two to ten papers and select **Analyze gaps**. The service builds and saves a full comparison, checks literal limitations and reviews the conditions around reported differences. It returns up to 60 candidates per analysis. When no relevant source exists it omits the suggestion. Each analysis is a snapshot. Rerun after changing the collection.

- Author-reported limitations come from explicit extraction and labeled passages. Near-duplicate wording is grouped by sequence similarity above 0.82.
- Comparison signals include one observed dataset across the selection and unresolved differences. Algorithm aliases and normalized candidate keys reduce duplicate suggestions.
- Literature checks cover unlocated dataset versions, baselines, statistical reporting, seeds, implementation records and independent validation. Citations identify the affected study and context. A missing extracted field cannot prove that an author omitted a detail.

Each candidate includes affected papers, evidence, basis, scope, investigation, resources, feasibility and limitations. Evidence is moderate for an explicit limitation or support from multiple papers, limited otherwise. Feasibility is high for a single resource category and medium when multiple resources are listed. These are transparent triage rules. They do not measure validity, effort or global originality. `novelty_status` remains `not_independently_verified`.

Filter by category, strength, review state or saved status. Edit a description to record a reviewer interpretation and reset its review. Accept, reject and save independently. Attributed history is available through the gap detail endpoint. Rejected findings are hidden from the active local graph projection. Exports apply the current filters and return up to 100 records starting at the supplied offset. Every opportunity remains scoped to its selected collection. No hypotheses are executed or verified.
