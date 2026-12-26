# Comparing papers

Choose two to ten distinct indexed papers. Select any combination of general information, methodology, datasets, experimental settings, results and limitations. Give the session a name and generate it. Editing the paper selection or categories clears the previous result before regeneration. The saved snapshot includes paper versions. Regenerate a comparison marked outdated.

The matrix reuses supported Phase 1 fields and literal label, measurement and table-row extraction. It omits inferred facts, shows citations for extracted values and labels publication metadata separately if it cannot be located on the page. Empty cells mean **Not reported** in the available extraction. Turn off **Hide empty rows** to see missing dimensions. Tinted rows show different strings, including formatting differences. Semantic equivalence is evaluated separately.

## Measurement rules

The result retains original value, unit and wording. Ratios in [0, 1] for supported classification metrics become percentages. Explicit percentage units stay in percentage points. Unitless 94 is ambiguous. Milliseconds become seconds for training and inference durations. Different metrics, including macro and micro variants, stay separate. Unsupported units and missing values remain unresolved.

For each pair, compare dataset, version, split, protocol, metric definition, preprocessing, task, hyperparameters and statistical reporting. Check optimizer, random seed, epochs, batch size, learning rate and validation fields when present. A different dataset, version, task, split, protocol, metric definition, metric or unit prevents direct comparison. Missing core information, ambiguous algorithm assignment or multiple unmatched results require more information. Remaining differences or omissions lead to a qualified comparison. Only matched conditions pass the direct classification and enable a shared chart. None of the outcomes establishes a superior algorithm.

## Conflicts and export

The engine checks different reported measurements, reversed algorithm rankings and close statements with opposing polarity about methods, datasets, generalization or limitations. Each record retains two source passages, relevant conditions, an assessment, possible explanations and pending review. Dataset-dependent differences, methodological differences, incompatible evaluations and insufficient evidence stay distinct from potential direct contradictions. The rules can miss implicit claims and complex experiment designs. Check the cited context.

Each cell stores at most 16 distinct values. Each pair considers at most 16 measurement combinations. A session retains up to 100 potential conflicts. Export JSON for the complete structured result, CSV for spreadsheet work, or Markdown/PDF for reading. CSV guards against formula prefixes. ReportLab's default fonts have limited non-Latin coverage. Use JSON when faithful Unicode text is required.
