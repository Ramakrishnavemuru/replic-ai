# Four-part academic demonstration

**Suggested duration** 8–10 minutes. Start by saying which views are live, which providers are controlled, and when the saved jobs ran. Two artificial papers and a 40-row table are generated locally from [test material](../backend/tests/phase_fixture.py) and [a deterministic formula](../backend/tests/test_agents.py). No external paper, provider key, private account or redistributed research dataset is required.

## Prepare before presenting

In one terminal at repository root run `.venv311/bin/python -m backend.tests.demo_workspace`. Choose a temporary unique password at the hidden prompt. In another terminal run

```sh
LAB_BACKEND=http://127.0.0.1:8016 npm --prefix frontend run dev -- --port 5186 --strictPort
```

Open [the classroom UI](http://127.0.0.1:5186). Sign in as `demo@example.org` with that password. Select **Synthetic classroom study**. The server uses temporary storage, controlled extraction and discovery responses, local search and a graph projection. It starts no worker and grants no approvals. Exit both terminals with Control-C after presenting. Use `--check` for a seed and restart check with automatic cleanup. The normal app remains separate.

## 1 · Research intelligence

Open the two papers in Paper Library. Inspect page 2 and the extracted 94% claim. Ask “Which accuracy was reported on Example Set?” using keyword retrieval. Open a citation and compare the related paper's 87% statement. Inspect Knowledge Graph and identify the local fallback. Open Paper Comparison and Research Gaps. Show a specific missing setting and follow the reference. Do not call a numerical difference a conflict without comparable methods.

## 2 · Reproduction

Select the claim in Workspace overview. Open Dataset Intelligence and inspect x, z, y and the 30/10 class counts. In Experiment Studio configure KNN with x and z, y as target, a stratified 80/20 split, seed 42 and five neighbors. Inspect the template, tolerance and review hash. Stop before approval in the classroom instance.

For an actual live job use the [native lab](SANDBOX.md) with a separately authorized source and dataset, inspect warnings, approve the exact plan as owner, then execute and open the recorded run. Never reuse a previous vote. For a predictable presentation switch to the **recorded** [example](phase-5/reports/experiment.pdf) and [package](phase-5/reports/run.zip). Explain the observed 8/8, changed algorithm and inconclusive verdict.

## 3 · Autonomous research

Start an investigation using both papers and the accuracy question. Inspect Agent Activity, the stage, allowed operation, citation and report. If it finishes quickly, open the event history. For decision gates display the [saved workflow events](phase-5/grid/events.json) and [approved fixture payloads](phase-5/grid/cycle.json). Show that a new configuration needs a separate decision. Synthetic reviewers made those test decisions.

## 4 · Recovery, optimization and hypothesis

Open the [recorded complete cycle](phase-5/grid/cycle.pdf) that began **2026-12-21 11:22:39 UTC** according to the test host. The original neighborhood of 20 exceeded 16 available training rows. Show the proposed reduction to five, review gate, validated retry and unchanged target. Show three validation ties at 6/7 and an exploratory reused test at 7/8. Show the two paired scaling contrasts and zero observed mean gain. From Research Reports export a live comparison. Use the recorded cycle JSON for full trial detail. The [other sample reports](phase-5/reports/) come from a separate test pass and carry their own timestamps.

## Offline fallback

After dependency installation the classroom path needs no research services. If startup is unavailable, open the [dashboard](phase-5/overview.png), [evaluation](phase-5/evaluation.png), [comparison](phase-5/reports/comparison.pdf), [full report](phase-5/grid/cycle.markdown) and [original public results](BENCHMARK_RESULTS.md). Announce the replay. Verify it with `.venv311/bin/python scripts/check_agent_evidence.py docs/phase-5/grid`. If a worker, provider or citation is unavailable, explain the missing capability and preserve the unresolved state.
