
# SMS Spam Detection Using Machine Learning

## Project Overview

This project is part of the **Week 12 – Text Classification** assignment.

The goal is to develop a machine learning model that automatically classifies SMS messages into two categories:

- **Ham:** Normal and genuine SMS messages.
- **Spam:** Unwanted or suspicious SMS messages.

This project demonstrates how Natural Language Processing (NLP) and Machine Learning techniques can be used for text classification.

## Project Category

- **Category:** Text Classification
- **Project Title:** SMS Spam Detection
- **Domain:** Natural Language Processing (NLP)
- **Task:** Binary Classification
- **Dataset:** SMS Spam Collection

## Dataset

The project uses the SMS Spam Collection dataset.

The dataset contains SMS messages with two columns:

| Column | Description |
|---|---|
| label | Category of the message (ham or spam) |
| text | Actual SMS message |

**Dataset source:**  
https://archive.ics.uci.edu/dataset/228/sms+spam+collection

## Technologies and Libraries

The following Python libraries are used:

- Python
- Pandas – Data loading and manipulation
- NumPy – Numerical operations
- Matplotlib – Data visualization
- Seaborn – Statistical visualization
- Scikit-learn – Machine learning and evaluation
- Time – Measuring model training time

## Project Workflow

The project follows a baseline-first approach.

1. Load and understand the SMS dataset.
2. Perform exploratory data analysis (EDA).
3. Check missing values and duplicate messages.
4. Analyze the distribution of Ham and Spam messages.
5. Clean the dataset.
6. Split the dataset into training and testing sets (80:20).
7. Train a Majority Classifier as the baseline.
8. Convert text into numerical features using TF-IDF.
9. Train a Logistic Regression classifier.
10. Evaluate both models using multiple metrics.
11. Repeat experiments using three random seeds.
12. Compare the mean and standard deviation of the results.

## Models Implemented

### Model 1: Majority Classifier

- Uses Scikit-learn's `DummyClassifier`.
- Uses the `most_frequent` strategy.
- Always predicts the most common class.
- Serves as a simple baseline for comparison.

### Model 2: TF-IDF + Logistic Regression

- Uses TF-IDF for text feature extraction.
- Considers unigrams and bigrams.
- Uses Logistic Regression for binary classification.
- Implements a Scikit-learn Pipeline to prevent data leakage during feature extraction.

## Experimental Setup

The dataset is divided into:

- Training data: 80%
- Testing data: 20%

Experiments are repeated using three random seeds:

- 42
- 123
- 2026

Stratified splitting is used to maintain class proportions in training and testing data.

## Evaluation Metrics

The models are evaluated using:

| Metric | Purpose |
|---|---|
| Accuracy | Measures overall correct predictions |
| Spam Precision | Measures how many predicted Spam messages are actually Spam |
| Spam Recall | Measures how many actual Spam messages are correctly identified |
| Spam F1-score | Balances Spam Precision and Recall |
| Fit Time | Measures model training time |

Mean and standard deviation are calculated across the three seeds to evaluate average performance and consistency.

## Project Results

The experimental results are saved in the `results/` directory.

- `baseline_results.csv` – Results for individual seeds.
- `baseline_summary.csv` – Mean and standard deviation across seeds.

The final comparison between the Majority Classifier and TF-IDF + Logistic Regression is based on the actual experimental results.


## How to Run the Project

### Step 1: Clone or download the project

Download the project files to your computer.

### Step 2: Install the required libraries

Run the following command in your terminal:

```bash
pip install pandas numpy matplotlib seaborn scikit-learn jupyter
```

### Step 3: Start Jupyter Notebook

```bash
jupyter notebook
```

### Step 4: Open the notebook

Open `SMS_Spam_Detection.ipynb`.

Make sure the `SMSSpamCollection` dataset file is in the same directory as the notebook.

### Step 5: Run the notebook

Execute the notebook cells from top to bottom to reproduce the experiments and generate the evaluation results.

## Key Learnings

Through this project, I learned:

- Fundamentals of NLP and text classification.
- Exploratory Data Analysis on text datasets.
- Text feature extraction using TF-IDF.
- Building a baseline using DummyClassifier.
- Implementing Logistic Regression.
- Evaluating imbalanced classification problems.
- Understanding Precision, Recall and F1-score.
- Preventing data leakage using Scikit-learn Pipelines.
- Comparing model performance across multiple random seeds.

## Conclusion

This project demonstrates a practical application of Machine Learning in text classification.

By comparing a simple Majority Classifier with TF-IDF and Logistic Regression, 
the project highlights the importance of baseline-first experimentation and proper model evaluation.

The experiments provide an understanding of how traditional machine learning techniques can be 
applied to identify unwanted SMS messages.
