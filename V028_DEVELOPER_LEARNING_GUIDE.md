# V028 Developer Learning Guide

## What is webpage text classification?

It means reading the visible text of a web page and deciding what category it
belongs to. In this project it is research-only and advisory.

## What is TF-IDF?

TF-IDF stands for Term Frequency - Inverse Document Frequency. It turns text
into numbers. Common words get lower weight. Rare but meaningful words get
higher weight. The result is a sparse vector of numbers.

## What does an SVM do?

A Support Vector Machine is a linear classifier. It finds a boundary between
categories using the numeric features. This project uses a simple
nearest-centroid classifier instead, which is easier to explain.

## What is contextual classification?

It means using the surrounding text and structure of a page, not just single
keywords, to make a decision.

## How does the browser extract visible text?

The extension reads the DOM, picks visible elements like headings and
paragraphs, skips hidden and sensitive elements, and joins the text.

## How does a local classifier process text?

Normalize -> tokenize -> build TF-IDF vector -> pass to classifier -> get a
category and score. All steps run locally.

## Why are mock outputs not real AI predictions?

A mock classifier returns fixed values. It tests the pipeline shape, not
real understanding. A toy classifier uses synthetic neutral categories. Neither
detects adult content.

## Why is a trained and licensed dataset required?

Without real labelled data, no accuracy claim is valid. Without licence review,
no model may be redistributed. This project does not download datasets.

## How could this connect to shared normalized evidence?

The page-text result could become a second evidence signal alongside the image
signal, using a versioned multimodal evidence schema. It would remain advisory
until separately authorized.