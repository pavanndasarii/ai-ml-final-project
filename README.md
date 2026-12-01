# AI/ML Final Projects

An end-to-end AI and Machine Learning capstone portfolio covering
data engineering, predictive machine learning and Generative AI
application development.

This repository contains three projects that demonstrate practical
experience in data collection, preprocessing, exploratory data
analysis, model development, semantic retrieval, API development
and application deployment.

## Project Overview

| Project | Domain | Final Outcome |
|---|---|---|
| Books Data Pipeline | Data Engineering | Automated data collection and SQLite storage |
| Titanic Survival Prediction | Machine Learning | Deployed survival prediction application |
| SwiftBasket Support Assistant | Generative AI | Dockerized RAG-based customer support API |

## 1. Books Data Pipeline

### Objective

Develop an automated data pipeline to collect, clean, transform
and store book information from an e-commerce website.

### Implementation

- Scraped 100 books from five listing pages.
- Extracted book titles, prices, ratings, availability and categories.
- Cleaned and transformed raw data using Pandas.
- Converted book prices from GBP to INR using a fixed exchange rate.
- Designed a relational SQLite database.
- Implemented SQL queries and data integrity validation.

### Technologies

Python, Requests, BeautifulSoup, Pandas, SQLite and SQL.

### Outcome

A structured and reusable data pipeline that converts unstructured
website information into a queryable relational database.

[Explore Books Data Pipeline](./data_pipeline/)

## 2. Titanic Data Analytics and Machine Learning

### Objective

Analyze passenger information and develop a machine learning
model to predict passenger survival.

### Implementation

- Performed exploratory data analysis and visualization.
- Handled missing values and categorical features.
- Built preprocessing pipelines to prevent data leakage.
- Trained and compared multiple classification models.
- Applied class weighting and SMOTE to address class imbalance.
- Performed hyperparameter tuning using GridSearchCV.
- Evaluated models using multiple classification metrics.
- Saved the final model pipeline and deployed it using Streamlit.

### Final Model Performance

Selected model: Tuned Random Forest Classifier.

| Evaluation Metric | Result |
|---|---:|
| Test Accuracy | 81.56% |
| Precision | 82.14% |
| Recall | 66.67% |
| F1 Score | 73.60% |
| ROC-AUC | 83.91% |
| Cross-validation F1 Score | 73.72% |

### Technologies

Python, NumPy, Pandas, Matplotlib, Seaborn, Scikit-learn,
Imbalanced-learn, Joblib and Streamlit.

### Outcome

An interactive machine learning application that predicts passenger
survival based on user-provided passenger information.

[Explore Titanic Analytics and ML](./analytics/)

[Live Streamlit Application](https://titanic-survival-predictor-pavan.streamlit.app/)

## 3. SwiftBasket — Intelligent Customer Support Assistant

### Objective

Develop a document-grounded customer support assistant that
automates retrieval of company policy information and returns
structured responses to customer queries.

### Implementation

- Created a knowledge base of eight policy documents.
- Generated 384-dimensional embeddings using all-MiniLM-L6-v2.
- Indexed documents in ChromaDB using cosine similarity.
- Implemented top-3 semantic document retrieval.
- Designed structured prompts with grounding constraints.
- Built conditional query routing using LangGraph.
- Implemented Pydantic validation, corrective retries and
  fallback error responses.
- Developed a REST API using FastAPI and Uvicorn.
- Containerized the application using Docker.
- Verified offline inference inside a network-isolated container.

### Key Results

| Component | Result |
|---|---|
| Policy Documents | 8 |
| Embedding Dimensions | 384 |
| Document Retrieval | Top 3 |
| Policy API Testing | Passed |
| General API Testing | Passed |
| Docker Build and Execution | Passed |
| Offline Mock-mode Inference | Verified |

### Technologies

Python, Sentence Transformers, ChromaDB, LangGraph,
Pydantic, FastAPI, Uvicorn and Docker.

### Outcome

A containerized customer support backend capable of semantic
policy retrieval and structured mock-mode response generation
without internet access or external LLM services.

Optional real-LLM integration is implemented but has not been
tested against a live provider.

[Explore SwiftBasket Support Assistant](./support_assistant/)

## Repository Structure

```text
ai-ml-final-project/
│
├── data_pipeline/
│   ├── 01_data_pipeline.ipynb
│   └── README.md
│
├── analytics/
│   ├── 01_eda.ipynb
│   ├── 02_modeling.ipynb
│   ├── best_model.pkl
│   ├── app.py
│   ├── requirements.txt
│   └── README.md
│
├── support_assistant/
│   ├── 03_support_assistant.ipynb
│   ├── main.py
│   ├── docs/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── requirements.txt
│   └── README.md
│
├── books.db
└── README.md
```

## Skills Demonstrated

- Python Programming
- Web Scraping and Data Engineering
- SQL and Relational Database Management
- Exploratory Data Analysis
- Feature Engineering and Data Preprocessing
- Supervised Machine Learning
- Model Evaluation and Hyperparameter Tuning
- Retrieval-Augmented Generation
- Vector Databases and Semantic Search
- Prompt Engineering
- REST API Development
- Docker Containerization
- Application Deployment
- Git and GitHub

## Development Environment

The projects were developed using Google Colab, with GitHub
for version control and project documentation.

Streamlit was used for machine learning application deployment,
while Docker Desktop on macOS was used to verify the
containerized customer support application.

## Author

**Pavan Kumar Dasari**

B.Tech — Electronics and Communication Engineering

Certification in Artificial Intelligence and Machine Learning
— Vishlesan I-Hub, IIT Patna, in association with Masai School.

[GitHub](https://github.com/pavanndasarii) |
[LinkedIn](https://www.linkedin.com/in/pavandasari2003/)

## Conclusion

This capstone portfolio demonstrates the progression from raw
data collection and processing to predictive machine learning
and document-grounded AI application development.

Each project focuses on practical implementation, structured
development, reproducibility and verified application outcomes.
