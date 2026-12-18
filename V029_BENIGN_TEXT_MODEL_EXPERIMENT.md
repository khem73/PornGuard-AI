# V029 Benign Text Model Experiment

## Dataset

No external dataset was downloaded. The strict restrictions forbid downloading
datasets. The demonstration uses a small in-repo synthetic dataset of neutral
categories: education, programming, news, shopping, entertainment. Source and
licence: in-repo synthetic data, no third-party rights.

## Training

A ToyCentroidClassifier (nearest centroid over TF-IDF vectors) was trained on
the synthetic examples. Training and inference use the same normalization,
tokenization, and TF-IDF transformation.

## Export

`exportToyModel` serializes vocabulary, IDF values, centroids, labels, feature
schema version, and provenance into a JSON object. `importToyModel`
reconstructs the model. The model is labelled "BENIGN TEXT CLASSIFICATION
DEMONSTRATION" and "TOY RESEARCH MODEL - NOT SUITABLE FOR ADULT-CONTENT
DETECTION".

## Result

The model runs locally in the browser and classifies harmless examples into
neutral categories. It is not an adult-content detector and must not be
represented as one. A real task-specific classifier requires a licensed,
representative, evaluated dataset.