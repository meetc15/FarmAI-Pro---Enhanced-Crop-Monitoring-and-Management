# weather/app.py  ← FINAL WITH API KEY (NO SECRETS, NO INPUT)
import streamlit as st
import requests
from datetime import datetime
import os
import json

st.set_page_config(page_title="Weather & AI Tips", page_icon="cloud")

# === HARD-CODED API KEY ===
API_KEY = ""  # ← YOUR KEY IS HERE
WEATHER_URL = "http://api.openweathermap.org/data/2.5/weather"

# === AI FARM TIPS ===
def get_farm_tip(temp, humidity, desc):
    temp_c = temp - 273.15
    if "rain" in desc.lower():
        return "Rain expected — delay fertilizer. Cover crops."
    elif temp_c > 30:
        return "Hot weather — irrigate 2x daily. Avoid urea."
    elif temp_c < 15:
        return "Cold — protect young plants. Use DAP."
    elif humidity > 80:
        return "High humidity — watch for fungal disease!"
    else:
        return "Perfect weather — apply Urea for best growth!"

# === CACHED WEATHER FETCH (OFFLINE SUPPORT) ===
@st.cache_data(ttl=600)  # Cache for 10 minutes
def fetch_weather(city):
    params = {"q": city, "appid": API_KEY}
    response = requests.get(WEATHER_URL, params=params, timeout=10)
    if response.status_code != 200:
        raise ValueError("City not found or API error")
    return response.json()

# === UI ===
st.title("Live Weather + AI Farm Tips")
st.write("Enter city → Get **real-time weather** + **AI advice**")

city = st.text_input("City Name", "Delhi")

if st.button("Get Weather"):
    with st.spinner("Fetching live data..."):
        try:
            data = fetch_weather(city)

            temp = data["main"]["temp"]
            humidity = data["main"]["humidity"]
            desc = data["weather"][0]["description"]
            icon = data["weather"][0]["icon"]

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Temperature", f"{temp-273.15:.1f}°C")
                st.metric("Humidity", f"{humidity}%")
            with col2:
                st.write(f"**Condition:** {desc.title()}")
                st.image(f"http://openweathermap.org/img/wn/{icon}@2x.png", width=80)

            tip = get_farm_tip(temp, humidity, desc)
            st.success(f"**AI Farm Tip:** {tip}")

            # Save cache for offline use
            cache_file = "weather_cache.json"
            with open(cache_file, "w") as f:
                json.dump({**data, "city": city, "timestamp": datetime.now().isoformat()}, f)
            st.info("Weather cached for offline use.")

        except Exception as e:
            st.error(f"Error: {e}")
            # Try offline cache
            if os.path.exists("weather_cache.json"):
                try:
                    with open("weather_cache.json") as f:
                        cached = json.load(f)
                    if cached.get("city", "").lower() == city.lower():
                        st.warning("Using **cached** data (offline mode)")
                        temp = cached["main"]["temp"]
                        humidity = cached["main"]["humidity"]
                        desc = cached["weather"][0]["description"]
                        st.metric("Temperature", f"{temp-273.15:.1f}°C")
                        st.metric("Humidity", f"{humidity}%")
                        st.write(f"**Condition:** {desc.title()}")
                        tip = get_farm_tip(temp, humidity, desc)
                        st.success(f"**AI Farm Tip:** {tip}")
                except:
                    st.error("No valid cache found.")