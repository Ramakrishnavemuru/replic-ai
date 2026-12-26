# verification

Field · Value

status · inconclusive

paper · Feature Standardization and K-Means Clustering on Iris and Wine

claims \[1\] / id · aab0a3da-b92b-447d-874a-b7b8bce1d320

claims \[1\] / version · 1

claims \[1\] / review · pending

claims \[1\] / reported / claim\_text · Wine at k=2 achieves silhouette 0.259317

claims \[1\] / reported / claim\_type · performance

claims \[1\] / reported / algorithm · KMeans

claims \[1\] / reported / dataset · Wine

claims \[1\] / reported / metric · silhouette

claims \[1\] / reported / reported\_value · 0.259317

claims \[1\] / reported / unit · null

claims \[1\] / reported / experimental\_settings / init · k-means++

claims \[1\] / reported / experimental\_settings / n\_init · 10

claims \[1\] / reported / experimental\_settings / random\_state · 42

claims \[1\] / reported / experimental\_settings / max\_iter · 300

claims \[1\] / reported / experimental\_settings / tol · 0.0001

claims \[1\] / reported / experimental\_settings / algorithm · lloyd

claims \[1\] / reported / experimental\_settings / scaling · standard

claims \[1\] / reported / experimental\_settings / metric · euclidean

claims \[1\] / reported / experimental\_settings / split · full

claims \[1\] / reported / experimental\_settings / n\_clusters · 2

claims \[1\] / reported / testable · true

claims \[1\] / reported / missing\_information · \[\]

claims \[1\] / reported / basis · reported

claims \[1\] / evidence \[1\] / page\_number · 2

claims \[1\] / evidence \[1\] / section · Results

claims \[1\] / evidence \[1\] / evidence\_text · Wine at k=2 achieves silhouette 0.259317

claims \[1\] / evidence \[2\] / page\_number · 1

claims \[1\] / evidence \[2\] / section · Experimental Setup

claims \[1\] / evidence \[2\] / evidence\_text · KMeans: init=k-means++, n\_init=10, random\_state=42, max\_iter=300, tol=0.0001, algorithm=lloyd. Fit

claims \[1\] / evidence \[3\] / page\_number · 1

claims \[1\] / evidence \[3\] / section · Dataset Description

claims \[1\] / evidence \[3\] / evidence\_text · Apply StandardScaler (with\_mean=True, with\_std=True) to the entire unlabeled feature matrix before clustering.

claims \[1\] / evidence \[4\] / page\_number · 1

claims \[1\] / evidence \[4\] / section · Experimental Setup

claims \[1\] / evidence \[4\] / evidence\_text · silhouette\_score(X, predicted\_labels, metric=euclidean)

claims \[1\] / evidence \[5\] / page\_number · 1

claims \[1\] / evidence \[5\] / section · Dataset Description

claims \[1\] / evidence \[5\] / evidence\_text · Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers.

claims \[1\] / evidence \[6\] / page\_number · 1

claims \[1\] / evidence \[6\] / section · Dataset Description

claims \[1\] / evidence \[6\] / evidence\_text · Target labels are excluded from all computations.

claims \[1\] / evidence \[7\] / page\_number · 1

claims \[1\] / evidence \[7\] / section · Experimental Setup

claims \[1\] / evidence \[7\] / evidence\_text · Runtime: Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5. One CPU thread requested.

comparison \[1\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

comparison \[1\] / metric · silhouette

comparison \[1\] / original\_value · 0.259317

comparison \[1\] / original\_unit · null

comparison \[1\] / measured · 0.25931695553182543

comparison \[1\] / difference / published · 0.259317

comparison \[1\] / difference / observed · 0.25931695553182543

comparison \[1\] / difference / signed · -4.4468e-08

comparison \[1\] / difference / absolute · 4.4468e-08

comparison \[1\] / difference / relative · -1.7148123725016098e-07

comparison \[1\] / difference / unit · native

comparison \[1\] / difference / tolerance · 0.02

comparison \[1\] / difference / within · true

comparison \[1\] / difference / direction · higher

comparison \[1\] / aggregate / n · 1

comparison \[1\] / aggregate / seeds · 1

comparison \[1\] / aggregate / mean · 0.25931695553182543

comparison \[1\] / aggregate / std · null

comparison \[1\] / aggregate / min · 0.25931695553182543

comparison \[1\] / aggregate / max · 0.25931695553182543

comparison \[1\] / aggregate / confidence\_interval · null

comparison \[1\] / aggregate\_difference / published · 0.259317

comparison \[1\] / aggregate\_difference / observed · 0.25931695553182543

comparison \[1\] / aggregate\_difference / signed · -4.4468e-08

comparison \[1\] / aggregate\_difference / absolute · 4.4468e-08

comparison \[1\] / aggregate\_difference / relative · -1.7148123725016098e-07

comparison \[1\] / aggregate\_difference / unit · native

comparison \[1\] / aggregate\_difference / tolerance · 0.02

comparison \[1\] / aggregate\_difference / within · true

comparison \[1\] / aggregate\_difference / direction · higher

comparison \[1\] / status · inconclusive

comparison \[1\] / comparability / grade · incompatible\_experimental\_setup

comparison \[1\] / comparability / missing · \["dataset", "dataset\_version", "features", "hardware", "hyperparameters", "protocol", "samples", "statistics", "target\_column", "task"\]

comparison \[1\] / comparability / different · \["metric\_definition", "preprocessing", "software\_dependencies", "split"\]

comparison \[1\] / comparability / reported / dataset · \["iris", "wine"\]

comparison \[1\] / comparability / reported / dataset\_version · \[\]

comparison \[1\] / comparability / reported / samples · \[\]

comparison \[1\] / comparability / reported / algorithm · \["kmeans"\]

comparison \[1\] / comparability / reported / task · \[\]

comparison \[1\] / comparability / reported / target\_column · \[\]

comparison \[1\] / comparability / reported / features · \[\]

comparison \[1\] / comparability / reported / split · \["useallrowsandallfeaturecolumns;donotshuffle,split,deduplicate,imputeorremoveoutliers"\]

comparison \[1\] / comparability / reported / protocol · \[\]

comparison \[1\] / comparability / reported / random\_seed · \["42"\]

comparison \[1\] / comparability / reported / metric\_definition · \["silhouette\_score\_x\_predicted\_labels\_metric\_euclidean"\]

comparison \[1\] / comparability / reported / hyperparameters · \["init=k-means++,n\_init=10,random\_state=42,max\_iter=300,tol=0.0001,algorithm=lloyd.fit", "k=2", "k=3"\]

comparison \[1\] / comparability / reported / preprocessing · \["applystandardscaler(with\_mean=true,with\_std=true)totheentireunlabeledfeaturematrixbeforeclustering"\]

comparison \[1\] / comparability / reported / hardware · \[\]

comparison \[1\] / comparability / reported / software\_dependencies · \["runtime:python3.12.16,scikit-learn1.8.0,numpy2.3.5.onecputhreadrequested"\]

comparison \[1\] / comparability / reported / statistics · \[\]

comparison \[1\] / comparability / executed / dataset · Wine

comparison \[1\] / comparability / executed / dataset\_version · scikit-learn 1.5.2

comparison \[1\] / comparability / executed / samples · 178

comparison \[1\] / comparability / executed / algorithm · kmeans

comparison \[1\] / comparability / executed / task · clustering

comparison \[1\] / comparability / executed / target\_column · none

comparison \[1\] / comparability / executed / features · alcohol, malic\_acid, ash, alcalinity\_of\_ash, magnesium, total\_phenols, flavanoids, nonflavanoid\_phenols, proanthocyanins, color\_intensity, hue, od280/od315\_of\_diluted\_wines, proline

comparison \[1\] / comparability / executed / split · full

comparison \[1\] / comparability / executed / protocol · full

comparison \[1\] / comparability / executed / random\_seed · 42

comparison \[1\] / comparability / executed / metric\_definition · silhouette

comparison \[1\] / comparability / executed / hyperparameters · algorithm=lloyd, init=k-means++, max\_iter=300, n\_clusters=2, n\_init=10, tol=0.0001

comparison \[1\] / comparability / executed / preprocessing · balance=none, categorical=\[\], encoding=one\_hot, missing\_values=median, numeric=\['alcohol', 'malic\_acid', 'ash', 'alcalinity\_of\_ash', 'magnesium', 'total\_phenols', 'flavanoids', 'nonflavanoid\_phenols', 'proanthocyanins', 'color\_intensity', 'hue', 'od280/od315\_of\_diluted\_wines', 'proline'\], outliers=none, pca=None, remove\_constants=False, scaling=standard

comparison \[1\] / comparability / executed / hardware · aarch64

comparison \[1\] / comparability / executed / software\_dependencies · numpy=2.2.6, pandas=2.3.3, scikit-learn=1.5.2, scipy=1.13.1

comparison \[1\] / comparability / executed / statistics · single evaluation

comparison \[1\] / comparability / phase\_two / status · not\_directly\_comparable

comparison \[1\] / comparability / phase\_two / different · \["split", "metric\_definition", "preprocessing"\]

comparison \[1\] / comparability / phase\_two / missing · \["dataset", "dataset\_version", "protocol", "task", "hyperparameters", "statistics"\]

comparison \[1\] / comparability / phase\_two / reasons · \["Silhouette depends on distances in the fitted feature space. Scores across preprocessing choices cannot establish model superiority.", "Different split", "Different metric\_definition", "Different preprocessing", "Missing or ambiguous dataset", "Missing or ambiguous dataset\_version", "Missing or ambiguous protocol", "Missing or ambiguous task", "Missing or ambiguous hyperparameters", "Missing or ambiguous statistics"\]

comparison \[1\] / explanation · \["Different metric\_definition", "Different preprocessing", "Different software\_dependencies", "Different split", "Missing or ambiguous dataset", "Missing or ambiguous dataset\_version", "Missing or ambiguous features", "Missing or ambiguous hardware", "Missing or ambiguous hyperparameters", "Missing or ambiguous protocol", "Missing or ambiguous samples", "Missing or ambiguous statistics", "Missing or ambiguous target\_column", "Missing or ambiguous task", "Metric needs an accepted, literal source citation"\]

discrepancies \[1\] / setting · metric\_definition

discrepancies \[1\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[1\] / observed\_difference / published · 0.259317

discrepancies \[1\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[1\] / observed\_difference / signed · -4.4468e-08

discrepancies \[1\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[1\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[1\] / observed\_difference / unit · native

discrepancies \[1\] / observed\_difference / tolerance · 0.02

discrepancies \[1\] / observed\_difference / within · true

discrepancies \[1\] / observed\_difference / direction · higher

discrepancies \[1\] / basis · documented mismatch

discrepancies \[1\] / evidence / reported · \["silhouette\_score\_x\_predicted\_labels\_metric\_euclidean"\]

discrepancies \[1\] / evidence / actual · silhouette

discrepancies \[1\] / recommendation · Review the cited methods and confirm metric definition. Its effect is hypothetical.

discrepancies \[2\] / setting · preprocessing

discrepancies \[2\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[2\] / observed\_difference / published · 0.259317

discrepancies \[2\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[2\] / observed\_difference / signed · -4.4468e-08

discrepancies \[2\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[2\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[2\] / observed\_difference / unit · native

discrepancies \[2\] / observed\_difference / tolerance · 0.02

discrepancies \[2\] / observed\_difference / within · true

discrepancies \[2\] / observed\_difference / direction · higher

discrepancies \[2\] / basis · documented mismatch

discrepancies \[2\] / evidence / reported · \["applystandardscaler(with\_mean=true,with\_std=true)totheentireunlabeledfeaturematrixbeforeclustering"\]

discrepancies \[2\] / evidence / actual · balance=none, categorical=\[\], encoding=one\_hot, missing\_values=median, numeric=\['alcohol', 'malic\_acid', 'ash', 'alcalinity\_of\_ash', 'magnesium', 'total\_phenols', 'flavanoids', 'nonflavanoid\_phenols', 'proanthocyanins', 'color\_intensity', 'hue', 'od280/od315\_of\_diluted\_wines', 'proline'\], outliers=none, pca=None, remove\_constants=False, scaling=standard

discrepancies \[2\] / recommendation · Review the cited methods and confirm preprocessing. Its effect is hypothetical.

discrepancies \[3\] / setting · software\_dependencies

discrepancies \[3\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[3\] / observed\_difference / published · 0.259317

discrepancies \[3\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[3\] / observed\_difference / signed · -4.4468e-08

discrepancies \[3\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[3\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[3\] / observed\_difference / unit · native

discrepancies \[3\] / observed\_difference / tolerance · 0.02

discrepancies \[3\] / observed\_difference / within · true

discrepancies \[3\] / observed\_difference / direction · higher

discrepancies \[3\] / basis · documented mismatch

discrepancies \[3\] / evidence / reported · \["runtime:python3.12.16,scikit-learn1.8.0,numpy2.3.5.onecputhreadrequested"\]

discrepancies \[3\] / evidence / actual · numpy=2.2.6, pandas=2.3.3, scikit-learn=1.5.2, scipy=1.13.1

discrepancies \[3\] / recommendation · Review the cited methods and confirm software dependencies. Its effect is hypothetical.

discrepancies \[4\] / setting · split

discrepancies \[4\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[4\] / observed\_difference / published · 0.259317

discrepancies \[4\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[4\] / observed\_difference / signed · -4.4468e-08

discrepancies \[4\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[4\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[4\] / observed\_difference / unit · native

discrepancies \[4\] / observed\_difference / tolerance · 0.02

discrepancies \[4\] / observed\_difference / within · true

discrepancies \[4\] / observed\_difference / direction · higher

discrepancies \[4\] / basis · documented mismatch

discrepancies \[4\] / evidence / reported · \["useallrowsandallfeaturecolumns;donotshuffle,split,deduplicate,imputeorremoveoutliers"\]

discrepancies \[4\] / evidence / actual · full

discrepancies \[4\] / recommendation · Review the cited methods and confirm split. Its effect is hypothetical.

discrepancies \[5\] / setting · dataset

discrepancies \[5\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[5\] / observed\_difference / published · 0.259317

discrepancies \[5\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[5\] / observed\_difference / signed · -4.4468e-08

discrepancies \[5\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[5\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[5\] / observed\_difference / unit · native

discrepancies \[5\] / observed\_difference / tolerance · 0.02

discrepancies \[5\] / observed\_difference / within · true

discrepancies \[5\] / observed\_difference / direction · higher

discrepancies \[5\] / basis · missing evidence

discrepancies \[5\] / evidence / reported · \["iris", "wine"\]

discrepancies \[5\] / evidence / actual · Wine

discrepancies \[5\] / recommendation · Review the cited methods and confirm dataset. Its effect is hypothetical.

discrepancies \[6\] / setting · dataset\_version

discrepancies \[6\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[6\] / observed\_difference / published · 0.259317

discrepancies \[6\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[6\] / observed\_difference / signed · -4.4468e-08

discrepancies \[6\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[6\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[6\] / observed\_difference / unit · native

discrepancies \[6\] / observed\_difference / tolerance · 0.02

discrepancies \[6\] / observed\_difference / within · true

discrepancies \[6\] / observed\_difference / direction · higher

discrepancies \[6\] / basis · missing evidence

discrepancies \[6\] / evidence / reported · \[\]

discrepancies \[6\] / evidence / actual · scikit-learn 1.5.2

discrepancies \[6\] / recommendation · Review the cited methods and confirm dataset version. Its effect is hypothetical.

discrepancies \[7\] / setting · features

discrepancies \[7\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[7\] / observed\_difference / published · 0.259317

discrepancies \[7\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[7\] / observed\_difference / signed · -4.4468e-08

discrepancies \[7\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[7\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[7\] / observed\_difference / unit · native

discrepancies \[7\] / observed\_difference / tolerance · 0.02

discrepancies \[7\] / observed\_difference / within · true

discrepancies \[7\] / observed\_difference / direction · higher

discrepancies \[7\] / basis · missing evidence

discrepancies \[7\] / evidence / reported · \[\]

discrepancies \[7\] / evidence / actual · alcohol, malic\_acid, ash, alcalinity\_of\_ash, magnesium, total\_phenols, flavanoids, nonflavanoid\_phenols, proanthocyanins, color\_intensity, hue, od280/od315\_of\_diluted\_wines, proline

discrepancies \[7\] / recommendation · Review the cited methods and confirm features. Its effect is hypothetical.

discrepancies \[8\] / setting · hardware

discrepancies \[8\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[8\] / observed\_difference / published · 0.259317

discrepancies \[8\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[8\] / observed\_difference / signed · -4.4468e-08

discrepancies \[8\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[8\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[8\] / observed\_difference / unit · native

discrepancies \[8\] / observed\_difference / tolerance · 0.02

discrepancies \[8\] / observed\_difference / within · true

discrepancies \[8\] / observed\_difference / direction · higher

discrepancies \[8\] / basis · missing evidence

discrepancies \[8\] / evidence / reported · \[\]

discrepancies \[8\] / evidence / actual · aarch64

discrepancies \[8\] / recommendation · Review the cited methods and confirm hardware. Its effect is hypothetical.

discrepancies \[9\] / setting · hyperparameters

discrepancies \[9\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[9\] / observed\_difference / published · 0.259317

discrepancies \[9\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[9\] / observed\_difference / signed · -4.4468e-08

discrepancies \[9\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[9\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[9\] / observed\_difference / unit · native

discrepancies \[9\] / observed\_difference / tolerance · 0.02

discrepancies \[9\] / observed\_difference / within · true

discrepancies \[9\] / observed\_difference / direction · higher

discrepancies \[9\] / basis · missing evidence

discrepancies \[9\] / evidence / reported · \["init=k-means++,n\_init=10,random\_state=42,max\_iter=300,tol=0.0001,algorithm=lloyd.fit", "k=2", "k=3"\]

discrepancies \[9\] / evidence / actual · algorithm=lloyd, init=k-means++, max\_iter=300, n\_clusters=2, n\_init=10, tol=0.0001

discrepancies \[9\] / recommendation · Review the cited methods and confirm hyperparameters. Its effect is hypothetical.

discrepancies \[10\] / setting · protocol

discrepancies \[10\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[10\] / observed\_difference / published · 0.259317

discrepancies \[10\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[10\] / observed\_difference / signed · -4.4468e-08

discrepancies \[10\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[10\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[10\] / observed\_difference / unit · native

discrepancies \[10\] / observed\_difference / tolerance · 0.02

discrepancies \[10\] / observed\_difference / within · true

discrepancies \[10\] / observed\_difference / direction · higher

discrepancies \[10\] / basis · missing evidence

discrepancies \[10\] / evidence / reported · \[\]

discrepancies \[10\] / evidence / actual · full

discrepancies \[10\] / recommendation · Review the cited methods and confirm protocol. Its effect is hypothetical.

discrepancies \[11\] / setting · samples

discrepancies \[11\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[11\] / observed\_difference / published · 0.259317

discrepancies \[11\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[11\] / observed\_difference / signed · -4.4468e-08

discrepancies \[11\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[11\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[11\] / observed\_difference / unit · native

discrepancies \[11\] / observed\_difference / tolerance · 0.02

discrepancies \[11\] / observed\_difference / within · true

discrepancies \[11\] / observed\_difference / direction · higher

discrepancies \[11\] / basis · missing evidence

discrepancies \[11\] / evidence / reported · \[\]

discrepancies \[11\] / evidence / actual · 178

discrepancies \[11\] / recommendation · Review the cited methods and confirm samples. Its effect is hypothetical.

discrepancies \[12\] / setting · statistics

discrepancies \[12\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[12\] / observed\_difference / published · 0.259317

discrepancies \[12\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[12\] / observed\_difference / signed · -4.4468e-08

discrepancies \[12\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[12\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[12\] / observed\_difference / unit · native

discrepancies \[12\] / observed\_difference / tolerance · 0.02

discrepancies \[12\] / observed\_difference / within · true

discrepancies \[12\] / observed\_difference / direction · higher

discrepancies \[12\] / basis · missing evidence

discrepancies \[12\] / evidence / reported · \[\]

discrepancies \[12\] / evidence / actual · single evaluation

discrepancies \[12\] / recommendation · Review the cited methods and confirm statistics. Its effect is hypothetical.

discrepancies \[13\] / setting · target\_column

discrepancies \[13\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[13\] / observed\_difference / published · 0.259317

discrepancies \[13\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[13\] / observed\_difference / signed · -4.4468e-08

discrepancies \[13\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[13\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[13\] / observed\_difference / unit · native

discrepancies \[13\] / observed\_difference / tolerance · 0.02

discrepancies \[13\] / observed\_difference / within · true

discrepancies \[13\] / observed\_difference / direction · higher

discrepancies \[13\] / basis · missing evidence

discrepancies \[13\] / evidence / reported · \[\]

discrepancies \[13\] / evidence / actual · none

discrepancies \[13\] / recommendation · Review the cited methods and confirm target column. Its effect is hypothetical.

discrepancies \[14\] / setting · task

discrepancies \[14\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

discrepancies \[14\] / observed\_difference / published · 0.259317

discrepancies \[14\] / observed\_difference / observed · 0.25931695553182543

discrepancies \[14\] / observed\_difference / signed · -4.4468e-08

discrepancies \[14\] / observed\_difference / absolute · 4.4468e-08

discrepancies \[14\] / observed\_difference / relative · -1.7148123725016098e-07

discrepancies \[14\] / observed\_difference / unit · native

discrepancies \[14\] / observed\_difference / tolerance · 0.02

discrepancies \[14\] / observed\_difference / within · true

discrepancies \[14\] / observed\_difference / direction · higher

discrepancies \[14\] / basis · missing evidence

discrepancies \[14\] / evidence / reported · \[\]

discrepancies \[14\] / evidence / actual · clustering

discrepancies \[14\] / recommendation · Review the cited methods and confirm task. Its effect is hypothetical.

discrepancies \[15\] / setting · protocol review

discrepancies \[15\] / basis · documented deviation

discrepancies \[15\] / evidence · Software versions differ from fixture. The worker pins Python 3.11, NumPy 2.2.6 and scikit-learn 1.5.2.

discrepancies \[15\] / recommendation · Inspect the approved version and cited methods. The impact is unknown.

configuration / features · \["alcohol", "malic\_acid", "ash", "alcalinity\_of\_ash", "magnesium", "total\_phenols", "flavanoids", "nonflavanoid\_phenols", "proanthocyanins", "color\_intensity", "hue", "od280/od315\_of\_diluted\_wines", "proline"\]

configuration / split\_configuration / strategy · full

configuration / split\_configuration / test\_size · 0.2

configuration / split\_configuration / validation\_size · 0.15

configuration / split\_configuration / folds · 5

configuration / split\_configuration / random\_seed · 42

configuration / split\_configuration / group\_column · null

configuration / split\_configuration / time\_column · null

configuration / algorithm · kmeans

configuration / hyperparameters / n\_clusters · 2

configuration / hyperparameters / init · k-means++

configuration / hyperparameters / n\_init · 10

configuration / hyperparameters / max\_iter · 300

configuration / hyperparameters / tol · 0.0001

configuration / hyperparameters / algorithm · lloyd

configuration / preprocessing / missing\_values · median

configuration / preprocessing / scaling · standard

configuration / preprocessing / encoding · one\_hot

configuration / preprocessing / categorical · \[\]

configuration / preprocessing / numeric · \["alcohol", "malic\_acid", "ash", "alcalinity\_of\_ash", "magnesium", "total\_phenols", "flavanoids", "nonflavanoid\_phenols", "proanthocyanins", "color\_intensity", "hue", "od280/od315\_of\_diluted\_wines", "proline"\]

configuration / preprocessing / balance · none

configuration / preprocessing / outliers · none

configuration / preprocessing / remove\_constants · false

configuration / preprocessing / pca · null

configuration / evaluation\_metrics · \["silhouette"\]

configuration / verification\_tolerance / silhouette · 0.02

configuration / assumptions · \["Synthetic software fixture only. Retain all rows and all unlabeled numeric features. No missing cells to impute.", "Confirm preprocessing against the cited methods."\]

configuration / methodology\_deviations · \["Software versions differ from fixture. The worker pins Python 3.11, NumPy 2.2.6 and scikit-learn 1.5.2."\]

configuration / positive\_label · null

configuration / experiment\_id · 2fa4d47e-1e84-4e22-8dd9-79149cec3fb2

configuration / version · 1

configuration / workspace\_id · 1

configuration / paper\_id · 2

configuration / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / paper\_sha256 · ca194b55c113bde62235523c3c72e4f0a9865665f89e8139f773c992fdc5b539

configuration / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

configuration / objective · Wine at k=2 achieves silhouette 0.259317

configuration / dataset\_id · 08dab779-28ec-4a24-9eb9-c345cb132e2a

configuration / dataset\_version · 1

configuration / dataset / id · 08dab779-28ec-4a24-9eb9-c345cb132e2a

configuration / dataset / workspace\_id · 1

configuration / dataset / owner\_id · 1

configuration / dataset / name · Wine

configuration / dataset / description · 

configuration / dataset / archived · false

configuration / dataset / version · 1

configuration / dataset / version\_id · 1c413fd4-01f9-4d06-9508-0bd0a451ae78

configuration / dataset / paper\_id · null

configuration / dataset / claim\_id · null

configuration / dataset / created\_at · 2026-12-22T09:12:34.096370+00:00

configuration / dataset / status · analyzed

configuration / dataset / sha256 · 380c9275f43fdaeada5c66ef9c7a6e70bb36b6516570c81622e4ab99546366af

configuration / dataset / filename · Wine.csv

configuration / dataset / format · csv

configuration / dataset / bytes · 11898

configuration / dataset / table\_hash · 69a4028f7f7ac97997dede9bc4c472ae2fd6106f95e0da608b43acfcfc21ba62

configuration / dataset / source / provider · upload

configuration / dataset / source / version · scikit-learn 1.5.2

configuration / dataset / source / license · 

configuration / dataset / task\_type · clustering

configuration / dataset / target\_column · null

configuration / dataset / rows · 178

configuration / dataset / features · 13

configuration / dataset / warnings · 0

configuration / task\_type · clustering

configuration / target\_column · null

configuration / baseline · kmeans

configuration / quality\_hash · d4bca09d04b2f00dbda4a11bbc5cf7e059744158056664dc0e346c4be6edc548

configuration / split\_id · 1a6ac961-a026-475b-9a74-0b5d03ec42cb

configuration / split\_hash · 7ca14016ba517077ca68deabdb26a64c12c8362811c9ca268d607957bb13b058

configuration / leakage · \[\]

configuration / origins / features · user specified

configuration / origins / split\_configuration.strategy · user specified

configuration / origins / split\_configuration.test\_size · proposed assumption

configuration / origins / split\_configuration.validation\_size · proposed assumption

configuration / origins / split\_configuration.folds · proposed assumption

configuration / origins / split\_configuration.random\_seed · user specified

configuration / origins / split\_configuration.group\_column · proposed assumption

configuration / origins / split\_configuration.time\_column · proposed assumption

configuration / origins / algorithm · user specified

configuration / origins / hyperparameters.n\_clusters · user specified

configuration / origins / hyperparameters.init · user specified

configuration / origins / hyperparameters.n\_init · user specified

configuration / origins / hyperparameters.max\_iter · user specified

configuration / origins / hyperparameters.tol · user specified

configuration / origins / hyperparameters.algorithm · user specified

configuration / origins / preprocessing.missing\_values · proposed assumption

configuration / origins / preprocessing.scaling · user specified

configuration / origins / preprocessing.encoding · proposed assumption

configuration / origins / preprocessing.categorical · proposed assumption

configuration / origins / preprocessing.numeric · proposed assumption

configuration / origins / preprocessing.balance · proposed assumption

configuration / origins / preprocessing.outliers · proposed assumption

configuration / origins / preprocessing.remove\_constants · proposed assumption

configuration / origins / preprocessing.pca · proposed assumption

configuration / origins / evaluation\_metrics · user specified

configuration / origins / verification\_tolerance.silhouette · user specified

configuration / origins / assumptions · user specified

configuration / origins / methodology\_deviations · user specified

configuration / origins / positive\_label · proposed assumption

configuration / origins / task\_type · user specified

configuration / origins / target\_column · user specified

configuration / origins / dataset\_id · user specified

configuration / origins / objective · reported

configuration / origins / published\_results · reported

configuration / origins / dependencies · proposed assumption

configuration / origins / resources · proposed assumption

configuration / origins / baseline · proposed assumption

configuration / published\_results \[1\] / id · aab0a3da-b92b-447d-874a-b7b8bce1d320

configuration / published\_results \[1\] / version · 1

configuration / published\_results \[1\] / review · pending

configuration / published\_results \[1\] / reported / claim\_text · Wine at k=2 achieves silhouette 0.259317

configuration / published\_results \[1\] / reported / claim\_type · performance

configuration / published\_results \[1\] / reported / algorithm · KMeans

configuration / published\_results \[1\] / reported / dataset · Wine

configuration / published\_results \[1\] / reported / metric · silhouette

configuration / published\_results \[1\] / reported / reported\_value · 0.259317

configuration / published\_results \[1\] / reported / unit · null

configuration / published\_results \[1\] / reported / experimental\_settings / init · k-means++

configuration / published\_results \[1\] / reported / experimental\_settings / n\_init · 10

configuration / published\_results \[1\] / reported / experimental\_settings / random\_state · 42

configuration / published\_results \[1\] / reported / experimental\_settings / max\_iter · 300

configuration / published\_results \[1\] / reported / experimental\_settings / tol · 0.0001

configuration / published\_results \[1\] / reported / experimental\_settings / algorithm · lloyd

configuration / published\_results \[1\] / reported / experimental\_settings / scaling · standard

configuration / published\_results \[1\] / reported / experimental\_settings / metric · euclidean

configuration / published\_results \[1\] / reported / experimental\_settings / split · full

configuration / published\_results \[1\] / reported / experimental\_settings / n\_clusters · 2

configuration / published\_results \[1\] / reported / testable · true

configuration / published\_results \[1\] / reported / missing\_information · \[\]

configuration / published\_results \[1\] / reported / basis · reported

configuration / published\_results \[1\] / evidence \[1\] / page\_number · 2

configuration / published\_results \[1\] / evidence \[1\] / section · Results

configuration / published\_results \[1\] / evidence \[1\] / evidence\_text · Wine at k=2 achieves silhouette 0.259317

configuration / published\_results \[1\] / evidence \[2\] / page\_number · 1

configuration / published\_results \[1\] / evidence \[2\] / section · Experimental Setup

configuration / published\_results \[1\] / evidence \[2\] / evidence\_text · KMeans: init=k-means++, n\_init=10, random\_state=42, max\_iter=300, tol=0.0001, algorithm=lloyd. Fit

configuration / published\_results \[1\] / evidence \[3\] / page\_number · 1

configuration / published\_results \[1\] / evidence \[3\] / section · Dataset Description

configuration / published\_results \[1\] / evidence \[3\] / evidence\_text · Apply StandardScaler (with\_mean=True, with\_std=True) to the entire unlabeled feature matrix before clustering.

configuration / published\_results \[1\] / evidence \[4\] / page\_number · 1

configuration / published\_results \[1\] / evidence \[4\] / section · Experimental Setup

configuration / published\_results \[1\] / evidence \[4\] / evidence\_text · silhouette\_score(X, predicted\_labels, metric=euclidean)

configuration / published\_results \[1\] / evidence \[5\] / page\_number · 1

configuration / published\_results \[1\] / evidence \[5\] / section · Dataset Description

configuration / published\_results \[1\] / evidence \[5\] / evidence\_text · Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers.

configuration / published\_results \[1\] / evidence \[6\] / page\_number · 1

configuration / published\_results \[1\] / evidence \[6\] / section · Dataset Description

configuration / published\_results \[1\] / evidence \[6\] / evidence\_text · Target labels are excluded from all computations.

configuration / published\_results \[1\] / evidence \[7\] / page\_number · 1

configuration / published\_results \[1\] / evidence \[7\] / section · Experimental Setup

configuration / published\_results \[1\] / evidence \[7\] / evidence\_text · Runtime: Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5. One CPU thread requested.

configuration / sources / retrieved \[1\] / chunk\_id · 7dd91815-f787-5fa8-8dd8-78f103cce329

configuration / sources / retrieved \[1\] / paper\_id · 2

configuration / sources / retrieved \[1\] / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / retrieved \[1\] / page\_number · 2

configuration / sources / retrieved \[1\] / section · Results

configuration / sources / retrieved \[1\] / evidence\_text · Wine at k=2 achieves silhouette 0.259317

configuration / sources / retrieved \[1\] / content\_type · scientific\_claim

configuration / sources / retrieved \[1\] / source\_version · 1

configuration / sources / retrieved \[1\] / source\_element\_ids · \["aab0a3da-b92b-447d-874a-b7b8bce1d320", 15\]

configuration / sources / retrieved \[1\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

configuration / sources / retrieved \[1\] / review · pending

configuration / sources / retrieved \[1\] / relationships · \[\]

configuration / sources / retrieved \[2\] / chunk\_id · cc34aec3-b86c-5c4c-a75a-5c2d329cda55

configuration / sources / retrieved \[2\] / paper\_id · 2

configuration / sources / retrieved \[2\] / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / retrieved \[2\] / page\_number · 2

configuration / sources / retrieved \[2\] / section · Results

configuration / sources / retrieved \[2\] / evidence\_text · Wine at k=3 achieves silhouette 0.284859

configuration / sources / retrieved \[2\] / content\_type · scientific\_claim

configuration / sources / retrieved \[2\] / source\_version · 1

configuration / sources / retrieved \[2\] / source\_element\_ids · \["f7f56d7b-4e1d-401e-9e99-34bf2a57f069", 22\]

configuration / sources / retrieved \[2\] / claim\_id · f7f56d7b-4e1d-401e-9e99-34bf2a57f069

configuration / sources / retrieved \[2\] / review · pending

configuration / sources / retrieved \[2\] / relationships · \[\]

configuration / sources / retrieved \[3\] / chunk\_id · d768fe22-d177-5d98-a61e-2a9261218ffe

configuration / sources / retrieved \[3\] / paper\_id · 2

configuration / sources / retrieved \[3\] / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / retrieved \[3\] / page\_number · 2

configuration / sources / retrieved \[3\] / section · Results

configuration / sources / retrieved \[3\] / evidence\_text · Iris at k=2 achieves silhouette 0.581750

configuration / sources / retrieved \[3\] / content\_type · scientific\_claim

configuration / sources / retrieved \[3\] / source\_version · 1

configuration / sources / retrieved \[3\] / source\_element\_ids · \["826fe546-96ce-41aa-aee8-d4c05819d0dc", 1\]

configuration / sources / retrieved \[3\] / claim\_id · 826fe546-96ce-41aa-aee8-d4c05819d0dc

configuration / sources / retrieved \[3\] / review · pending

configuration / sources / retrieved \[3\] / relationships · \[\]

configuration / sources / retrieved \[4\] / chunk\_id · 1e72d27a-b887-501d-8fc9-ffece0cb1501

configuration / sources / retrieved \[4\] / paper\_id · 2

configuration / sources / retrieved \[4\] / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / retrieved \[4\] / page\_number · 2

configuration / sources / retrieved \[4\] / section · Results

configuration / sources / retrieved \[4\] / evidence\_text · Iris at k=3 achieves silhouette 0.459948

configuration / sources / retrieved \[4\] / content\_type · scientific\_claim

configuration / sources / retrieved \[4\] / source\_version · 1

configuration / sources / retrieved \[4\] / source\_element\_ids · \["b3c951ce-57e5-4475-9c95-e4b57b2a84e7", 8\]

configuration / sources / retrieved \[4\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

configuration / sources / retrieved \[4\] / review · pending

configuration / sources / retrieved \[4\] / relationships · \[\]

configuration / sources / retrieved \[5\] / chunk\_id · 5f377ccd-2729-535b-bb8e-3c505137ea98

configuration / sources / retrieved \[5\] / paper\_id · 2

configuration / sources / retrieved \[5\] / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / retrieved \[5\] / page\_number · 2

configuration / sources / retrieved \[5\] / section · Table

configuration / sources / retrieved \[5\] / evidence\_text · Table 2 reports actual results obtained using the supplied protocol. Silhouette is unitless; higher values indicate better internal separation under the specified representation. Inertia is the within-cluster sum of squared distances. Dataset = Wine \| k = 2 \| Silhouette = 0.259317 \| Inertia = 1658.7589 \| Iterations = 4

configuration / sources / retrieved \[5\] / content\_type · table

configuration / sources / retrieved \[5\] / source\_version · 1

configuration / sources / retrieved \[5\] / source\_element\_ids · \[4\]

configuration / sources / retrieved \[5\] / columns · \["Dataset", "k", "Silhouette", "Inertia", "Iterations"\]

configuration / sources / retrieved \[5\] / row · \["Wine", "2", "0.259317", "1658.7589", "4"\]

configuration / sources / retrieved \[5\] / row\_index · 2

configuration / sources / retrieved \[5\] / relationships · \[\]

configuration / sources / facts / preprocessing \[1\] / value · Apply StandardScaler (with\_mean=True, with\_std=True) to the entire unlabeled feature matrix before clustering

configuration / sources / facts / preprocessing \[1\] / page · 1

configuration / sources / facts / preprocessing \[1\] / chunk\_id · a8a3f782-935c-531d-aa8b-a93b635479a7

configuration / sources / facts / split \[1\] / value · Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers

configuration / sources / facts / split \[1\] / page · 1

configuration / sources / facts / split \[1\] / chunk\_id · a8a3f782-935c-531d-aa8b-a93b635479a7

configuration / sources / facts / training \[1\] / value · Target labels are excluded from all computations

configuration / sources / facts / training \[1\] / page · 1

configuration / sources / facts / training \[1\] / chunk\_id · a8a3f782-935c-531d-aa8b-a93b635479a7

configuration / sources / facts / proposed\_algorithm \[1\] / value · KMeans

configuration / sources / facts / proposed\_algorithm \[1\] / page · 1

configuration / sources / facts / proposed\_algorithm \[1\] / chunk\_id · 59005fe9-2292-58c6-b1f1-4dd18a82cac4

configuration / sources / facts / hyperparameters \[1\] / value · init=k-means++, n\_init=10, random\_state=42, max\_iter=300, tol=0.0001, algorithm=lloyd. Fit

configuration / sources / facts / hyperparameters \[1\] / page · 1

configuration / sources / facts / hyperparameters \[1\] / chunk\_id · 59005fe9-2292-58c6-b1f1-4dd18a82cac4

configuration / sources / facts / hyperparameters \[2\] / value · k=2

configuration / sources / facts / hyperparameters \[2\] / page · 2

configuration / sources / facts / hyperparameters \[2\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / hyperparameters \[3\] / value · k=3

configuration / sources / facts / hyperparameters \[3\] / page · 2

configuration / sources / facts / hyperparameters \[3\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / hyperparameters \[4\] / value · k=2

configuration / sources / facts / hyperparameters \[4\] / page · 2

configuration / sources / facts / hyperparameters \[4\] / chunk\_id · d768fe22-d177-5d98-a61e-2a9261218ffe

configuration / sources / facts / hyperparameters \[5\] / value · k=3

configuration / sources / facts / hyperparameters \[5\] / page · 2

configuration / sources / facts / hyperparameters \[5\] / chunk\_id · 1e72d27a-b887-501d-8fc9-ffece0cb1501

configuration / sources / facts / hyperparameters \[6\] / value · k=2

configuration / sources / facts / hyperparameters \[6\] / page · 2

configuration / sources / facts / hyperparameters \[6\] / chunk\_id · 7dd91815-f787-5fa8-8dd8-78f103cce329

configuration / sources / facts / hyperparameters \[7\] / value · k=3

configuration / sources / facts / hyperparameters \[7\] / page · 2

configuration / sources / facts / hyperparameters \[7\] / chunk\_id · cc34aec3-b86c-5c4c-a75a-5c2d329cda55

configuration / sources / facts / random\_seed \[1\] / value · 42

configuration / sources / facts / random\_seed \[1\] / page · 1

configuration / sources / facts / random\_seed \[1\] / chunk\_id · 59005fe9-2292-58c6-b1f1-4dd18a82cac4

configuration / sources / facts / metric\_definition \[1\] / value · silhouette\_score(X, predicted\_labels, metric=euclidean)

configuration / sources / facts / metric\_definition \[1\] / page · 1

configuration / sources / facts / metric\_definition \[1\] / chunk\_id · 59005fe9-2292-58c6-b1f1-4dd18a82cac4

configuration / sources / facts / software\_dependencies \[1\] / value · Runtime: Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5. One CPU thread requested

configuration / sources / facts / software\_dependencies \[1\] / page · 1

configuration / sources / facts / software\_dependencies \[1\] / chunk\_id · 59005fe9-2292-58c6-b1f1-4dd18a82cac4

configuration / sources / facts / dataset \[1\] / value · Iris

configuration / sources / facts / dataset \[1\] / page · 2

configuration / sources / facts / dataset \[1\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / dataset \[2\] / value · Wine

configuration / sources / facts / dataset \[2\] / page · 2

configuration / sources / facts / dataset \[2\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / dataset \[3\] / value · Iris

configuration / sources / facts / dataset \[3\] / page · 1

configuration / sources / facts / dataset \[3\] / chunk\_id · f4ff7812-d2e9-5f94-bffb-e5b161aad131

configuration / sources / facts / dataset \[4\] / value · Wine

configuration / sources / facts / dataset \[4\] / page · 1

configuration / sources / facts / dataset \[4\] / chunk\_id · e53f5615-d290-5ebc-8507-95abaa641e7e

configuration / sources / facts / dataset \[5\] / value · Iris

configuration / sources / facts / dataset \[5\] / page · 2

configuration / sources / facts / dataset \[5\] / chunk\_id · 8ddbe8e1-d6f4-5c29-ac16-01b158ca42ed

configuration / sources / facts / dataset \[6\] / value · Iris

configuration / sources / facts / dataset \[6\] / page · 2

configuration / sources / facts / dataset \[6\] / chunk\_id · 7b1d0055-4654-505b-926d-447c3d3dd88b

configuration / sources / facts / dataset \[7\] / value · Wine

configuration / sources / facts / dataset \[7\] / page · 2

configuration / sources / facts / dataset \[7\] / chunk\_id · 5f377ccd-2729-535b-bb8e-3c505137ea98

configuration / sources / facts / dataset \[8\] / value · Wine

configuration / sources / facts / dataset \[8\] / page · 2

configuration / sources / facts / dataset \[8\] / chunk\_id · dff312d6-a587-5aad-842d-0709cd9eb1a0

configuration / sources / facts / metric \[1\] / value · silhouette

configuration / sources / facts / metric \[1\] / page · 2

configuration / sources / facts / metric \[1\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / metric \[2\] / value · silhouette

configuration / sources / facts / metric \[2\] / page · 2

configuration / sources / facts / metric \[2\] / chunk\_id · d768fe22-d177-5d98-a61e-2a9261218ffe

configuration / sources / facts / metric \[3\] / value · silhouette

configuration / sources / facts / metric \[3\] / page · 2

configuration / sources / facts / metric \[3\] / chunk\_id · 1e72d27a-b887-501d-8fc9-ffece0cb1501

configuration / sources / facts / metric \[4\] / value · silhouette

configuration / sources / facts / metric \[4\] / page · 2

configuration / sources / facts / metric \[4\] / chunk\_id · 7dd91815-f787-5fa8-8dd8-78f103cce329

configuration / sources / facts / metric \[5\] / value · silhouette

configuration / sources / facts / metric \[5\] / page · 2

configuration / sources / facts / metric \[5\] / chunk\_id · cc34aec3-b86c-5c4c-a75a-5c2d329cda55

configuration / sources / facts / measurement \[1\] / value · Iris at k=2 achieves silhouette 0.581750

configuration / sources / facts / measurement \[1\] / page · 2

configuration / sources / facts / measurement \[1\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / measurement \[2\] / value · Iris at k=3 achieves silhouette 0.459948

configuration / sources / facts / measurement \[2\] / page · 2

configuration / sources / facts / measurement \[2\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / measurement \[3\] / value · Wine at k=2 achieves silhouette 0.259317

configuration / sources / facts / measurement \[3\] / page · 2

configuration / sources / facts / measurement \[3\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / measurement \[4\] / value · Wine at k=3 achieves silhouette 0.284859

configuration / sources / facts / measurement \[4\] / page · 2

configuration / sources / facts / measurement \[4\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / facts / measurement \[5\] / value · Iris at k=2 achieves silhouette 0.581750

configuration / sources / facts / measurement \[5\] / page · 2

configuration / sources / facts / measurement \[5\] / chunk\_id · d768fe22-d177-5d98-a61e-2a9261218ffe

configuration / sources / facts / measurement \[6\] / value · Iris at k=3 achieves silhouette 0.459948

configuration / sources / facts / measurement \[6\] / page · 2

configuration / sources / facts / measurement \[6\] / chunk\_id · 1e72d27a-b887-501d-8fc9-ffece0cb1501

configuration / sources / facts / measurement \[7\] / value · Wine at k=2 achieves silhouette 0.259317

configuration / sources / facts / measurement \[7\] / page · 2

configuration / sources / facts / measurement \[7\] / chunk\_id · 7dd91815-f787-5fa8-8dd8-78f103cce329

configuration / sources / facts / measurement \[8\] / value · Wine at k=3 achieves silhouette 0.284859

configuration / sources / facts / measurement \[8\] / page · 2

configuration / sources / facts / measurement \[8\] / chunk\_id · cc34aec3-b86c-5c4c-a75a-5c2d329cda55

configuration / sources / facts / limitation \[1\] / value · Limitations and research gap Standardization weights each feature by its observed variability

configuration / sources / facts / limitation \[1\] / page · 2

configuration / sources / facts / limitation \[1\] / chunk\_id · cbda1279-35d0-502e-b76d-aa15ef24be5c

configuration / sources / facts / limitation \[2\] / value · Its effect may differ across datasets, and standardized-space silhouettes are not directly interchangeable with raw-space silhouettes

configuration / sources / facts / limitation \[2\] / page · 2

configuration / sources / facts / limitation \[2\] / chunk\_id · cbda1279-35d0-502e-b76d-aa15ef24be5c

configuration / sources / facts / limitation \[3\] / value · The analysis uses only one random seed, two cluster counts, and internal scores on the fitting data

configuration / sources / facts / limitation \[3\] / page · 2

configuration / sources / facts / limitation \[3\] / chunk\_id · cbda1279-35d0-502e-b76d-aa15ef24be5c

configuration / sources / facts / limitation \[4\] / value · Repeated seeds, alternative clustering methods and external evaluation remain unexplored

configuration / sources / facts / limitation \[4\] / page · 2

configuration / sources / facts / limitation \[4\] / chunk\_id · cbda1279-35d0-502e-b76d-aa15ef24be5c

configuration / sources / facts / limitation \[5\] / value · Duplicate rows are retained and should be flagged by dataset profiling

configuration / sources / facts / limitation \[5\] / page · 2

configuration / sources / facts / limitation \[5\] / chunk\_id · cbda1279-35d0-502e-b76d-aa15ef24be5c

configuration / sources / facts / algorithm \[1\] / value · KMeans

configuration / sources / facts / algorithm \[1\] / page · 1

configuration / sources / facts / algorithm \[1\] / chunk\_id · 1d835bcf-f59b-5c89-951d-5d23f41c1ef6

configuration / sources / facts / algorithm \[2\] / value · KMeans

configuration / sources / facts / algorithm \[2\] / page · 1

configuration / sources / facts / algorithm \[2\] / chunk\_id · f8a1b30f-64a0-5580-b8a9-341704c5cf6f

configuration / sources / facts / algorithm \[3\] / value · KMeans

configuration / sources / facts / algorithm \[3\] / page · 1

configuration / sources / facts / algorithm \[3\] / chunk\_id · 2a25ce2e-0de1-5c7e-ab3a-68d3c66032ec

configuration / sources / facts / algorithm \[4\] / value · KMeans

configuration / sources / facts / algorithm \[4\] / page · 1

configuration / sources / facts / algorithm \[4\] / chunk\_id · dcec7814-a007-5da7-bc38-d2aa50fa706b

configuration / sources / graph \[1\] / subject · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / graph \[1\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[1\] / object · init=k-means++, n\_init=10, random\_state=42, max\_iter=300, tol=0.0001, algorithm=lloyd. Fit

configuration / sources / graph \[1\] / basis · reported

configuration / sources / graph \[1\] / chunk\_id · 59005fe9-2292-58c6-b1f1-4dd18a82cac4

configuration / sources / graph \[2\] / subject · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / graph \[2\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[2\] / object · k=2

configuration / sources / graph \[2\] / basis · reported

configuration / sources / graph \[2\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / graph \[3\] / subject · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / graph \[3\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[3\] / object · k=3

configuration / sources / graph \[3\] / basis · reported

configuration / sources / graph \[3\] / chunk\_id · dac2ceae-169e-5ec5-8e76-161eb8eff7db

configuration / sources / graph \[4\] / subject · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / graph \[4\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[4\] / object · k=2

configuration / sources / graph \[4\] / basis · reported

configuration / sources / graph \[4\] / chunk\_id · d768fe22-d177-5d98-a61e-2a9261218ffe

configuration / sources / graph \[5\] / subject · Runtime: Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5. One CPU thread requested.

configuration / sources / graph \[5\] / relation · CONCERNS

configuration / sources / graph \[5\] / object · Iris

configuration / sources / graph \[5\] / basis · inferred

configuration / sources / graph \[5\] / chunk\_id · d768fe22-d177-5d98-a61e-2a9261218ffe

configuration / sources / graph \[6\] / subject · Iris at k=2 achieves silhouette 0.581750

configuration / sources / graph \[6\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[6\] / object · k=2

configuration / sources / graph \[6\] / basis · inferred

configuration / sources / graph \[6\] / chunk\_id · d768fe22-d177-5d98-a61e-2a9261218ffe

configuration / sources / graph \[7\] / subject · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / graph \[7\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[7\] / object · k=3

configuration / sources / graph \[7\] / basis · reported

configuration / sources / graph \[7\] / chunk\_id · 1e72d27a-b887-501d-8fc9-ffece0cb1501

configuration / sources / graph \[8\] / subject · Runtime: Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5. One CPU thread requested.

configuration / sources / graph \[8\] / relation · CONCERNS

configuration / sources / graph \[8\] / object · Iris

configuration / sources / graph \[8\] / basis · inferred

configuration / sources / graph \[8\] / chunk\_id · 1e72d27a-b887-501d-8fc9-ffece0cb1501

configuration / sources / graph \[9\] / subject · Iris at k=3 achieves silhouette 0.459948

configuration / sources / graph \[9\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[9\] / object · k=3

configuration / sources / graph \[9\] / basis · inferred

configuration / sources / graph \[9\] / chunk\_id · 1e72d27a-b887-501d-8fc9-ffece0cb1501

configuration / sources / graph \[10\] / subject · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / graph \[10\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[10\] / object · k=2

configuration / sources / graph \[10\] / basis · reported

configuration / sources / graph \[10\] / chunk\_id · 7dd91815-f787-5fa8-8dd8-78f103cce329

configuration / sources / graph \[11\] / subject · Runtime: Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5. One CPU thread requested.

configuration / sources / graph \[11\] / relation · CONCERNS

configuration / sources / graph \[11\] / object · Wine

configuration / sources / graph \[11\] / basis · inferred

configuration / sources / graph \[11\] / chunk\_id · 7dd91815-f787-5fa8-8dd8-78f103cce329

configuration / sources / graph \[12\] / subject · Wine at k=2 achieves silhouette 0.259317

configuration / sources / graph \[12\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[12\] / object · k=2

configuration / sources / graph \[12\] / basis · inferred

configuration / sources / graph \[12\] / chunk\_id · 7dd91815-f787-5fa8-8dd8-78f103cce329

configuration / sources / graph \[13\] / subject · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / graph \[13\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[13\] / object · k=3

configuration / sources / graph \[13\] / basis · reported

configuration / sources / graph \[13\] / chunk\_id · cc34aec3-b86c-5c4c-a75a-5c2d329cda55

configuration / sources / graph \[14\] / subject · Runtime: Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5. One CPU thread requested.

configuration / sources / graph \[14\] / relation · CONCERNS

configuration / sources / graph \[14\] / object · Wine

configuration / sources / graph \[14\] / basis · inferred

configuration / sources / graph \[14\] / chunk\_id · cc34aec3-b86c-5c4c-a75a-5c2d329cda55

configuration / sources / graph \[15\] / subject · Wine at k=3 achieves silhouette 0.284859

configuration / sources / graph \[15\] / relation · USES\_CONFIGURATION

configuration / sources / graph \[15\] / object · k=3

configuration / sources / graph \[15\] / basis · inferred

configuration / sources / graph \[15\] / chunk\_id · cc34aec3-b86c-5c4c-a75a-5c2d329cda55

configuration / sources / requirements · 

configuration / sources / ai · null

configuration / resources / image\_id · 58664acb780406952b52c2dd9ad0ec4f72df7e35135dce0d99e16cd5ef8ad8c7

configuration / resources / timeout · 90

configuration / resources / memory\_mb · 768

configuration / resources / cpus · 1

configuration / resources / pids · 64

configuration / resources / output\_bytes · 8388608

configuration / resources / network · none

configuration / resources / uid · 65534

configuration / resources / extended · false

configuration / dependencies / numpy · 2.2.6

configuration / dependencies / scipy · 1.13.1

configuration / dependencies / pandas · 2.3.3

configuration / dependencies / scikit-learn · 1.5.2

configuration / limitations · \["Floating point libraries, CPU and thread scheduling can affect repeatability.", "Classification reports pool held-out predictions. Scalar metrics use the unweighted fold mean."\]

quality / rows · 178

quality / features · 13

quality / memory\_bytes · 18644

quality / types / numeric · 13

quality / columns / alcohol / type · numeric

quality / columns / alcohol / unique · 126

quality / columns / alcohol / missing · 0

quality / columns / alcohol / missing\_pct · 0.0

quality / columns / alcohol / placeholders · {}

quality / columns / alcohol / min · 11.03

quality / columns / alcohol / max · 14.83

quality / columns / alcohol / mean · 13.00061797752809

quality / columns / alcohol / median · 13.05

quality / columns / alcohol / std · 0.8118265380058575

quality / columns / alcohol / variance · 0.6590623278105759

quality / columns / alcohol / q1 · 12.362499999999999

quality / columns / alcohol / q3 · 13.6775

quality / columns / alcohol / iqr · 1.3150000000000013

quality / columns / alcohol / skewness · -0.051482331077134784

quality / columns / alcohol / histogram · \[1, 9, 9, 22, 23, 18, 23, 22, 25, 13, 11, 2\]

quality / columns / alcohol / edges · \[11.03, 11.346666666666666, 11.663333333333332, 11.98, 12.296666666666667, 12.613333333333333, 12.93, 13.246666666666666, 13.563333333333333, 13.879999999999999, 14.196666666666665, 14.513333333333334, 14.83\]

quality / columns / alcohol / iqr\_outliers · 0

quality / columns / alcohol / z\_outliers · 0

quality / columns / malic\_acid / type · numeric

quality / columns / malic\_acid / unique · 133

quality / columns / malic\_acid / missing · 0

quality / columns / malic\_acid / missing\_pct · 0.0

quality / columns / malic\_acid / placeholders · {}

quality / columns / malic\_acid / min · 0.74

quality / columns / malic\_acid / max · 5.8

quality / columns / malic\_acid / mean · 2.3363483146067416

quality / columns / malic\_acid / median · 1.8650000000000002

quality / columns / malic\_acid / std · 1.1171460976144627

quality / columns / malic\_acid / variance · 1.2480154034152224

quality / columns / malic\_acid / q1 · 1.6025

quality / columns / malic\_acid / q3 · 3.0825

quality / columns / malic\_acid / iqr · 1.48

quality / columns / malic\_acid / skewness · 1.0396511925814442

quality / columns / malic\_acid / histogram · \[14, 29, 57, 14, 14, 11, 10, 14, 6, 4, 2, 3\]

quality / columns / malic\_acid / edges · \[0.74, 1.1616666666666666, 1.5833333333333333, 2.005, 2.4266666666666667, 2.8483333333333336, 3.2699999999999996, 3.6916666666666664, 4.113333333333333, 4.535, 4.956666666666667, 5.378333333333333, 5.8\]

quality / columns / malic\_acid / iqr\_outliers · 3

quality / columns / malic\_acid / z\_outliers · 1

quality / columns / ash / type · numeric

quality / columns / ash / unique · 79

quality / columns / ash / missing · 0

quality / columns / ash / missing\_pct · 0.0

quality / columns / ash / placeholders · {}

quality / columns / ash / min · 1.36

quality / columns / ash / max · 3.23

quality / columns / ash / mean · 2.3665168539325845

quality / columns / ash / median · 2.36

quality / columns / ash / std · 0.27434400906081485

quality / columns / ash / variance · 0.07526463530756046

quality / columns / ash / q1 · 2.21

quality / columns / ash / q3 · 2.5575

quality / columns / ash / iqr · 0.34750000000000014

quality / columns / ash / skewness · -0.17669931645735712

quality / columns / ash / histogram · \[1, 0, 5, 10, 13, 39, 46, 27, 29, 5, 1, 2\]

quality / columns / ash / edges · \[1.36, 1.5158333333333334, 1.6716666666666669, 1.8275000000000001, 1.9833333333333334, 2.1391666666666667, 2.295, 2.4508333333333336, 2.6066666666666665, 2.7625, 2.918333333333333, 3.0741666666666667, 3.23\]

quality / columns / ash / iqr\_outliers · 3

quality / columns / ash / z\_outliers · 3

quality / columns / alcalinity\_of\_ash / type · numeric

quality / columns / alcalinity\_of\_ash / unique · 63

quality / columns / alcalinity\_of\_ash / missing · 0

quality / columns / alcalinity\_of\_ash / missing\_pct · 0.0

quality / columns / alcalinity\_of\_ash / placeholders · {}

quality / columns / alcalinity\_of\_ash / min · 10.6

quality / columns / alcalinity\_of\_ash / max · 30.0

quality / columns / alcalinity\_of\_ash / mean · 19.49494382022472

quality / columns / alcalinity\_of\_ash / median · 19.5

quality / columns / alcalinity\_of\_ash / std · 3.339563767173505

quality / columns / alcalinity\_of\_ash / variance · 11.152686155018092

quality / columns / alcalinity\_of\_ash / q1 · 17.2

quality / columns / alcalinity\_of\_ash / q3 · 21.5

quality / columns / alcalinity\_of\_ash / iqr · 4.300000000000001

quality / columns / alcalinity\_of\_ash / skewness · 0.21304688642645586

quality / columns / alcalinity\_of\_ash / histogram · \[4, 2, 8, 29, 30, 38, 27, 19, 14, 3, 1, 3\]

quality / columns / alcalinity\_of\_ash / edges · \[10.6, 12.216666666666667, 13.833333333333332, 15.45, 17.066666666666666, 18.68333333333333, 20.299999999999997, 21.916666666666664, 23.53333333333333, 25.15, 26.766666666666666, 28.383333333333333, 30.0\]

quality / columns / alcalinity\_of\_ash / iqr\_outliers · 4

quality / columns / alcalinity\_of\_ash / z\_outliers · 1

quality / columns / magnesium / type · numeric

quality / columns / magnesium / unique · 53

quality / columns / magnesium / missing · 0

quality / columns / magnesium / missing\_pct · 0.0

quality / columns / magnesium / placeholders · {}

quality / columns / magnesium / min · 70.0

quality / columns / magnesium / max · 162.0

quality / columns / magnesium / mean · 99.74157303370787

quality / columns / magnesium / median · 98.0

quality / columns / magnesium / std · 14.282483515295665

quality / columns / magnesium / variance · 203.98933536469244

quality / columns / magnesium / q1 · 88.0

quality / columns / magnesium / q3 · 107.0

quality / columns / magnesium / iqr · 19.0

quality / columns / magnesium / skewness · 1.098191054755161

quality / columns / magnesium / histogram · \[1, 19, 43, 37, 38, 16, 14, 4, 3, 1, 1, 1\]

quality / columns / magnesium / edges · \[70.0, 77.66666666666667, 85.33333333333333, 93.0, 100.66666666666667, 108.33333333333334, 116.0, 123.66666666666667, 131.33333333333334, 139.0, 146.66666666666669, 154.33333333333334, 162.0\]

quality / columns / magnesium / iqr\_outliers · 4

quality / columns / magnesium / z\_outliers · 2

quality / columns / total\_phenols / type · numeric

quality / columns / total\_phenols / unique · 97

quality / columns / total\_phenols / missing · 0

quality / columns / total\_phenols / missing\_pct · 0.0

quality / columns / total\_phenols / placeholders · {}

quality / columns / total\_phenols / min · 0.98

quality / columns / total\_phenols / max · 3.88

quality / columns / total\_phenols / mean · 2.295112359550562

quality / columns / total\_phenols / median · 2.355

quality / columns / total\_phenols / std · 0.6258510488339893

quality / columns / total\_phenols / variance · 0.39168953532660455

quality / columns / total\_phenols / q1 · 1.7425

quality / columns / total\_phenols / q3 · 2.8

quality / columns / total\_phenols / iqr · 1.0574999999999999

quality / columns / total\_phenols / skewness · 0.08663858640245253

quality / columns / total\_phenols / histogram · \[3, 15, 25, 16, 17, 20, 28, 21, 18, 10, 3, 2\]

quality / columns / total\_phenols / edges · \[0.98, 1.2216666666666667, 1.4633333333333334, 1.705, 1.9466666666666668, 2.1883333333333335, 2.4299999999999997, 2.671666666666667, 2.913333333333333, 3.155, 3.3966666666666665, 3.638333333333333, 3.88\]

quality / columns / total\_phenols / iqr\_outliers · 0

quality / columns / total\_phenols / z\_outliers · 0

quality / columns / flavanoids / type · numeric

quality / columns / flavanoids / unique · 132

quality / columns / flavanoids / missing · 0

quality / columns / flavanoids / missing\_pct · 0.0

quality / columns / flavanoids / placeholders · {}

quality / columns / flavanoids / min · 0.34

quality / columns / flavanoids / max · 5.08

quality / columns / flavanoids / mean · 2.0292696629213487

quality / columns / flavanoids / median · 2.135

quality / columns / flavanoids / std · 0.9988586850169467

quality / columns / flavanoids / variance · 0.997718672633784

quality / columns / flavanoids / q1 · 1.205

quality / columns / flavanoids / q3 · 2.875

quality / columns / flavanoids / iqr · 1.67

quality / columns / flavanoids / skewness · 0.02534355338149103

quality / columns / flavanoids / histogram · \[28, 16, 16, 19, 22, 25, 26, 17, 7, 1, 0, 1\]

quality / columns / flavanoids / edges · \[0.34, 0.7350000000000001, 1.1300000000000001, 1.5250000000000001, 1.9200000000000002, 2.315, 2.71, 3.105, 3.5, 3.895, 4.29, 4.6850000000000005, 5.08\]

quality / columns / flavanoids / iqr\_outliers · 0

quality / columns / flavanoids / z\_outliers · 1

quality / columns / nonflavanoid\_phenols / type · numeric

quality / columns / nonflavanoid\_phenols / unique · 39

quality / columns / nonflavanoid\_phenols / missing · 0

quality / columns / nonflavanoid\_phenols / missing\_pct · 0.0

quality / columns / nonflavanoid\_phenols / placeholders · {}

quality / columns / nonflavanoid\_phenols / min · 0.13

quality / columns / nonflavanoid\_phenols / max · 0.66

quality / columns / nonflavanoid\_phenols / mean · 0.3618539325842696

quality / columns / nonflavanoid\_phenols / median · 0.34

quality / columns / nonflavanoid\_phenols / std · 0.12445334029667937

quality / columns / nonflavanoid\_phenols / variance · 0.015488633911001078

quality / columns / nonflavanoid\_phenols / q1 · 0.27

quality / columns / nonflavanoid\_phenols / q3 · 0.4375

quality / columns / nonflavanoid\_phenols / iqr · 0.16749999999999998

quality / columns / nonflavanoid\_phenols / skewness · 0.4501513355621236

quality / columns / nonflavanoid\_phenols / histogram · \[8, 10, 26, 31, 21, 13, 24, 12, 10, 9, 9, 5\]

quality / columns / nonflavanoid\_phenols / edges · \[0.13, 0.17416666666666666, 0.21833333333333332, 0.2625, 0.30666666666666664, 0.35083333333333333, 0.395, 0.43916666666666665, 0.48333333333333334, 0.5275000000000001, 0.5716666666666667, 0.6158333333333333, 0.66\]

quality / columns / nonflavanoid\_phenols / iqr\_outliers · 0

quality / columns / nonflavanoid\_phenols / z\_outliers · 0

quality / columns / proanthocyanins / type · numeric

quality / columns / proanthocyanins / unique · 101

quality / columns / proanthocyanins / missing · 0

quality / columns / proanthocyanins / missing\_pct · 0.0

quality / columns / proanthocyanins / placeholders · {}

quality / columns / proanthocyanins / min · 0.41

quality / columns / proanthocyanins / max · 3.58

quality / columns / proanthocyanins / mean · 1.5908988764044945

quality / columns / proanthocyanins / median · 1.5550000000000002

quality / columns / proanthocyanins / std · 0.5723588626747613

quality / columns / proanthocyanins / variance · 0.32759466768234624

quality / columns / proanthocyanins / q1 · 1.25

quality / columns / proanthocyanins / q3 · 1.95

quality / columns / proanthocyanins / iqr · 0.7

quality / columns / proanthocyanins / skewness · 0.5171371722998975

quality / columns / proanthocyanins / histogram · \[7, 13, 22, 41, 29, 31, 13, 12, 2, 6, 1, 1\]

quality / columns / proanthocyanins / edges · \[0.41, 0.6741666666666666, 0.9383333333333332, 1.2025, 1.4666666666666666, 1.7308333333333332, 1.9949999999999999, 2.2591666666666668, 2.5233333333333334, 2.7875, 3.0516666666666667, 3.3158333333333334, 3.58\]

quality / columns / proanthocyanins / iqr\_outliers · 2

quality / columns / proanthocyanins / z\_outliers · 1

quality / columns / color\_intensity / type · numeric

quality / columns / color\_intensity / unique · 132

quality / columns / color\_intensity / missing · 0

quality / columns / color\_intensity / missing\_pct · 0.0

quality / columns / color\_intensity / placeholders · {}

quality / columns / color\_intensity / min · 1.28

quality / columns / color\_intensity / max · 13.0

quality / columns / color\_intensity / mean · 5.058089882022472

quality / columns / color\_intensity / median · 4.6899999999999995

quality / columns / color\_intensity / std · 2.318285871822413

quality / columns / color\_intensity / variance · 5.374449383491404

quality / columns / color\_intensity / q1 · 3.2199999999999998

quality / columns / color\_intensity / q3 · 6.2

quality / columns / color\_intensity / iqr · 2.9800000000000004

quality / columns / color\_intensity / skewness · 0.8685847909572548

quality / columns / color\_intensity / histogram · \[12, 33, 28, 30, 29, 13, 12, 8, 6, 5, 1, 1\]

quality / columns / color\_intensity / edges · \[1.28, 2.256666666666667, 3.2333333333333334, 4.21, 5.1866666666666665, 6.163333333333334, 7.140000000000001, 8.116666666666667, 9.093333333333334, 10.07, 11.046666666666667, 12.023333333333333, 13.0\]

quality / columns / color\_intensity / iqr\_outliers · 4

quality / columns / color\_intensity / z\_outliers · 1

quality / columns / hue / type · numeric

quality / columns / hue / unique · 78

quality / columns / hue / missing · 0

quality / columns / hue / missing\_pct · 0.0

quality / columns / hue / placeholders · {}

quality / columns / hue / min · 0.48

quality / columns / hue / max · 1.71

quality / columns / hue / mean · 0.9574494382022471

quality / columns / hue / median · 0.965

quality / columns / hue / std · 0.22857156582982338

quality / columns / hue / variance · 0.052244960705897285

quality / columns / hue / q1 · 0.7825

quality / columns / hue / q3 · 1.12

quality / columns / hue / iqr · 0.33750000000000013

quality / columns / hue / skewness · 0.021091272199709302

quality / columns / hue / histogram · \[12, 15, 18, 18, 31, 34, 23, 18, 6, 2, 0, 1\]

quality / columns / hue / edges · \[0.48, 0.5825, 0.6849999999999999, 0.7875, 0.8899999999999999, 0.9924999999999999, 1.095, 1.1974999999999998, 1.2999999999999998, 1.4024999999999999, 1.505, 1.6075, 1.71\]

quality / columns / hue / iqr\_outliers · 1

quality / columns / hue / z\_outliers · 1

quality / columns / od280/od315\_of\_diluted\_wines / type · numeric

quality / columns / od280/od315\_of\_diluted\_wines / unique · 122

quality / columns / od280/od315\_of\_diluted\_wines / missing · 0

quality / columns / od280/od315\_of\_diluted\_wines / missing\_pct · 0.0

quality / columns / od280/od315\_of\_diluted\_wines / placeholders · {}

quality / columns / od280/od315\_of\_diluted\_wines / min · 1.27

quality / columns / od280/od315\_of\_diluted\_wines / max · 4.0

quality / columns / od280/od315\_of\_diluted\_wines / mean · 2.6116853932584267

quality / columns / od280/od315\_of\_diluted\_wines / median · 2.78

quality / columns / od280/od315\_of\_diluted\_wines / std · 0.7099904287650504

quality / columns / od280/od315\_of\_diluted\_wines / variance · 0.5040864089379801

quality / columns / od280/od315\_of\_diluted\_wines / q1 · 1.9375

quality / columns / od280/od315\_of\_diluted\_wines / q3 · 3.17

quality / columns / od280/od315\_of\_diluted\_wines / iqr · 1.2325

quality / columns / od280/od315\_of\_diluted\_wines / skewness · -0.30728549895848106

quality / columns / od280/od315\_of\_diluted\_wines / histogram · \[11, 19, 15, 10, 8, 12, 24, 23, 25, 18, 10, 3\]

quality / columns / od280/od315\_of\_diluted\_wines / edges · \[1.27, 1.4975, 1.725, 1.9525000000000001, 2.18, 2.4074999999999998, 2.635, 2.8625, 3.09, 3.3175, 3.545, 3.7725, 4.0\]

quality / columns / od280/od315\_of\_diluted\_wines / iqr\_outliers · 0

quality / columns / od280/od315\_of\_diluted\_wines / z\_outliers · 0

quality / columns / proline / type · numeric

quality / columns / proline / unique · 121

quality / columns / proline / missing · 0

quality / columns / proline / missing\_pct · 0.0

quality / columns / proline / placeholders · {}

quality / columns / proline / min · 278.0

quality / columns / proline / max · 1680.0

quality / columns / proline / mean · 746.8932584269663

quality / columns / proline / median · 673.5

quality / columns / proline / std · 314.9074742768491

quality / columns / proline / variance · 99166.71735542436

quality / columns / proline / q1 · 500.5

quality / columns / proline / q3 · 985.0

quality / columns / proline / iqr · 484.5

quality / columns / proline / skewness · 0.7678217813897322

quality / columns / proline / histogram · \[17, 32, 29, 29, 16, 9, 18, 8, 13, 1, 5, 1\]

quality / columns / proline / edges · \[278.0, 394.8333333333333, 511.66666666666663, 628.5, 745.3333333333333, 862.1666666666666, 979.0, 1095.8333333333333, 1212.6666666666665, 1329.5, 1446.3333333333333, 1563.1666666666665, 1680.0\]

quality / columns / proline / iqr\_outliers · 0

quality / columns / proline / z\_outliers · 0

quality / missing\_rows · 0

quality / patterns · \[\]

quality / duplicates · 0

quality / repeated\_features · 0

quality / distribution · {}

quality / correlations / alcohol / alcohol · 1.0

quality / correlations / alcohol / malic\_acid · 0.0943969409104156

quality / correlations / alcohol / ash · 0.21154459643174475

quality / correlations / alcohol / alcalinity\_of\_ash · -0.31023513689108434

quality / correlations / alcohol / magnesium · 0.27079822591147956

quality / correlations / alcohol / total\_phenols · 0.2891011225874545

quality / correlations / alcohol / flavanoids · 0.2368149279003443

quality / correlations / alcohol / nonflavanoid\_phenols · -0.15592946668732757

quality / correlations / alcohol / proanthocyanins · 0.13669791176947868

quality / correlations / alcohol / color\_intensity · 0.5463641950837056

quality / correlations / alcohol / hue · -0.07174719733015655

quality / correlations / alcohol / od280/od315\_of\_diluted\_wines · 0.07234318740051986

quality / correlations / alcohol / proline · 0.6437200371782126

quality / correlations / malic\_acid / alcohol · 0.0943969409104156

quality / correlations / malic\_acid / malic\_acid · 1.0

quality / correlations / malic\_acid / ash · 0.16404546975674472

quality / correlations / malic\_acid / alcalinity\_of\_ash · 0.28850040280362393

quality / correlations / malic\_acid / magnesium · -0.05457509608400038

quality / correlations / malic\_acid / total\_phenols · -0.33516699716206555

quality / correlations / malic\_acid / flavanoids · -0.4110065876142629

quality / correlations / malic\_acid / nonflavanoid\_phenols · 0.2929771334806483

quality / correlations / malic\_acid / proanthocyanins · -0.22074618679284608

quality / correlations / malic\_acid / color\_intensity · 0.24898534409523942

quality / correlations / malic\_acid / hue · -0.5612956886649447

quality / correlations / malic\_acid / od280/od315\_of\_diluted\_wines · -0.36871042829326367

quality / correlations / malic\_acid / proline · -0.19201056463400928

quality / correlations / ash / alcohol · 0.21154459643174475

quality / correlations / ash / malic\_acid · 0.16404546975674472

quality / correlations / ash / ash · 1.0

quality / correlations / ash / alcalinity\_of\_ash · 0.4433671865523109

quality / correlations / ash / magnesium · 0.2865866912581747

quality / correlations / ash / total\_phenols · 0.12897953765406892

quality / correlations / ash / flavanoids · 0.11507727901397193

quality / correlations / ash / nonflavanoid\_phenols · 0.18623044631692168

quality / correlations / ash / proanthocyanins · 0.009651935152086547

quality / correlations / ash / color\_intensity · 0.25888725929965406

quality / correlations / ash / hue · -0.07466688903277333

quality / correlations / ash / od280/od315\_of\_diluted\_wines · 0.003911230630274582

quality / correlations / ash / proline · 0.22362626368757163

quality / correlations / alcalinity\_of\_ash / alcohol · -0.31023513689108434

quality / correlations / alcalinity\_of\_ash / malic\_acid · 0.28850040280362393

quality / correlations / alcalinity\_of\_ash / ash · 0.4433671865523109

quality / correlations / alcalinity\_of\_ash / alcalinity\_of\_ash · 1.0

quality / correlations / alcalinity\_of\_ash / magnesium · -0.08333308856795224

quality / correlations / alcalinity\_of\_ash / total\_phenols · -0.3211133173240704

quality / correlations / alcalinity\_of\_ash / flavanoids · -0.3513698601383944

quality / correlations / alcalinity\_of\_ash / nonflavanoid\_phenols · 0.3619217185576043

quality / correlations / alcalinity\_of\_ash / proanthocyanins · -0.19732683571595444

quality / correlations / alcalinity\_of\_ash / color\_intensity · 0.01873198093122943

quality / correlations / alcalinity\_of\_ash / hue · -0.2739552227004069

quality / correlations / alcalinity\_of\_ash / od280/od315\_of\_diluted\_wines · -0.27676854889143465

quality / correlations / alcalinity\_of\_ash / proline · -0.4405969312821617

quality / correlations / magnesium / alcohol · 0.27079822591147956

quality / correlations / magnesium / malic\_acid · -0.05457509608400038

quality / correlations / magnesium / ash · 0.2865866912581747

quality / correlations / magnesium / alcalinity\_of\_ash · -0.08333308856795224

quality / correlations / magnesium / magnesium · 1.0

quality / correlations / magnesium / total\_phenols · 0.2144012346534314

quality / correlations / magnesium / flavanoids · 0.19578376985743232

quality / correlations / magnesium / nonflavanoid\_phenols · -0.25629404891382934

quality / correlations / magnesium / proanthocyanins · 0.23644060977750714

quality / correlations / magnesium / color\_intensity · 0.19995000627543322

quality / correlations / magnesium / hue · 0.05539819560300633

quality / correlations / magnesium / od280/od315\_of\_diluted\_wines · 0.06600393603204625

quality / correlations / magnesium / proline · 0.3933508493830866

quality / correlations / total\_phenols / alcohol · 0.2891011225874545

quality / correlations / total\_phenols / malic\_acid · -0.33516699716206555

quality / correlations / total\_phenols / ash · 0.12897953765406892

quality / correlations / total\_phenols / alcalinity\_of\_ash · -0.3211133173240704

quality / correlations / total\_phenols / magnesium · 0.2144012346534314

quality / correlations / total\_phenols / total\_phenols · 1.0

quality / correlations / total\_phenols / flavanoids · 0.8645635000951147

quality / correlations / total\_phenols / nonflavanoid\_phenols · -0.44993530093522016

quality / correlations / total\_phenols / proanthocyanins · 0.6124130837800363

quality / correlations / total\_phenols / color\_intensity · -0.05513641774236634

quality / correlations / total\_phenols / hue · 0.43368133521377633

quality / correlations / total\_phenols / od280/od315\_of\_diluted\_wines · 0.6999493647911861

quality / correlations / total\_phenols / proline · 0.49811487964209733

quality / correlations / flavanoids / alcohol · 0.2368149279003443

quality / correlations / flavanoids / malic\_acid · -0.4110065876142629

quality / correlations / flavanoids / ash · 0.11507727901397193

quality / correlations / flavanoids / alcalinity\_of\_ash · -0.3513698601383944

quality / correlations / flavanoids / magnesium · 0.19578376985743232

quality / correlations / flavanoids / total\_phenols · 0.8645635000951147

quality / correlations / flavanoids / flavanoids · 1.0

quality / correlations / flavanoids / nonflavanoid\_phenols · -0.5378996119051984

quality / correlations / flavanoids / proanthocyanins · 0.6526917686075153

quality / correlations / flavanoids / color\_intensity · -0.17237939828917898

quality / correlations / flavanoids / hue · 0.54347856648999

quality / correlations / flavanoids / od280/od315\_of\_diluted\_wines · 0.787193901866951

quality / correlations / flavanoids / proline · 0.49419312720437414

quality / correlations / nonflavanoid\_phenols / alcohol · -0.15592946668732757

quality / correlations / nonflavanoid\_phenols / malic\_acid · 0.2929771334806483

quality / correlations / nonflavanoid\_phenols / ash · 0.18623044631692168

quality / correlations / nonflavanoid\_phenols / alcalinity\_of\_ash · 0.3619217185576043

quality / correlations / nonflavanoid\_phenols / magnesium · -0.25629404891382934

quality / correlations / nonflavanoid\_phenols / total\_phenols · -0.44993530093522016

quality / correlations / nonflavanoid\_phenols / flavanoids · -0.5378996119051984

quality / correlations / nonflavanoid\_phenols / nonflavanoid\_phenols · 1.0

quality / correlations / nonflavanoid\_phenols / proanthocyanins · -0.3658450990079918

quality / correlations / nonflavanoid\_phenols / color\_intensity · 0.13905701286052916

quality / correlations / nonflavanoid\_phenols / hue · -0.2626396311498339

quality / correlations / nonflavanoid\_phenols / od280/od315\_of\_diluted\_wines · -0.5032695960789114

quality / correlations / nonflavanoid\_phenols / proline · -0.31138518831792084

quality / correlations / proanthocyanins / alcohol · 0.13669791176947868

quality / correlations / proanthocyanins / malic\_acid · -0.22074618679284608

quality / correlations / proanthocyanins / ash · 0.009651935152086547

quality / correlations / proanthocyanins / alcalinity\_of\_ash · -0.19732683571595444

quality / correlations / proanthocyanins / magnesium · 0.23644060977750714

quality / correlations / proanthocyanins / total\_phenols · 0.6124130837800363

quality / correlations / proanthocyanins / flavanoids · 0.6526917686075153

quality / correlations / proanthocyanins / nonflavanoid\_phenols · -0.3658450990079918

quality / correlations / proanthocyanins / proanthocyanins · 1.0

quality / correlations / proanthocyanins / color\_intensity · -0.025249930815701618

quality / correlations / proanthocyanins / hue · 0.29554425278359875

quality / correlations / proanthocyanins / od280/od315\_of\_diluted\_wines · 0.5190670956825231

quality / correlations / proanthocyanins / proline · 0.33041670040253657

quality / correlations / color\_intensity / alcohol · 0.5463641950837056

quality / correlations / color\_intensity / malic\_acid · 0.24898534409523942

quality / correlations / color\_intensity / ash · 0.25888725929965406

quality / correlations / color\_intensity / alcalinity\_of\_ash · 0.01873198093122943

quality / correlations / color\_intensity / magnesium · 0.19995000627543322

quality / correlations / color\_intensity / total\_phenols · -0.05513641774236634

quality / correlations / color\_intensity / flavanoids · -0.17237939828917898

quality / correlations / color\_intensity / nonflavanoid\_phenols · 0.13905701286052916

quality / correlations / color\_intensity / proanthocyanins · -0.025249930815701618

quality / correlations / color\_intensity / color\_intensity · 1.0

quality / correlations / color\_intensity / hue · -0.5218131932287573

quality / correlations / color\_intensity / od280/od315\_of\_diluted\_wines · -0.4288149418276314

quality / correlations / color\_intensity / proline · 0.3161001126560901

quality / correlations / hue / alcohol · -0.07174719733015655

quality / correlations / hue / malic\_acid · -0.5612956886649447

quality / correlations / hue / ash · -0.07466688903277333

quality / correlations / hue / alcalinity\_of\_ash · -0.2739552227004069

quality / correlations / hue / magnesium · 0.05539819560300633

quality / correlations / hue / total\_phenols · 0.43368133521377633

quality / correlations / hue / flavanoids · 0.54347856648999

quality / correlations / hue / nonflavanoid\_phenols · -0.2626396311498339

quality / correlations / hue / proanthocyanins · 0.29554425278359875

quality / correlations / hue / color\_intensity · -0.5218131932287573

quality / correlations / hue / hue · 1.0

quality / correlations / hue / od280/od315\_of\_diluted\_wines · 0.5654682931826589

quality / correlations / hue / proline · 0.23618344665043714

quality / correlations / od280/od315\_of\_diluted\_wines / alcohol · 0.07234318740051986

quality / correlations / od280/od315\_of\_diluted\_wines / malic\_acid · -0.36871042829326367

quality / correlations / od280/od315\_of\_diluted\_wines / ash · 0.003911230630274582

quality / correlations / od280/od315\_of\_diluted\_wines / alcalinity\_of\_ash · -0.27676854889143465

quality / correlations / od280/od315\_of\_diluted\_wines / magnesium · 0.06600393603204625

quality / correlations / od280/od315\_of\_diluted\_wines / total\_phenols · 0.6999493647911861

quality / correlations / od280/od315\_of\_diluted\_wines / flavanoids · 0.787193901866951

quality / correlations / od280/od315\_of\_diluted\_wines / nonflavanoid\_phenols · -0.5032695960789114

quality / correlations / od280/od315\_of\_diluted\_wines / proanthocyanins · 0.5190670956825231

quality / correlations / od280/od315\_of\_diluted\_wines / color\_intensity · -0.4288149418276314

quality / correlations / od280/od315\_of\_diluted\_wines / hue · 0.5654682931826589

quality / correlations / od280/od315\_of\_diluted\_wines / od280/od315\_of\_diluted\_wines · 1.0

quality / correlations / od280/od315\_of\_diluted\_wines / proline · 0.312761075452723

quality / correlations / proline / alcohol · 0.6437200371782126

quality / correlations / proline / malic\_acid · -0.19201056463400928

quality / correlations / proline / ash · 0.22362626368757163

quality / correlations / proline / alcalinity\_of\_ash · -0.4405969312821617

quality / correlations / proline / magnesium · 0.3933508493830866

quality / correlations / proline / total\_phenols · 0.49811487964209733

quality / correlations / proline / flavanoids · 0.49419312720437414

quality / correlations / proline / nonflavanoid\_phenols · -0.31138518831792084

quality / correlations / proline / proanthocyanins · 0.33041670040253657

quality / correlations / proline / color\_intensity · 0.3161001126560901

quality / correlations / proline / hue · 0.23618344665043714

quality / correlations / proline / od280/od315\_of\_diluted\_wines · 0.312761075452723

quality / correlations / proline / proline · 1.0

quality / quality · \[\]

quality / leakage · \[\]

quality / recommendations · \["Verify the unit of observation and any preprocessing done before upload.", "Inspect outliers before choosing robust scaling or training-only clipping."\]

quality / limitations · \["Top 20 missing patterns and 100 classes shown. Blank and common placeholder tokens interpreted as missing.", "Pearson and IQR diagnostics are exploratory. Independence and upstream fitting need review."\]

validation / valid · true

validation / errors · \[\]

validation / checks · \["Pydantic settings", "split integrity", "AST", "imports", "template", "Ruff"\]

validation / code\_hash · f90c7345336bb237d2e0a2643d9d8e48e818de51ef40fddc067f475891bccb2c

validation / template\_version · 1

run\_id · 4e0c5590-c4be-412e-9e6b-eb2c67d4d595

completed\_at · 2026-12-22T09:16:51.384774+00:00

metrics / silhouette / value · 0.25931695553182543

metrics / silhouette / status · measured

metrics / silhouette / folds · \[0.25931695553182543\]

metrics / silhouette / aggregation · unweighted fold mean

metrics / silhouette / split · full

metrics / silhouette / definition · Euclidean, noise counts as a cluster

manifest / image\_id · 58664acb780406952b52c2dd9ad0ec4f72df7e35135dce0d99e16cd5ef8ad8c7

manifest / review / decision · approved

manifest / review / reviewed\_by · 1

manifest / review / reviewed\_at · 2026-12-22T09:16:35.049805+00:00

manifest / review / note · Explicit human decision in session: I approve these eight frozen runs only. Batch SHA-256 5ae4f93639ff5fc7e1f9d2dc83f8d1c4e261bad89224d0a31aaef1bf765e0ed2. One execution only.

manifest / review / warning\_review · acknowledged

manifest / review / findings · \[\]

manifest / limits / image\_id · 58664acb780406952b52c2dd9ad0ec4f72df7e35135dce0d99e16cd5ef8ad8c7

manifest / limits / timeout · 90

manifest / limits / memory\_mb · 768

manifest / limits / cpus · 1

manifest / limits / pids · 64

manifest / limits / output\_bytes · 8388608

manifest / limits / network · none

manifest / limits / uid · 65534

manifest / limits / extended · false

manifest / approval\_id · 377ec8ff-f4a8-4c0d-a66a-e94dbc9c1223

manifest / fingerprint · cb3e113fb0d6f566564ac4493d9e3a9f852c8de3d20fb10ba7ca87d53c8e6e84

manifest / config\_version · 1

manifest / code\_hash · f90c7345336bb237d2e0a2643d9d8e48e818de51ef40fddc067f475891bccb2c

manifest / dataset\_sha256 · 380c9275f43fdaeada5c66ef9c7a6e70bb36b6516570c81622e4ab99546366af

manifest / mounted\_table\_sha256 · 69a4028f7f7ac97997dede9bc4c472ae2fd6106f95e0da608b43acfcfc21ba62

manifest / split\_hash · 7ca14016ba517077ca68deabdb26a64c12c8362811c9ca268d607957bb13b058

manifest / preflight\_attempts · 1

manifest / resources / training\_seconds · 0.00944556400008878

manifest / resources / inference\_seconds · 2.919999815276242e-07

manifest / resources / seconds · 0.012285866999945938

manifest / resources / cpu\_seconds · 0.5935739999999999

manifest / resources / peak\_kib · 157756

manifest / environment / python · 3.11.18

manifest / environment / machine · aarch64

manifest / environment / versions / numpy · 2.2.6

manifest / environment / versions / pandas · 2.3.3

manifest / environment / versions / scikit-learn · 1.5.2

manifest / environment / versions / scipy · 1.13.1

manifest / classes · \[\]

runs \[1\] / id · 4e0c5590-c4be-412e-9e6b-eb2c67d4d595

runs \[1\] / seed · 42

runs \[1\] / metrics / silhouette / value · 0.25931695553182543

runs \[1\] / metrics / silhouette / status · measured

runs \[1\] / metrics / silhouette / folds · \[0.25931695553182543\]

runs \[1\] / metrics / silhouette / aggregation · unweighted fold mean

runs \[1\] / metrics / silhouette / split · full

runs \[1\] / metrics / silhouette / definition · Euclidean, noise counts as a cluster

limitations · \["Floating point libraries, CPU and thread scheduling can affect repeatability.", "Classification reports pool held-out predictions. Scalar metrics use the unweighted fold mean.", "No causal attribution. Repeated runs on shared data are dependent. No population confidence interval is inferred.", "A dataset name alone does not establish identity. Missing evidence and unreviewed claims limit conclusions."\]