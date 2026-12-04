
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score


def test_dataset():
    data = pd.DataFrame({
        "Books_Borrowed": [5, 10, 15, 40, 45, 50],
        "Total_Visits": [3, 8, 12, 35, 40, 45],
        "Late_Returns": [0, 1, 2, 5, 6, 7]
    })

    assert not data.empty
    assert data.isnull().sum().sum() == 0


def test_clustering():
    data = np.array([
        [5, 3], [10, 8], [15, 12],
        [40, 35], [45, 40], [50, 45]
    ])

    scaled_data = StandardScaler().fit_transform(data)

    model = KMeans(
        n_clusters=2,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(scaled_data)

    assert len(labels) == len(data)
    assert len(set(labels)) == 2


def test_silhouette_score():
    data = np.array([
        [5, 3], [10, 8], [15, 12],
        [40, 35], [45, 40], [50, 45]
    ])

    scaled_data = StandardScaler().fit_transform(data)

    model = KMeans(
        n_clusters=2,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(scaled_data)

    score = silhouette_score(scaled_data, labels)

    assert -1 <= score <= 1
    assert not np.isnan(score)
