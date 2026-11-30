import streamlit as st
import pandas as pd
import joblib
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Titanic Survival Predictor",
    page_icon="🚢",
    layout="centered"
)

# Load trained model
@st.cache_resource
def load_model():
    model_path = Path(__file__).parent / "best_model.pkl"
    return joblib.load(model_path)

model = load_model()

# Application title
st.title("🚢 Titanic Survival Predictor")

st.write(
    "Predict passenger survival using a trained "
    "Random Forest machine learning model."
)

# Model performance
col1, col2, col3 = st.columns(3)

col1.metric("Accuracy", "81.56%")
col2.metric("Precision", "82.14%")
col3.metric("ROC-AUC", "0.8391")

st.divider()

# Passenger input form
st.subheader("Enter Passenger Details")

with st.form("passenger_form"):

    col1, col2 = st.columns(2)

    with col1:

        age = st.number_input(
            "Age",
            min_value=0.0,
            max_value=100.0,
            value=25.0
        )

        sex = st.selectbox(
            "Gender",
            ["female", "male"]
        )

        pclass = st.selectbox(
            "Passenger Class",
            [1, 2, 3],
            format_func=lambda x: {
                1: "First Class",
                2: "Second Class",
                3: "Third Class"
            }[x]
        )

    with col2:

        fare = st.number_input(
            "Ticket Fare",
            min_value=0.0,
            max_value=600.0,
            value=50.0
        )

        sibsp = st.number_input(
            "Siblings / Spouses",
            min_value=0,
            max_value=8,
            value=0
        )

        parch = st.number_input(
            "Parents / Children",
            min_value=0,
            max_value=6,
            value=0
        )

    embarked = st.selectbox(
        "Embarkation Port",
        ["S", "C", "Q"],
        format_func=lambda x: {
            "S": "Southampton",
            "C": "Cherbourg",
            "Q": "Queenstown"
        }[x]
    )

    submitted = st.form_submit_button(
        "Predict Survival",
        use_container_width=True
    )

# Generate prediction
if submitted:

    passenger = pd.DataFrame({
        "age": [age],
        "fare": [fare],
        "sibsp": [sibsp],
        "parch": [parch],
        "pclass": [pclass],
        "sex": [sex],
        "embarked": [embarked]
    })

    prediction = model.predict(passenger)[0]

    probability = model.predict_proba(passenger)[0][1]

    st.divider()
    st.subheader("Prediction Results")

    if prediction == 1:
        st.success("Predicted Outcome: Survived")
    else:
        st.error("Predicted Outcome: Not Survived")

    col1, col2 = st.columns(2)

    col1.metric(
        "Survival Probability",
        f"{probability * 100:.2f}%"
    )

    col2.metric(
        "Non-Survival Probability",
        f"{(1 - probability) * 100:.2f}%"
    )

    st.progress(float(probability))

    with st.expander("View Passenger Input"):
        st.dataframe(passenger)

# Sidebar
st.sidebar.title("About the Model")

st.sidebar.write("Algorithm: Tuned Random Forest")
st.sidebar.write("Number of Trees: 300")
st.sidebar.write("Maximum Depth: 10")
st.sidebar.write("CV F1 Score: 0.7372")
st.sidebar.write("OOB Accuracy: 82.30%")

st.sidebar.markdown(
    "[View GitHub Repository]"
    "(https://github.com/pavanndasarii/ai-ml-final-project)"
)

st.divider()

st.caption(
    "Educational machine learning project. "
    "Predictions are historical model estimates, "
    "not guaranteed survival outcomes."
)

st.caption("Developed by Pavan Kumar Dasari")
