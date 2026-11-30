# Module 2 – Analytics Pipeline

## Titanic Dataset – Exploratory Data Analysis and Predictive Modeling
## Live Demo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://titanic-survival-predictor-pavan.streamlit.app/)

Try the interactive Titanic Survival Predictor.

Enter passenger details to generate real-time survival
predictions using the trained Random Forest pipeline.

The application is deployed using Streamlit Community Cloud.

### Project Overview

This module is part of the Zepto Data & AI Platform project. It implements an end-to-end data analytics and machine learning workflow using the Titanic dataset.

The project is divided into two parts:

- **Part A:** Exploratory Data Analysis and Data Cleaning
- **Part B:** Predictive Modeling and Model Evaluation

## Objectives

- Explore passenger characteristics and survival patterns.
- Identify and handle missing values and outliers.
- Perform statistical analysis and data visualization.
- Build leakage-aware machine learning pipelines.
- Evaluate and compare classification models.
- Investigate class imbalance using class weighting and SMOTE.
- Optimize Random Forest using hyperparameter tuning.
- Predict ticket fares using Linear Regression.
- Save and verify a reusable machine learning pipeline.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical computations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Scikit-learn | Preprocessing and machine learning |
| Imbalanced-learn | Class imbalance handling |
| Joblib | Model persistence |
| Google Colab | Development environment |
| GitHub | Version control and documentation |

## Project Structure

```text
analytics/
├── 01_eda.ipynb
├── 02_modeling.ipynb
├── titanic.csv
├── best_model.pkl
└── README.md
```

## Part A – Exploratory Data Analysis

### Dataset Overview

- Original records: 891
- Original features: 15
- Cleaned records: 889
- Cleaned features: 14

### Data Cleaning

- Handled missing age values using median imputation.
- Removed records with missing embarkation information.
- Removed the deck column due to its high missing-value percentage.
- Identified outliers using the Interquartile Range (IQR) method.

### Statistical Analysis and Visualization

- Histograms and boxplots
- Mean, median and mode analysis
- Survival rate analysis
- Passenger class and gender analysis
- Correlation heatmap
- Exploratory feature standardization

### Key Findings

| Observation | Result |
|---|---:|
| Female survival rate | 74.04% |
| Male survival rate | 18.89% |
| First-class survival rate | 62.62% |
| Second-class survival rate | 47.28% |
| Third-class survival rate | 24.24% |
| Age outliers | 65 |
| Fare outliers | 114 |

The analysis revealed that gender and passenger class were strongly associated with survival outcomes. The fare distribution also exhibited positive skewness.

## Part B – Predictive Modeling

### Data Preprocessing

The original Titanic dataset was divided into training and testing sets using an 80:20 stratified split.

- Training samples: 712
- Testing samples: 179
- Numerical missing values: Median imputation
- Categorical missing values: Most frequent imputation
- Numerical scaling: StandardScaler
- Categorical encoding: OneHotEncoder

ColumnTransformer and Pipeline were used to ensure that preprocessing was fitted only on training data, preventing data leakage.

### Classification Models

Three baseline classification algorithms were implemented:

- Logistic Regression
- Decision Tree
- Random Forest

### Classification Performance

| Model | Accuracy | Precision | Recall | F1 Score |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.8045 | 0.7931 | 0.6667 | 0.7244 |
| Decision Tree | 0.8156 | 0.7727 | 0.7391 | 0.7556 |
| Random Forest | 0.8156 | 0.8000 | 0.6957 | 0.7442 |
| Tuned Random Forest | 0.8156 | 0.8214 | 0.6667 | 0.7360 |

Confusion matrices, ROC curves, ROC-AUC scores and Decision Tree visualization are available in the modeling notebook.

### Class Imbalance Handling

Three Logistic Regression variants were evaluated.

| Strategy | Precision | Recall | F1 Score |
|---|---:|---:|---:|
| Baseline | 0.7931 | 0.6667 | 0.7244 |
| Balanced Class Weights | 0.7297 | 0.782
