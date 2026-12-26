# Optimization study

K\-Means Scientific Reproduction Test Laboratory · 100e9531-f679-464a-ac18-349efed223c0 · 2026-12-22T09:24:57.150872+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Workflow | completed | Explore K\-means silhouette on the fixed standardized Wine feature matrix using a bounded validation study\. |
| Protocol | Baseline run | 4e0c5590\-c4be\-412e\-9e6b\-eb2c67d4d595 |
| Approved scope | metric | silhouette |
| Approved scope | direction | maximize |
| Approved scope | trials | 4 |
| Approved scope | seconds | 480 |
| Approved scope | sampler | grid |
| Approved scope | protocol | One validation control plus sampled candidates\. Inner 80/20 split on baseline training rows only\. Preprocessing fit on inner training rows\. |
| Approved scope | limitation | The original benchmark was already used\. Final evaluation is exploratory and requires separate approval\. |
| Approved scope | candidates | algorithm = kmeans / hyperparameters = n clusters = 2 / init = k\-means\+\+ / n init = 10 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · algorithm = kmeans / hyperparameters = n clusters = 3 / init = k\-means\+\+ / n init = 10 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · algorithm = kmeans / hyperparameters = n clusters = 4 / init = k\-means\+\+ / n init = 5 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · algorithm = kmeans / hyperparameters = n clusters = 5 / init = k\-means\+\+ / n init = 20 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · algorithm = kmeans / hyperparameters = n clusters = 2 / init = random / n init = 5 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline |
| Validation | Control | completed · algorithm = kmeans / hyperparameters = n clusters = 2 / init = k\-means\+\+ / n init = 10 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · 0\.24401634598915029 · ce05976b\-6e3b\-4788\-a741\-4b4d6febff61 |
| Validation | Trial 1 | completed · algorithm = kmeans / hyperparameters = n clusters = 4 / init = k\-means\+\+ / n init = 5 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · 0\.19686050445506897 · 12616a7e\-ca5a\-48ec\-8d05\-c65aa96e35bb |
| Validation | Trial 2 | completed · algorithm = kmeans / hyperparameters = n clusters = 2 / init = random / n init = 5 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · 0\.24401634598915029 · 08a54879\-a955\-447f\-ae6f\-8beda5d0d939 |
| Validation | Trial 3 | completed · algorithm = kmeans / hyperparameters = n clusters = 3 / init = k\-means\+\+ / n init = 10 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · 0\.22011437293207375 · 2be80059\-d8e9\-47cf\-9c5b\-0ca432af00b0 |
| Validation | Trial 4 | completed · algorithm = kmeans / hyperparameters = n clusters = 5 / init = k\-means\+\+ / n init = 20 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline · 0\.18188000444529162 · 81633690\-eff5\-44db\-b0bf\-09281ea8d400 |
| Results | completed | 4 |
| Results | successful | 4 |
| Results | failed | 0 |
| Results | pruned | 0 |
| Results | baseline validation | 0\.24401634598915029 |
| Results | best validation | 0\.24401634598915029 |
| Results | difference | 0\.0 |
| Results | absolute difference | 0\.0 |
| Results | relative improvement | 0\.0 |
| Results | improved | False |
| Results | best configuration | algorithm = kmeans / hyperparameters = n clusters = 2 / init = random / n init = 5 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / balance = none / features = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline |
| Results | best trial id | b948844d\-5fd3\-4db1\-b0b9\-2696333db27c |
| Results | total cpu seconds | 3\.3155509999999997 |
| Results | peak kib | 157500 |
| Results | total duration | 7\.561361 |
| Results | limitation | The original benchmark was already used\. Final evaluation is exploratory and requires separate approval\. |
| Results | final run | 526109f1\-1245\-4ad7\-8e90\-9d54613349f2 |
| Results | final metrics | silhouette = value = 0\.2693448175890718 / status = measured / folds = 0\.2693448175890718 / aggregation = unweighted fold mean / split = final \(previous benchmark\) / definition = Euclidean, noise counts as a cluster |
| Interpretation | Limits | Validation metric · silhouette\. Reused test results are exploratory\. |
