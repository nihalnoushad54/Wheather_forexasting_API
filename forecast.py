import streamlit as st
import requests
from datetime import datetime

st.title("🌍 Weather Forecast by Coordinates")

# 📍 User inputs
latitude = st.text_input("Enter Latitude (e.g., 9.978)")
longitude = st.text_input("Enter Longitude (e.g., 76.299)")

# Fetch and display only if inputs are valid
if latitude and longitude:
    try:
        lat = float(latitude)
        lon = float(longitude)

        # 🛰️ Open-Metreo API call
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m&timezone=auto"
        response = requests.get(url)
        data = response.json()

        # Extract and display hourly temperature
        st.subheader("📋 Hourly Temperature Forecast (Next 24 Hours)")
        times = data['hourly']['time']
        temps = data['hourly']['temperature_2m']

        for i in range(24):
            time_str = datetime.fromisoformat(times[i]).strftime("%d %b %Y, %I:%M %p")
            temp = temps[i]
            st.write(f"🕒 {time_str} → 🌡️ {temp} °C")

    except ValueError:
        st.error("Please enter valid numeric values for latitude and longitude.")
    except Exception as e:
        st.error(f"Error fetching data: {e}")