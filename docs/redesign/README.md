# ReplicAI Lab in Chromium

[Completion report](../FRONTEND_REDESIGN.md) · [Test record](checks.md) · [Capture manifest](results.json)

These captures show the running app with disposable accounts, synthetic PDFs and controlled research responses. The sandbox executed the synthetic jobs. The archive shows previously recorded studies. A reviewer action in this gallery belongs only to its test fixture.

## From a workspace to a source

![Workspace with one synthetic paper, one dataset and a completed experiment](overview.png)

| Task | Screenshots |
|---|---|
| Sign in | [Desktop](login.png) · [Phone](mobile-login.png) |
| Review the workspace | [Light](overview.png) · [Dark](dashboard-dark.png) · [Early workspace](dashboard.png) · [Phone](phone.png) |
| Jump to a record | [Command palette](palette.png) · [Library grid](grid.png) · [Paper preview](peek.png) |
| Inspect a paper | [Reader and inspector](reader.png) · [Claim review](claim.png) |
| Investigate evidence | [Assistant](assistant.png) · [Citation](citation.png) · [Collection graph](collection.png) · [Filtered graph](network.png) |
| Compare sources | [Comparison matrix](comparison.png) · [Gaps](gaps.png) |

![Reader with page thumbnails, original page and extraction inspector](reader.png)

## From a claim to a measurement

| Task | Screenshots |
|---|---|
| Select inputs | [Dataset profile](dataset.png) · [Experiment Studio](studio.png) |
| Inspect the plan | [Python source](code.png) · [Request review](approval.png) · [Two pending requests](queue.png) |
| Check measurements | [Results](results.png) · [Verification](verification.png) · [Phone verification](verification-mobile.png) |
| Review the literature and study record | [Reports](reports.png) · [Evaluation](evaluation.png) · [Recorded studies](archive.png) |

![Claim verification showing the comparison with a measured run](verification.png)

## From a failed run to a reviewed study

![Agent Activity with observed transitions and an execution decision pending](agents.png)

[Activity on a phone](activity.png) · [Repair diff](repair.png) · [Optimization trials](optimization.png) · [Hypothesis review](hypothesis.png)

The repair exercise deliberately requested more neighbors than the available training rows. The test reviewer checked a revised operation and separate study and final evaluation requests. The hypothesis design reached review and was rejected. It did not run.

The test suite uses a default 1440 × 960 viewport and captures some full pages, so image heights vary. The phone sign-in and paper preview come from an additional responsive inspection. Open each file for the original resolution.
