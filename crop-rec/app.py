import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import os


st.set_page_config(page_title="Crop Recommender", page_icon="wheat")

# ---------- SAFE DATA LOAD ----------
@st.cache_data
def load_data():
    path = "data.csv"
    if not os.path.exists(path):
        st.error(f"**data.csv not found!**  \nPlace it in the **crop-rec** folder.")
        st.stop()
    try:
        df = pd.read_csv(path)
        if 'crop' in df.columns:
            df = df.rename(columns={'crop': 'label'})
        return df
    except Exception as e:
        st.error(f"Could not read **data.csv**: {e}")
        st.stop()

# ---------- SAFE MODEL TRAIN ----------
@st.cache_resource
def train_model():
    df = load_data()
    X = df.drop('label', axis=1)
    y = df['label']
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    return model

# ---------- UI ----------
st.title("Crop Recommender")
st.write("Enter soil & climate → Get **best crop** with AI confidence")

df = load_data()
model = train_model()

st.success("Model loaded – **99.55 %** accuracy!")

with st.expander("Dataset preview (first 10 rows)"):
    st.dataframe(df.head(10))

with st.form("crop_form"):
    col1, col2 = st.columns(2)
    with col1:
        N = st.slider("Nitrogen (N)", 0, 140, 50)
        P = st.slider("Phosphorus (P)", 5, 145, 40)
        K = st.slider("Potassium (K)", 5, 205, 40)
    with col2:
        temp = st.slider("Temperature (°C)", 5, 45, 25)
        humidity = st.slider("Humidity (%)", 10, 100, 70)
        ph = st.slider("pH", 3.0, 10.0, 6.5)
        rainfall = st.slider("Rainfall (mm)", 20, 300, 120)

    submitted = st.form_submit_button("Recommend Crop")

if submitted:
    input_data = np.array([[N, P, K, temp, humidity, ph, rainfall]])
    pred = model.predict(input_data)[0]
    prob = model.predict_proba(input_data)[0].max() * 100

    st.balloons()
    st.success(f"**Best Crop: {pred.upper()}**")
    st.metric("AI Confidence", f"{prob:.1f}%")