# Trade-Offs Report – Level 37

## 1. Content-Based Filtering
Advantage:
Recommendations can be generated from movie metadata without
requiring a large history for every user.

Limitation:
The system may recommend movies with similar genres and descriptions
rather than discovering unexpected user interests.

## 2. TF-IDF and Cosine Similarity
Advantage:
Sparse text features are efficient for metadata-based similarity.

Limitation:
The model does not understand deeper semantic meaning in descriptions.

## 3. Popularity Adjustment
Advantage:
Rating counts provide an additional signal when similarity scores
are close.

Limitation:
Popular movies may receive an advantage over less-rated movies.

## 4. Synthetic Dataset
Advantage:
Provides a reproducible dataset with 125,000 records for testing.

Limitation:
Synthetic ratings do not represent real audience behaviour.

## 5. Local Streamlit Deployment
Advantage:
Simple to run and demonstrate without a separate backend.

Limitation:
A hosted production application would need deployment,
monitoring, and persistent data storage.

## 6. Scalability
Advantage:
Sparse TF-IDF features reduce memory usage compared with dense
feature representations.

Limitation:
Computing similarities against the full movie catalog becomes
more expensive as the catalog grows.
