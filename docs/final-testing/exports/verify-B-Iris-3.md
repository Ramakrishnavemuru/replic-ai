# verification

Field · Value

status · inconclusive

paper · Feature Standardization and K-Means Clustering on Iris and Wine

claims \[1\] / id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

claims \[1\] / version · 1

claims \[1\] / review · pending

claims \[1\] / reported / claim\_text · Iris at k=3 achieves silhouette 0.459948

claims \[1\] / reported / claim\_type · performance

claims \[1\] / reported / algorithm · KMeans

claims \[1\] / reported / dataset · Iris

claims \[1\] / reported / metric · silhouette

claims \[1\] / reported / reported\_value · 0.459948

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

claims \[1\] / reported / experimental\_settings / n\_clusters · 3

claims \[1\] / reported / testable · true

claims \[1\] / reported / missing\_information · \[\]

claims \[1\] / reported / basis · reported

claims \[1\] / evidence \[1\] / page\_number · 2

claims \[1\] / evidence \[1\] / section · Results

claims \[1\] / evidence \[1\] / evidence\_text · Iris at k=3 achieves silhouette 0.459948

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

comparison \[1\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

comparison \[1\] / metric · silhouette

comparison \[1\] / original\_value · 0.459948

comparison \[1\] / original\_unit · null

comparison \[1\] / measured · 0.45994823920518646

comparison \[1\] / difference / published · 0.459948

comparison \[1\] / difference / observed · 0.45994823920518646

comparison \[1\] / difference / signed · 2.39205e-07

comparison \[1\] / difference / absolute · 2.39205e-07

comparison \[1\] / difference / relative · 5.200696600485272e-07

comparison \[1\] / difference / unit · native

comparison \[1\] / difference / tolerance · 0.02

comparison \[1\] / difference / within · true

comparison \[1\] / difference / direction · higher

comparison \[1\] / aggregate / n · 1

comparison \[1\] / aggregate / seeds · 1

comparison \[1\] / aggregate / mean · 0.45994823920518646

comparison \[1\] / aggregate / std · null

comparison \[1\] / aggregate / min · 0.45994823920518646

comparison \[1\] / aggregate / max · 0.45994823920518646

comparison \[1\] / aggregate / confidence\_interval · null

comparison \[1\] / aggregate\_difference / published · 0.459948

comparison \[1\] / aggregate\_difference / observed · 0.45994823920518646

comparison \[1\] / aggregate\_difference / signed · 2.39205e-07

comparison \[1\] / aggregate\_difference / absolute · 2.39205e-07

comparison \[1\] / aggregate\_difference / relative · 5.200696600485272e-07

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

comparison \[1\] / comparability / executed / dataset · Iris

comparison \[1\] / comparability / executed / dataset\_version · scikit-learn 1.5.2

comparison \[1\] / comparability / executed / samples · 150

comparison \[1\] / comparability / executed / algorithm · kmeans

comparison \[1\] / comparability / executed / task · clustering

comparison \[1\] / comparability / executed / target\_column · none

comparison \[1\] / comparability / executed / features · sepal length (cm), sepal width (cm), petal length (cm), petal width (cm)

comparison \[1\] / comparability / executed / split · full

comparison \[1\] / comparability / executed / protocol · full

comparison \[1\] / comparability / executed / random\_seed · 42

comparison \[1\] / comparability / executed / metric\_definition · silhouette

comparison \[1\] / comparability / executed / hyperparameters · algorithm=lloyd, init=k-means++, max\_iter=300, n\_clusters=3, n\_init=10, tol=0.0001

comparison \[1\] / comparability / executed / preprocessing · balance=none, categorical=\[\], encoding=one\_hot, missing\_values=median, numeric=\['sepal length (cm)', 'sepal width (cm)', 'petal length (cm)', 'petal width (cm)'\], outliers=none, pca=None, remove\_constants=False, scaling=standard

comparison \[1\] / comparability / executed / hardware · aarch64

comparison \[1\] / comparability / executed / software\_dependencies · numpy=2.2.6, pandas=2.3.3, scikit-learn=1.5.2, scipy=1.13.1

comparison \[1\] / comparability / executed / statistics · single evaluation

comparison \[1\] / comparability / phase\_two / status · not\_directly\_comparable

comparison \[1\] / comparability / phase\_two / different · \["split", "metric\_definition", "preprocessing"\]

comparison \[1\] / comparability / phase\_two / missing · \["dataset", "dataset\_version", "protocol", "task", "hyperparameters", "statistics"\]

comparison \[1\] / comparability / phase\_two / reasons · \["Silhouette depends on distances in the fitted feature space. Scores across preprocessing choices cannot establish model superiority.", "Different split", "Different metric\_definition", "Different preprocessing", "Missing or ambiguous dataset", "Missing or ambiguous dataset\_version", "Missing or ambiguous protocol", "Missing or ambiguous task", "Missing or ambiguous hyperparameters", "Missing or ambiguous statistics"\]

comparison \[1\] / explanation · \["Different metric\_definition", "Different preprocessing", "Different software\_dependencies", "Different split", "Missing or ambiguous dataset", "Missing or ambiguous dataset\_version", "Missing or ambiguous features", "Missing or ambiguous hardware", "Missing or ambiguous hyperparameters", "Missing or ambiguous protocol", "Missing or ambiguous samples", "Missing or ambiguous statistics", "Missing or ambiguous target\_column", "Missing or ambiguous task", "Metric needs an accepted, literal source citation"\]

discrepancies \[1\] / setting · metric\_definition

discrepancies \[1\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[1\] / observed\_difference / published · 0.459948

discrepancies \[1\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[1\] / observed\_difference / signed · 2.39205e-07

discrepancies \[1\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[1\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[1\] / observed\_difference / unit · native

discrepancies \[1\] / observed\_difference / tolerance · 0.02

discrepancies \[1\] / observed\_difference / within · true

discrepancies \[1\] / observed\_difference / direction · higher

discrepancies \[1\] / basis · documented mismatch

discrepancies \[1\] / evidence / reported · \["silhouette\_score\_x\_predicted\_labels\_metric\_euclidean"\]

discrepancies \[1\] / evidence / actual · silhouette

discrepancies \[1\] / recommendation · Review the cited methods and confirm metric definition. Its effect is hypothetical.

discrepancies \[2\] / setting · preprocessing

discrepancies \[2\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[2\] / observed\_difference / published · 0.459948

discrepancies \[2\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[2\] / observed\_difference / signed · 2.39205e-07

discrepancies \[2\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[2\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[2\] / observed\_difference / unit · native

discrepancies \[2\] / observed\_difference / tolerance · 0.02

discrepancies \[2\] / observed\_difference / within · true

discrepancies \[2\] / observed\_difference / direction · higher

discrepancies \[2\] / basis · documented mismatch

discrepancies \[2\] / evidence / reported · \["applystandardscaler(with\_mean=true,with\_std=true)totheentireunlabeledfeaturematrixbeforeclustering"\]

discrepancies \[2\] / evidence / actual · balance=none, categorical=\[\], encoding=one\_hot, missing\_values=median, numeric=\['sepal length (cm)', 'sepal width (cm)', 'petal length (cm)', 'petal width (cm)'\], outliers=none, pca=None, remove\_constants=False, scaling=standard

discrepancies \[2\] / recommendation · Review the cited methods and confirm preprocessing. Its effect is hypothetical.

discrepancies \[3\] / setting · software\_dependencies

discrepancies \[3\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[3\] / observed\_difference / published · 0.459948

discrepancies \[3\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[3\] / observed\_difference / signed · 2.39205e-07

discrepancies \[3\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[3\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[3\] / observed\_difference / unit · native

discrepancies \[3\] / observed\_difference / tolerance · 0.02

discrepancies \[3\] / observed\_difference / within · true

discrepancies \[3\] / observed\_difference / direction · higher

discrepancies \[3\] / basis · documented mismatch

discrepancies \[3\] / evidence / reported · \["runtime:python3.12.16,scikit-learn1.8.0,numpy2.3.5.onecputhreadrequested"\]

discrepancies \[3\] / evidence / actual · numpy=2.2.6, pandas=2.3.3, scikit-learn=1.5.2, scipy=1.13.1

discrepancies \[3\] / recommendation · Review the cited methods and confirm software dependencies. Its effect is hypothetical.

discrepancies \[4\] / setting · split

discrepancies \[4\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[4\] / observed\_difference / published · 0.459948

discrepancies \[4\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[4\] / observed\_difference / signed · 2.39205e-07

discrepancies \[4\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[4\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[4\] / observed\_difference / unit · native

discrepancies \[4\] / observed\_difference / tolerance · 0.02

discrepancies \[4\] / observed\_difference / within · true

discrepancies \[4\] / observed\_difference / direction · higher

discrepancies \[4\] / basis · documented mismatch

discrepancies \[4\] / evidence / reported · \["useallrowsandallfeaturecolumns;donotshuffle,split,deduplicate,imputeorremoveoutliers"\]

discrepancies \[4\] / evidence / actual · full

discrepancies \[4\] / recommendation · Review the cited methods and confirm split. Its effect is hypothetical.

discrepancies \[5\] / setting · dataset

discrepancies \[5\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[5\] / observed\_difference / published · 0.459948

discrepancies \[5\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[5\] / observed\_difference / signed · 2.39205e-07

discrepancies \[5\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[5\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[5\] / observed\_difference / unit · native

discrepancies \[5\] / observed\_difference / tolerance · 0.02

discrepancies \[5\] / observed\_difference / within · true

discrepancies \[5\] / observed\_difference / direction · higher

discrepancies \[5\] / basis · missing evidence

discrepancies \[5\] / evidence / reported · \["iris", "wine"\]

discrepancies \[5\] / evidence / actual · Iris

discrepancies \[5\] / recommendation · Review the cited methods and confirm dataset. Its effect is hypothetical.

discrepancies \[6\] / setting · dataset\_version

discrepancies \[6\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[6\] / observed\_difference / published · 0.459948

discrepancies \[6\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[6\] / observed\_difference / signed · 2.39205e-07

discrepancies \[6\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[6\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[6\] / observed\_difference / unit · native

discrepancies \[6\] / observed\_difference / tolerance · 0.02

discrepancies \[6\] / observed\_difference / within · true

discrepancies \[6\] / observed\_difference / direction · higher

discrepancies \[6\] / basis · missing evidence

discrepancies \[6\] / evidence / reported · \[\]

discrepancies \[6\] / evidence / actual · scikit-learn 1.5.2

discrepancies \[6\] / recommendation · Review the cited methods and confirm dataset version. Its effect is hypothetical.

discrepancies \[7\] / setting · features

discrepancies \[7\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[7\] / observed\_difference / published · 0.459948

discrepancies \[7\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[7\] / observed\_difference / signed · 2.39205e-07

discrepancies \[7\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[7\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[7\] / observed\_difference / unit · native

discrepancies \[7\] / observed\_difference / tolerance · 0.02

discrepancies \[7\] / observed\_difference / within · true

discrepancies \[7\] / observed\_difference / direction · higher

discrepancies \[7\] / basis · missing evidence

discrepancies \[7\] / evidence / reported · \[\]

discrepancies \[7\] / evidence / actual · sepal length (cm), sepal width (cm), petal length (cm), petal width (cm)

discrepancies \[7\] / recommendation · Review the cited methods and confirm features. Its effect is hypothetical.

discrepancies \[8\] / setting · hardware

discrepancies \[8\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[8\] / observed\_difference / published · 0.459948

discrepancies \[8\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[8\] / observed\_difference / signed · 2.39205e-07

discrepancies \[8\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[8\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[8\] / observed\_difference / unit · native

discrepancies \[8\] / observed\_difference / tolerance · 0.02

discrepancies \[8\] / observed\_difference / within · true

discrepancies \[8\] / observed\_difference / direction · higher

discrepancies \[8\] / basis · missing evidence

discrepancies \[8\] / evidence / reported · \[\]

discrepancies \[8\] / evidence / actual · aarch64

discrepancies \[8\] / recommendation · Review the cited methods and confirm hardware. Its effect is hypothetical.

discrepancies \[9\] / setting · hyperparameters

discrepancies \[9\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[9\] / observed\_difference / published · 0.459948

discrepancies \[9\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[9\] / observed\_difference / signed · 2.39205e-07

discrepancies \[9\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[9\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[9\] / observed\_difference / unit · native

discrepancies \[9\] / observed\_difference / tolerance · 0.02

discrepancies \[9\] / observed\_difference / within · true

discrepancies \[9\] / observed\_difference / direction · higher

discrepancies \[9\] / basis · missing evidence

discrepancies \[9\] / evidence / reported · \["init=k-means++,n\_init=10,random\_state=42,max\_iter=300,tol=0.0001,algorithm=lloyd.fit", "k=2", "k=3"\]

discrepancies \[9\] / evidence / actual · algorithm=lloyd, init=k-means++, max\_iter=300, n\_clusters=3, n\_init=10, tol=0.0001

discrepancies \[9\] / recommendation · Review the cited methods and confirm hyperparameters. Its effect is hypothetical.

discrepancies \[10\] / setting · protocol

discrepancies \[10\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[10\] / observed\_difference / published · 0.459948

discrepancies \[10\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[10\] / observed\_difference / signed · 2.39205e-07

discrepancies \[10\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[10\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[10\] / observed\_difference / unit · native

discrepancies \[10\] / observed\_difference / tolerance · 0.02

discrepancies \[10\] / observed\_difference / within · true

discrepancies \[10\] / observed\_difference / direction · higher

discrepancies \[10\] / basis · missing evidence

discrepancies \[10\] / evidence / reported · \[\]

discrepancies \[10\] / evidence / actual · full

discrepancies \[10\] / recommendation · Review the cited methods and confirm protocol. Its effect is hypothetical.

discrepancies \[11\] / setting · samples

discrepancies \[11\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[11\] / observed\_difference / published · 0.459948

discrepancies \[11\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[11\] / observed\_difference / signed · 2.39205e-07

discrepancies \[11\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[11\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[11\] / observed\_difference / unit · native

discrepancies \[11\] / observed\_difference / tolerance · 0.02

discrepancies \[11\] / observed\_difference / within · true

discrepancies \[11\] / observed\_difference / direction · higher

discrepancies \[11\] / basis · missing evidence

discrepancies \[11\] / evidence / reported · \[\]

discrepancies \[11\] / evidence / actual · 150

discrepancies \[11\] / recommendation · Review the cited methods and confirm samples. Its effect is hypothetical.

discrepancies \[12\] / setting · statistics

discrepancies \[12\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[12\] / observed\_difference / published · 0.459948

discrepancies \[12\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[12\] / observed\_difference / signed · 2.39205e-07

discrepancies \[12\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[12\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[12\] / observed\_difference / unit · native

discrepancies \[12\] / observed\_difference / tolerance · 0.02

discrepancies \[12\] / observed\_difference / within · true

discrepancies \[12\] / observed\_difference / direction · higher

discrepancies \[12\] / basis · missing evidence

discrepancies \[12\] / evidence / reported · \[\]

discrepancies \[12\] / evidence / actual · single evaluation

discrepancies \[12\] / recommendation · Review the cited methods and confirm statistics. Its effect is hypothetical.

discrepancies \[13\] / setting · target\_column

discrepancies \[13\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[13\] / observed\_difference / published · 0.459948

discrepancies \[13\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[13\] / observed\_difference / signed · 2.39205e-07

discrepancies \[13\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[13\] / observed\_difference / relative · 5.200696600485272e-07

discrepancies \[13\] / observed\_difference / unit · native

discrepancies \[13\] / observed\_difference / tolerance · 0.02

discrepancies \[13\] / observed\_difference / within · true

discrepancies \[13\] / observed\_difference / direction · higher

discrepancies \[13\] / basis · missing evidence

discrepancies \[13\] / evidence / reported · \[\]

discrepancies \[13\] / evidence / actual · none

discrepancies \[13\] / recommendation · Review the cited methods and confirm target column. Its effect is hypothetical.

discrepancies \[14\] / setting · task

discrepancies \[14\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

discrepancies \[14\] / observed\_difference / published · 0.459948

discrepancies \[14\] / observed\_difference / observed · 0.45994823920518646

discrepancies \[14\] / observed\_difference / signed · 2.39205e-07

discrepancies \[14\] / observed\_difference / absolute · 2.39205e-07

discrepancies \[14\] / observed\_difference / relative · 5.200696600485272e-07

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

discrepancies \[16\] / setting · Repeated features

discrepancies \[16\] / basis · hypothesis

discrepancies \[16\] / evidence · Multiple records have identical inputs

discrepancies \[16\] / recommendation · Check source independence before splitting

configuration / features · \["sepal length (cm)", "sepal width (cm)", "petal length (cm)", "petal width (cm)"\]

configuration / split\_configuration / strategy · full

configuration / split\_configuration / test\_size · 0.2

configuration / split\_configuration / validation\_size · 0.15

configuration / split\_configuration / folds · 5

configuration / split\_configuration / random\_seed · 42

configuration / split\_configuration / group\_column · null

configuration / split\_configuration / time\_column · null

configuration / algorithm · kmeans

configuration / hyperparameters / n\_clusters · 3

configuration / hyperparameters / init · k-means++

configuration / hyperparameters / n\_init · 10

configuration / hyperparameters / max\_iter · 300

configuration / hyperparameters / tol · 0.0001

configuration / hyperparameters / algorithm · lloyd

configuration / preprocessing / missing\_values · median

configuration / preprocessing / scaling · standard

configuration / preprocessing / encoding · one\_hot

configuration / preprocessing / categorical · \[\]

configuration / preprocessing / numeric · \["sepal length (cm)", "sepal width (cm)", "petal length (cm)", "petal width (cm)"\]

configuration / preprocessing / balance · none

configuration / preprocessing / outliers · none

configuration / preprocessing / remove\_constants · false

configuration / preprocessing / pca · null

configuration / evaluation\_metrics · \["silhouette"\]

configuration / verification\_tolerance / silhouette · 0.02

configuration / assumptions · \["Synthetic software fixture only. Retain all rows and all unlabeled numeric features. No missing cells to impute.", "Confirm preprocessing against the cited methods."\]

configuration / methodology\_deviations · \["Software versions differ from fixture. The worker pins Python 3.11, NumPy 2.2.6 and scikit-learn 1.5.2."\]

configuration / positive\_label · null

configuration / experiment\_id · 7dd9a6b9-94a2-4d77-8a91-ea63c3571903

configuration / version · 1

configuration / workspace\_id · 1

configuration / paper\_id · 2

configuration / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / paper\_sha256 · ca194b55c113bde62235523c3c72e4f0a9865665f89e8139f773c992fdc5b539

configuration / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

configuration / objective · Iris at k=3 achieves silhouette 0.459948

configuration / dataset\_id · 7a1bbae2-2085-48a3-8270-c09a28c70fde

configuration / dataset\_version · 1

configuration / dataset / id · 7a1bbae2-2085-48a3-8270-c09a28c70fde

configuration / dataset / workspace\_id · 1

configuration / dataset / owner\_id · 1

configuration / dataset / name · Iris

configuration / dataset / description · 

configuration / dataset / archived · false

configuration / dataset / version · 1

configuration / dataset / version\_id · 65de1234-7c92-4707-99ee-3b20cb4db65a

configuration / dataset / paper\_id · null

configuration / dataset / claim\_id · null

configuration / dataset / created\_at · 2026-12-22T09:12:32.653221+00:00

configuration / dataset / status · analyzed

configuration / dataset / sha256 · 9e9a173037b493d682c174f608f9bbeb86787eb5484c3d917f50a0fefa2231f8

configuration / dataset / filename · Iris.csv

configuration / dataset / format · csv

configuration / dataset / bytes · 2470

configuration / dataset / table\_hash · 39d616cb483f706f6bd3386f2dd6535f84c17cb16db0125b7a2aafce740ec280

configuration / dataset / source / provider · upload

configuration / dataset / source / version · scikit-learn 1.5.2

configuration / dataset / source / license · 

configuration / dataset / task\_type · clustering

configuration / dataset / target\_column · null

configuration / dataset / rows · 150

configuration / dataset / features · 4

configuration / dataset / warnings · 2

configuration / task\_type · clustering

configuration / target\_column · null

configuration / baseline · kmeans

configuration / quality\_hash · a26faeba6b39bbf140adbe97108e5a18fc220d1cd4c318842006a272a81b1afc

configuration / split\_id · 2a1b4b91-0a00-4016-9cf0-ddf333cdca94

configuration / split\_hash · c6ab2867a528766d1a64627261e932fb00b4a92943306950a25eca52b261787f

configuration / leakage \[1\] / title · Repeated features

configuration / leakage \[1\] / columns · \[\]

configuration / leakage \[1\] / records · 1

configuration / leakage \[1\] / evidence · Multiple records have identical inputs

configuration / leakage \[1\] / recommendation · Check source independence before splitting

configuration / leakage \[1\] / basis · potential

configuration / leakage \[1\] / severity · warning

configuration / leakage \[1\] / review\_status · pending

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

configuration / published\_results \[1\] / id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

configuration / published\_results \[1\] / version · 1

configuration / published\_results \[1\] / review · pending

configuration / published\_results \[1\] / reported / claim\_text · Iris at k=3 achieves silhouette 0.459948

configuration / published\_results \[1\] / reported / claim\_type · performance

configuration / published\_results \[1\] / reported / algorithm · KMeans

configuration / published\_results \[1\] / reported / dataset · Iris

configuration / published\_results \[1\] / reported / metric · silhouette

configuration / published\_results \[1\] / reported / reported\_value · 0.459948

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

configuration / published\_results \[1\] / reported / experimental\_settings / n\_clusters · 3

configuration / published\_results \[1\] / reported / testable · true

configuration / published\_results \[1\] / reported / missing\_information · \[\]

configuration / published\_results \[1\] / reported / basis · reported

configuration / published\_results \[1\] / evidence \[1\] / page\_number · 2

configuration / published\_results \[1\] / evidence \[1\] / section · Results

configuration / published\_results \[1\] / evidence \[1\] / evidence\_text · Iris at k=3 achieves silhouette 0.459948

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

configuration / sources / retrieved \[1\] / chunk\_id · 1e72d27a-b887-501d-8fc9-ffece0cb1501

configuration / sources / retrieved \[1\] / paper\_id · 2

configuration / sources / retrieved \[1\] / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / retrieved \[1\] / page\_number · 2

configuration / sources / retrieved \[1\] / section · Results

configuration / sources / retrieved \[1\] / evidence\_text · Iris at k=3 achieves silhouette 0.459948

configuration / sources / retrieved \[1\] / content\_type · scientific\_claim

configuration / sources / retrieved \[1\] / source\_version · 1

configuration / sources / retrieved \[1\] / source\_element\_ids · \["b3c951ce-57e5-4475-9c95-e4b57b2a84e7", 8\]

configuration / sources / retrieved \[1\] / claim\_id · b3c951ce-57e5-4475-9c95-e4b57b2a84e7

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

configuration / sources / retrieved \[4\] / chunk\_id · 7dd91815-f787-5fa8-8dd8-78f103cce329

configuration / sources / retrieved \[4\] / paper\_id · 2

configuration / sources / retrieved \[4\] / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / retrieved \[4\] / page\_number · 2

configuration / sources / retrieved \[4\] / section · Results

configuration / sources / retrieved \[4\] / evidence\_text · Wine at k=2 achieves silhouette 0.259317

configuration / sources / retrieved \[4\] / content\_type · scientific\_claim

configuration / sources / retrieved \[4\] / source\_version · 1

configuration / sources / retrieved \[4\] / source\_element\_ids · \["aab0a3da-b92b-447d-874a-b7b8bce1d320", 15\]

configuration / sources / retrieved \[4\] / claim\_id · aab0a3da-b92b-447d-874a-b7b8bce1d320

configuration / sources / retrieved \[4\] / review · pending

configuration / sources / retrieved \[4\] / relationships · \[\]

configuration / sources / retrieved \[5\] / chunk\_id · 7b1d0055-4654-505b-926d-447c3d3dd88b

configuration / sources / retrieved \[5\] / paper\_id · 2

configuration / sources / retrieved \[5\] / paper\_title · Feature Standardization and K-Means Clustering on Iris and Wine

configuration / sources / retrieved \[5\] / page\_number · 2

configuration / sources / retrieved \[5\] / section · Table

configuration / sources / retrieved \[5\] / evidence\_text · Table 2 reports actual results obtained using the supplied protocol. Silhouette is unitless; higher values indicate better internal separation under the specified representation. Inertia is the within-cluster sum of squared distances. Dataset = Iris \| k = 3 \| Silhouette = 0.459948 \| Inertia = 139.8205 \| Iterations = 4

configuration / sources / retrieved \[5\] / content\_type · table

configuration / sources / retrieved \[5\] / source\_version · 1

configuration / sources / retrieved \[5\] / source\_element\_ids · \[4\]

configuration / sources / retrieved \[5\] / columns · \["Dataset", "k", "Silhouette", "Inertia", "Iterations"\]

configuration / sources / retrieved \[5\] / row · \["Iris", "3", "0.459948", "139.8205", "4"\]

configuration / sources / retrieved \[5\] / row\_index · 1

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

quality / rows · 150

quality / features · 4

quality / memory\_bytes · 4932

quality / types / numeric · 4

quality / columns / sepal length (cm) / type · numeric

quality / columns / sepal length (cm) / unique · 35

quality / columns / sepal length (cm) / missing · 0

quality / columns / sepal length (cm) / missing\_pct · 0.0

quality / columns / sepal length (cm) / placeholders · {}

quality / columns / sepal length (cm) / min · 4.3

quality / columns / sepal length (cm) / max · 7.9

quality / columns / sepal length (cm) / mean · 5.843333333333334

quality / columns / sepal length (cm) / median · 5.8

quality / columns / sepal length (cm) / std · 0.828066127977863

quality / columns / sepal length (cm) / variance · 0.6856935123042507

quality / columns / sepal length (cm) / q1 · 5.1

quality / columns / sepal length (cm) / q3 · 6.4

quality / columns / sepal length (cm) / iqr · 1.3000000000000007

quality / columns / sepal length (cm) / skewness · 0.3149109566369728

quality / columns / sepal length (cm) / histogram · \[5, 11, 25, 11, 21, 16, 19, 14, 15, 6, 2, 5\]

quality / columns / sepal length (cm) / edges · \[4.3, 4.6, 4.9, 5.2, 5.5, 5.8, 6.1, 6.4, 6.7, 7.0, 7.300000000000001, 7.6000000000000005, 7.9\]

quality / columns / sepal length (cm) / iqr\_outliers · 0

quality / columns / sepal length (cm) / z\_outliers · 0

quality / columns / sepal width (cm) / type · numeric

quality / columns / sepal width (cm) / unique · 23

quality / columns / sepal width (cm) / missing · 0

quality / columns / sepal width (cm) / missing\_pct · 0.0

quality / columns / sepal width (cm) / placeholders · {}

quality / columns / sepal width (cm) / min · 2.0

quality / columns / sepal width (cm) / max · 4.4

quality / columns / sepal width (cm) / mean · 3.0573333333333337

quality / columns / sepal width (cm) / median · 3.0

quality / columns / sepal width (cm) / std · 0.4358662849366982

quality / columns / sepal width (cm) / variance · 0.189979418344519

quality / columns / sepal width (cm) / q1 · 2.8

quality / columns / sepal width (cm) / q3 · 3.3

quality / columns / sepal width (cm) / iqr · 0.5

quality / columns / sepal width (cm) / skewness · 0.31896566471359966

quality / columns / sepal width (cm) / histogram · \[1, 7, 11, 28, 10, 37, 31, 10, 9, 2, 3, 1\]

quality / columns / sepal width (cm) / edges · \[2.0, 2.2, 2.4, 2.6, 2.8000000000000003, 3.0, 3.2, 3.4000000000000004, 3.6000000000000005, 3.8000000000000003, 4.0, 4.200000000000001, 4.4\]

quality / columns / sepal width (cm) / iqr\_outliers · 4

quality / columns / sepal width (cm) / z\_outliers · 1

quality / columns / petal length (cm) / type · numeric

quality / columns / petal length (cm) / unique · 43

quality / columns / petal length (cm) / missing · 0

quality / columns / petal length (cm) / missing\_pct · 0.0

quality / columns / petal length (cm) / placeholders · {}

quality / columns / petal length (cm) / min · 1.0

quality / columns / petal length (cm) / max · 6.9

quality / columns / petal length (cm) / mean · 3.7580000000000005

quality / columns / petal length (cm) / median · 4.35

quality / columns / petal length (cm) / std · 1.7652982332594662

quality / columns / petal length (cm) / variance · 3.116277852348993

quality / columns / petal length (cm) / q1 · 1.6

quality / columns / petal length (cm) / q3 · 5.1

quality / columns / petal length (cm) / iqr · 3.4999999999999996

quality / columns / petal length (cm) / skewness · -0.27488417975101276

quality / columns / petal length (cm) / histogram · \[24, 26, 0, 0, 3, 8, 18, 25, 18, 17, 7, 4\]

quality / columns / petal length (cm) / edges · \[1.0, 1.4916666666666667, 1.9833333333333334, 2.475, 2.966666666666667, 3.4583333333333335, 3.95, 4.441666666666666, 4.933333333333334, 5.425000000000001, 5.916666666666667, 6.408333333333333, 6.9\]

quality / columns / petal length (cm) / iqr\_outliers · 0

quality / columns / petal length (cm) / z\_outliers · 0

quality / columns / petal width (cm) / type · numeric

quality / columns / petal width (cm) / unique · 22

quality / columns / petal width (cm) / missing · 0

quality / columns / petal width (cm) / missing\_pct · 0.0

quality / columns / petal width (cm) / placeholders · {}

quality / columns / petal width (cm) / min · 0.1

quality / columns / petal width (cm) / max · 2.5

quality / columns / petal width (cm) / mean · 1.1993333333333336

quality / columns / petal width (cm) / median · 1.3

quality / columns / petal width (cm) / std · 0.7622376689603465

quality / columns / petal width (cm) / variance · 0.5810062639821029

quality / columns / petal width (cm) / q1 · 0.3

quality / columns / petal width (cm) / q3 · 1.8

quality / columns / petal width (cm) / iqr · 1.5

quality / columns / petal width (cm) / skewness · -0.10296674764898116

quality / columns / petal width (cm) / histogram · \[34, 14, 2, 0, 7, 8, 21, 16, 14, 11, 9, 14\]

quality / columns / petal width (cm) / edges · \[0.1, 0.3, 0.5, 0.7, 0.8999999999999999, 1.0999999999999999, 1.3, 1.5, 1.7, 1.9, 2.0999999999999996, 2.3, 2.5\]

quality / columns / petal width (cm) / iqr\_outliers · 0

quality / columns / petal width (cm) / z\_outliers · 0

quality / missing\_rows · 0

quality / patterns · \[\]

quality / duplicates · 1

quality / repeated\_features · 1

quality / distribution · {}

quality / correlations / sepal length (cm) / sepal length (cm) · 1.0

quality / correlations / sepal length (cm) / sepal width (cm) · -0.11756978413300091

quality / correlations / sepal length (cm) / petal length (cm) · 0.8717537758865838

quality / correlations / sepal length (cm) / petal width (cm) · 0.8179411262715759

quality / correlations / sepal width (cm) / sepal length (cm) · -0.11756978413300091

quality / correlations / sepal width (cm) / sepal width (cm) · 1.0

quality / correlations / sepal width (cm) / petal length (cm) · -0.4284401043305387

quality / correlations / sepal width (cm) / petal width (cm) · -0.36612593253643755

quality / correlations / petal length (cm) / sepal length (cm) · 0.8717537758865838

quality / correlations / petal length (cm) / sepal width (cm) · -0.4284401043305387

quality / correlations / petal length (cm) / petal length (cm) · 1.0

quality / correlations / petal length (cm) / petal width (cm) · 0.9628654314027961

quality / correlations / petal width (cm) / sepal length (cm) · 0.8179411262715759

quality / correlations / petal width (cm) / sepal width (cm) · -0.36612593253643755

quality / correlations / petal width (cm) / petal length (cm) · 0.9628654314027961

quality / correlations / petal width (cm) / petal width (cm) · 1.0

quality / quality · \["Redundant features may include petal width (cm) and petal length (cm)"\]

quality / leakage \[1\] / title · Repeated features

quality / leakage \[1\] / columns · \[\]

quality / leakage \[1\] / records · 1

quality / leakage \[1\] / evidence · Multiple records have identical inputs

quality / leakage \[1\] / recommendation · Check source independence before splitting

quality / leakage \[1\] / basis · potential

quality / leakage \[1\] / severity · warning

quality / leakage \[1\] / review\_status · pending

quality / recommendations · \["Verify the unit of observation and any preprocessing done before upload.", "Investigate duplicate records before removal.", "Inspect outliers before choosing robust scaling or training-only clipping."\]

quality / limitations · \["Top 20 missing patterns and 100 classes shown. Blank and common placeholder tokens interpreted as missing.", "Pearson and IQR diagnostics are exploratory. Independence and upstream fitting need review."\]

validation / valid · true

validation / errors · \[\]

validation / checks · \["Pydantic settings", "split integrity", "AST", "imports", "template", "Ruff"\]

validation / code\_hash · a88ef4ff5abcd89ed6620f1ed6076e068eb0da5ac2b862679a0bca6e95604ecc

validation / template\_version · 1

run\_id · 3f6233fb-6daa-4e7a-bd3e-368d7bb7d3f7

completed\_at · 2026-12-22T09:16:48.504811+00:00

metrics / silhouette / value · 0.45994823920518646

metrics / silhouette / status · measured

metrics / silhouette / folds · \[0.45994823920518646\]

metrics / silhouette / aggregation · unweighted fold mean

metrics / silhouette / split · full

metrics / silhouette / definition · Euclidean, noise counts as a cluster

manifest / image\_id · 58664acb780406952b52c2dd9ad0ec4f72df7e35135dce0d99e16cd5ef8ad8c7

manifest / review / decision · approved

manifest / review / reviewed\_by · 1

manifest / review / reviewed\_at · 2026-12-22T09:16:34.863875+00:00

manifest / review / note · Explicit human decision in session: I approve these eight frozen runs only. Batch SHA-256 5ae4f93639ff5fc7e1f9d2dc83f8d1c4e261bad89224d0a31aaef1bf765e0ed2. One execution only.

manifest / review / warning\_review · acknowledged

manifest / review / findings \[1\] / title · Repeated features

manifest / review / findings \[1\] / columns · \[\]

manifest / review / findings \[1\] / records · 1

manifest / review / findings \[1\] / evidence · Multiple records have identical inputs

manifest / review / findings \[1\] / recommendation · Check source independence before splitting

manifest / review / findings \[1\] / basis · potential

manifest / review / findings \[1\] / severity · warning

manifest / review / findings \[1\] / review\_status · pending

manifest / limits / image\_id · 58664acb780406952b52c2dd9ad0ec4f72df7e35135dce0d99e16cd5ef8ad8c7

manifest / limits / timeout · 90

manifest / limits / memory\_mb · 768

manifest / limits / cpus · 1

manifest / limits / pids · 64

manifest / limits / output\_bytes · 8388608

manifest / limits / network · none

manifest / limits / uid · 65534

manifest / limits / extended · false

manifest / approval\_id · aae919b8-c00c-4b82-b8bb-af26b5a9f881

manifest / fingerprint · 433cab9acd87dde93264acfe07348cc7023f0663e1cf2da89d730b2736f6e5be

manifest / config\_version · 1

manifest / code\_hash · a88ef4ff5abcd89ed6620f1ed6076e068eb0da5ac2b862679a0bca6e95604ecc

manifest / dataset\_sha256 · 9e9a173037b493d682c174f608f9bbeb86787eb5484c3d917f50a0fefa2231f8

manifest / mounted\_table\_sha256 · 39d616cb483f706f6bd3386f2dd6535f84c17cb16db0125b7a2aafce740ec280

manifest / split\_hash · c6ab2867a528766d1a64627261e932fb00b4a92943306950a25eca52b261787f

manifest / preflight\_attempts · 1

manifest / resources / training\_seconds · 0.009682311000005939

manifest / resources / inference\_seconds · 2.919999815276242e-07

manifest / resources / seconds · 0.012099827000042751

manifest / resources / cpu\_seconds · 0.611745

manifest / resources / peak\_kib · 157564

manifest / environment / python · 3.11.18

manifest / environment / machine · aarch64

manifest / environment / versions / numpy · 2.2.6

manifest / environment / versions / pandas · 2.3.3

manifest / environment / versions / scikit-learn · 1.5.2

manifest / environment / versions / scipy · 1.13.1

manifest / classes · \[\]

runs \[1\] / id · 3f6233fb-6daa-4e7a-bd3e-368d7bb7d3f7

runs \[1\] / seed · 42

runs \[1\] / metrics / silhouette / value · 0.45994823920518646

runs \[1\] / metrics / silhouette / status · measured

runs \[1\] / metrics / silhouette / folds · \[0.45994823920518646\]

runs \[1\] / metrics / silhouette / aggregation · unweighted fold mean

runs \[1\] / metrics / silhouette / split · full

runs \[1\] / metrics / silhouette / definition · Euclidean, noise counts as a cluster

limitations · \["Floating point libraries, CPU and thread scheduling can affect repeatability.", "Classification reports pool held-out predictions. Scalar metrics use the unweighted fold mean.", "No causal attribution. Repeated runs on shared data are dependent. No population confidence interval is inferred.", "A dataset name alone does not establish identity. Missing evidence and unreviewed claims limit conclusions."\]