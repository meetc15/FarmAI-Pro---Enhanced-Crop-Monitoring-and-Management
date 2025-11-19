import streamlit as st
import tensorflow as tf
from PIL import Image
import numpy as np
import os

st.set_page_config(page_title="Disease Detector", page_icon="leaf")

# -------------------------------------------------
# 1. SAFE MODEL LOADER
# -------------------------------------------------
@st.cache_resource
def load_model():
    model_path = "model.h5"
    if not os.path.exists(model_path):
        st.error(
            f"**model.h5 not found!**  \n"
            "Place the trained Keras model inside the **disease-id** folder."
        )
        st.stop()
    try:
        model = tf.keras.models.load_model(model_path)
        return model
    except Exception as e:
        st.error(f"Could not load **model.h5**: `{e}`")
        st.stop()

# Load once (will hit the cache on subsequent runs)
model = load_model()
st.success("Real CNN Model Loaded!")

# -------------------------------------------------
# 2. CLASS NAMES (keep exactly what you had)
# -------------------------------------------------
class_names = [
    'Tomato Bacterial Spot', 'Tomato Early Blight', 'Tomato Late Blight',
    'Tomato Leaf Mold', 'Tomato Septoria Spot', 'Tomato Spider Mites',
    'Tomato Target Spot', 'Tomato Mosaic Virus', 'Tomato Yellow Curl',
    'Tomato Healthy'
]

# -------------------------------------------------
# 3. UI – unchanged except for safety wrapper
# -------------------------------------------------
st.title("Plant Disease Detector")
st.write("Upload a **clear leaf photo** → AI identifies disease instantly.")

uploaded = st.file_uploader("Choose image...", type=["jpg", "png", "jpeg"])

if uploaded:
    img = Image.open(uploaded).convert("RGB")
    st.image(img, caption="Your Leaf", use_container_width=True)

    if st.button("Analyze Disease"):
        with st.spinner("Detecting..."):
            try:
                # 28×28 resize – exactly what your model expects
                img_resized = img.resize((28, 28))
                img_array = np.array(img_resized) / 255.0
                img_array = np.expand_dims(img_array, axis=0)   # shape (1,28,28,3)

                pred = model.predict(img_array)
                idx = np.argmax(pred)
                disease = class_names[idx]
                conf = pred[0][idx] * 100

                if "healthy" in disease.lower():
                    st.balloons()
                    st.success(f"**{disease}** – {conf:.1f}% confidence")
                else:
                    st.error(f"**{disease}** – {conf:.1f}% confidence")
                    st.warning("**Remedy:** Apply fungicide, remove infected leaves.")
            except Exception as e:
                st.error(f"Prediction failed: `{e}`")