# Optimization study

Reproduction tests · a7990f82-92a0-4f53-b406-40b3232dab6e · 2026-12-21T11:28:02.142765+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Workflow | completed | Compare Example Set accuracy and experimental methodology |
| Protocol | Baseline run | ff76aa2e\-c069\-4bb4\-b9b3\-60af8d7a85e7 |
| Approved scope | metric | accuracy |
| Approved scope | direction | maximize |
| Approved scope | trials | 3 |
| Approved scope | seconds | 600 |
| Approved scope | sampler | grid |
| Approved scope | protocol | One validation control plus sampled candidates\. Inner 80/20 split on baseline training rows only\. Preprocessing fit on inner training rows\. |
| Approved scope | limitation | The original benchmark was already used\. Final evaluation is exploratory and requires separate approval\. |
| Approved scope | candidates | algorithm = knn / hyperparameters = n neighbors = 5 / scaling = standard / balance = under / features = x · z · algorithm = knn / hyperparameters = n neighbors = 1 / scaling = standard / balance = under / features = x · z · algorithm = knn / hyperparameters = n neighbors = 3 / scaling = standard / balance = under / features = x · z · algorithm = knn / hyperparameters = n neighbors = 7 / scaling = standard / balance = under / features = x · z |
| Validation | Control | completed · algorithm = knn / hyperparameters = n neighbors = 5 / scaling = standard / balance = under / features = x · z · 0\.8571428571428571 · 53e176d1\-3807\-40f3\-8987\-7afbd014f627 |
| Validation | Trial 1 | completed · algorithm = knn / hyperparameters = n neighbors = 1 / scaling = standard / balance = under / features = x · z · 0\.8571428571428571 · e518bb06\-5692\-4fa1\-a9f5\-d05a71944b00 |
| Validation | Trial 2 | completed · algorithm = knn / hyperparameters = n neighbors = 3 / scaling = standard / balance = under / features = x · z · 0\.8571428571428571 · 95649192\-a309\-43ed\-b319\-d4c956129027 |
| Validation | Trial 3 | completed · algorithm = knn / hyperparameters = n neighbors = 7 / scaling = standard / balance = under / features = x · z · 0\.8571428571428571 · b2fdd551\-953c\-4e72\-8d4e\-2c795c7b9b60 |
| Results | completed | 3 |
| Results | successful | 3 |
| Results | failed | 0 |
| Results | pruned | 0 |
| Results | baseline validation | 0\.8571428571428571 |
| Results | best validation | 0\.8571428571428571 |
| Results | difference | 0\.0 |
| Results | absolute difference | 0\.0 |
| Results | relative improvement | 0\.0 |
| Results | improved | False |
| Results | best configuration | algorithm = knn / hyperparameters = n neighbors = 1 / scaling = standard / balance = under / features = x · z |
| Results | best trial id | 0d2c01be\-85d9\-4034\-841e\-9a6124911f87 |
| Results | total cpu seconds | 2\.7286589999999995 |
| Results | peak kib | 157632 |
| Results | total duration | 5\.889742 |
| Results | limitation | The original benchmark was already used\. Final evaluation is exploratory and requires separate approval\. |
| Results | final run | 7b912991\-b205\-407a\-b84e\-0e069bce08c6 |
| Results | final metrics | accuracy = value = 1\.0 / status = measured / folds = 1\.0 / aggregation = unweighted fold mean / split = final \(previous benchmark\) / definition = accuracy / balanced accuracy = value = 1\.0 / status = measured / folds = 1\.0 / aggregation = unweighted fold mean / split = final \(previous benchmark\) / definition = balanced accuracy |
| Interpretation | Limits | Validation metric · accuracy\. Reused test results are exploratory\. |
