
# SMS Spam Detection Using Machine Learning

## Introduction

Text Classification is an important task in Natural Language Processing (NLP). It involves assigning predefined categories or labels 
to text data.

For this project, I selected SMS Spam Detection under the Text Classification category. 
The objective is to classify SMS messages into two categories: Ham and Spam.

Ham represents genuine and normal messages, while Spam represents unwanted or suspicious messages. 
This type of classification is useful for identifying unwanted messages and improving communication security.

## Objective

The main objectives of this project are:

- To understand and analyze an SMS text dataset.
- To identify the distribution of Ham and Spam messages.
- To build a simple baseline model.
- To implement a machine learning model using TF-IDF and Logistic Regression.
- To evaluate models using appropriate classification metrics.
- To compare model performance across multiple random seeds.
- To understand the importance of baseline-first evaluation.

## Dataset Description

I used the SMS Spam Collection dataset for this project. It contains SMS messages labelled as either Ham or Spam.

The dataset has two important columns:

- Label: Indicates whether a message is Ham or Spam.
- Text: Contains the actual SMS message.

The dataset was explored to understand its structure, class distribution, missing values, duplicate records and message lengths.

Since the dataset contains more Ham messages than Spam messages, it is an imbalanced classification dataset. 
Therefore, evaluating the model using accuracy alone would not be sufficient.

## Data Preprocessing and Exploration

Initially, I inspected the dataset using Pandas to understand its shape, columns and data types.

I checked for missing values and duplicate messages. 
I also examined the distribution of Ham and Spam messages using counts and percentages.

The dataset was cleaned by removing missing records, handling duplicate messages and checking for messages with conflicting labels.

After cleaning, the text messages were separated into input features (X), and their corresponding labels were stored 
as the target variable (y).

## Experimental Setup

I divided the cleaned dataset into training and testing sets using an 80:20 ratio.

Stratified splitting was used to maintain approximately the same Ham and Spam proportions in both sets.

To check the consistency of the results, experiments were repeated using three random seeds:

- 42
- 123
- 2026

The same evaluation metrics were used for comparing the models.

## Models Implemented

### A. Majority Classifier (Baseline)

The first model was a Majority Classifier using Scikit-learn's DummyClassifier with the most_frequent strategy.

It always predicts the most common class in the training dataset, regardless of the message content.

This model provides a simple baseline to understand how much improvement a machine learning model provides 
over a basic prediction strategy.

### B. TF-IDF with Logistic Regression

The second model used TF-IDF (Term Frequency-Inverse Document Frequency) to convert SMS messages into numerical features.

Unigrams and bigrams were considered to capture individual words and two-word combinations.

Logistic Regression was then used to classify the messages as Ham or Spam.

A Scikit-learn Pipeline was used so that TF-IDF was fitted only on the training data, helping prevent data leakage.

## Evaluation Metrics

The models were evaluated using the following metrics:

- Accuracy: Overall percentage of correct predictions.
- Spam Precision: Out of all messages predicted as Spam, how many were actually Spam?
- Spam Recall: Out of all actual Spam messages, how many were correctly identified?
- Spam F1-score: Harmonic mean of Spam Precision and Spam Recall.
- Fit Time: Time taken to train the model.

Mean and standard deviation were calculated across the three random seeds to understand average performance and variation.

## Results and Analysis

The Majority Classifier provided a basic performance benchmark. Since it always predicts the majority class, 
it cannot effectively identify Spam messages.

The TF-IDF with Logistic Regression model was evaluated against this baseline.

**Actual experimental results:**

'baseline_results.csv'

'baseline_summary.csv'

Based on the experimental results, TF-IDF + Logistic Regression performed significantly better than the Majority Classifier.

The experiment demonstrates why establishing a simple baseline is important before selecting a machine learning model. 
A model with high accuracy does not necessarily perform well on every class, particularly when the dataset is imbalanced.

Therefore, TF-IDF + Logistic Regression was the better-performing model among the two evaluated approaches.

An important observation was [write whether Logistic Regression improved Spam Recall and F1-score, 
and whether its performance was consistent across seeds].

## Limitations

This project has some limitations:

- The model was trained on a particular SMS dataset and may not perform equally well on all types of messages.
- New spam patterns and vocabulary may affect its performance.
- TF-IDF does not fully understand the meaning or context of sentences.
- The dataset contains more Ham messages than Spam messages, which makes class-wise evaluation important.

## 10. Conclusion

This project demonstrates how Natural Language Processing and Machine Learning can be used to classify 
SMS messages into Ham and Spam categories.

The experiments highlight the importance of building a baseline before implementing a more advanced model.

The project also helped me understand text preprocessing, TF-IDF feature extraction, Logistic Regression, 
classification metrics, data leakage prevention and evaluation across multiple random seeds.

Overall, this project provided practical experience in developing and evaluating a text classification system.
