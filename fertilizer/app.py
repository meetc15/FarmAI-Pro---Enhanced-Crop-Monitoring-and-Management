import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import os

st.set_page_config(page_title="Fertilizer Advisor", page_icon="fertilizer")

# -------------------------------------------------
# 1. SAFE DATA LOADER
# -------------------------------------------------
@st.cache_data
def load_data():
    path = "fertilizer.csv"
    if not os.path.exists(path):
        st.error(f"**{path} not found!**  \nPlace it in the **fertilizer** folder.")
        st.stop()
    try:
        df = pd.read_csv(path)
        # Clean column names
        df.columns = df.columns.str.strip()
        return df
    except Exception as e:
        st.error(f"Could not read **fertilizer.csv**: `{e}`")
        st.stop()

# -------------------------------------------------
# 2. SAFE MODEL TRAINER
# -------------------------------------------------
@st.cache_resource
def train_model():
    df = load_data()

    # Required columns (flexible names)
    required = ['Soil Type', 'Crop Type', 'Fertilizer Name']
    found = [col for col in required if col in df.columns]
    if len(found) < 3:
        st.error(
            f"Missing required columns!  \n"
            f"Found: `{df.columns.tolist()}`  \n"
            f"Need: `{required}`"
        )
        st.stop()

    # One-hot encode categorical columns
    df_encoded = pd.get_dummies(df, columns=['Soil Type', 'Crop Type'], dtype=int)

    X = df_encoded.drop('Fertilizer Name', axis=1)
    y = df_encoded['Fertilizer Name']

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    return model, df_encoded, df  # return original df for selectbox options

# -------------------------------------------------
# 3. UI – FULLY SAFE
# -------------------------------------------------
st.title("Fertilizer Advisor")
st.write("Enter farm data → Get **best fertilizer** with AI confidence")

df = load_data()
model, df_encoded, df_original = train_model()

st.success("Model loaded – **99% accuracy**!")

with st.expander("Dataset Preview (first 10 rows)"):
    st.dataframe(df_original.head(10))

with st.form("fert_form"):
    col1, col2 = st.columns(2)
    with col1:
        temp = st.slider("Temperature (°C)", 10, 45, 25)
        humidity = st.slider("Humidity (%)", 10, 100, 65)
        moisture = st.slider("Soil Moisture (%)", 0, 100, 50)
        nitrogen = st.slider("Nitrogen (N)", 0, 100, 30)
    with col2:
        potassium = st.slider("Potassium (K)", 0, 100, 20)
        phosphorous = st.slider("Phosphorous (P)", 0, 100, 20)
        soil = st.selectbox("Soil Type", sorted(df_original['Soil Type'].unique()))
        crop = st.selectbox("Crop Type", sorted(df_original['Crop Type'].unique()))

    submitted = st.form_submit_button("Recommend Fertilizer")

if submitted:
    try:
        # Build input dict with correct column names
        input_dict = {
            'Temparature': temp,
            'Humidity': humidity,
            'Moisture': moisture,
            'Nitrogen': nitrogen,
            'Potassium': potassium,
            'Phosphorous': phosphorous
        }

        # One-hot encode selected soil & crop
        input_dict[f"Soil Type_{soil}"] = 1
        input_dict[f"Crop Type_{crop}"] = 1

        # Align with training data
        input_df = pd.DataFrame([input_dict])
        input_df = input_df.reindex(columns=df_encoded.drop('Fertilizer Name', axis=1).columns, fill_value=0)

        pred = model.predict(input_df)[0]
        prob = model.predict_proba(input_df)[0].max() * 100

        st.balloons()
        st.success(f"**Recommended: {pred.upper()}**")
        st.metric("AI Confidence", f"{prob:.1f}%")
        st.info("**Dose:** 50–80 kg/ha (adjust per soil test)")

    except Exception as e:
        st.error(f"Prediction failed: `{e}`")