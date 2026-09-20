import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 🌌 Page setup
st.set_page_config(
    page_title="Weather Forecast Dashboard",
    page_icon="🌍",
    layout="wide"
)

# 🎨 Background Styling
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.55)),
                    url("https://images.unsplash.com/photo-1501973801540-537f08ccae7b");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }

    h1, h2, h3, h4, h5, h6, p, label {
        color: white !important;
    }

    .stDataFrame {
        background-color: rgba(255, 255, 255, 0.9);
        border-radius: 10px;
        padding: 10px;
    }

    div[data-testid="metric-container"] {
        background-color: rgba(255,255,255,0.15);
        border-radius: 12px;
        padding: 15px;
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True
)

sns.set_style("white")
sns.set_context("paper")

# 🌍 Title
st.title("🌍 Weather Forecast Dashboard")

# 📍 Place Input
place = st.text_input("Enter Place / City", "Kochi")

if place:
    try:
        # 🌐 Geocoding API (Place → lat/lon)
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={place}&count=1"
        geo_response = requests.get(geo_url)
        geo_data = geo_response.json()

        if "results" not in geo_data:
            st.error("❌ Place not found. Try another city.")
        else:
            location = geo_data["results"][0]
            lat = location["latitude"]
            lon = location["longitude"]
            country = location["country"]

            st.success(f"📍 Location: {location['name']}, {country}")

            # 🛰️ Weather API Call
            weather_url = (
                f"https://api.open-meteo.com/v1/forecast?"
                f"latitude={lat}&longitude={lon}"
                "&hourly=temperature_2m,relativehumidity_2m,precipitation"
                "&timezone=auto"
            )

            response = requests.get(weather_url)
            data = response.json()

            # 📊 DataFrame
            df = pd.DataFrame({
                "Time": pd.to_datetime(data['hourly']['time']),
                "Temperature (°C)": data['hourly']['temperature_2m'],
                "Humidity (%)": data['hourly']['relativehumidity_2m'],
                "Precipitation (mm)": data['hourly']['precipitation']
            })

            df_24 = df.head(24)

            # 📋 Forecast Table
            st.subheader("📋 Hourly Forecast (Next 24 Hours)")
            st.dataframe(df_24, use_container_width=True)

            # 📈 Charts Row
            c1, c2 = st.columns(2)

            with c1:
                st.subheader("📈 Temperature Trend")
                st.line_chart(df_24.set_index("Time")["Temperature (°C)"])

            with c2:
                st.subheader("🌧️ Precipitation")
                st.bar_chart(df_24.set_index("Time")["Precipitation (mm)"])

            # 🌡️ Smaller Matplotlib Graph
            st.subheader("🌡️ Temperature vs Humidity")

            fig, ax = plt.subplots(figsize=(6, 3))

            ax.plot(df_24["Time"], df_24["Temperature (°C)"], label="Temperature (°C)")
            ax.plot(df_24["Time"], df_24["Humidity (%)"], label="Humidity (%)")

            ax.set_xlabel("Time")
            ax.set_ylabel("Values")
            ax.legend()

            plt.xticks(rotation=45, fontsize=8)
            plt.yticks(fontsize=8)
            plt.tight_layout()

            st.pyplot(fig)
            st.caption("Comparison of temperature and humidity over the next 24 hours.")

            # 🌧️ Heatmap
            st.subheader("🌧️ Weather Correlation")

            corr = df_24.drop(columns="Time").corr()

            col1, col2, col3 = st.columns([1, 2, 1])

            with col2:
                fig, ax = plt.subplots(figsize=(4.5, 3))

                sns.heatmap(
                    corr,
                    annot=True,
                    fmt=".2f",
                    cmap="coolwarm",
                    linewidths=0.5,
                    square=True,
                    cbar_kws={"shrink": 0.8},
                    annot_kws={"size": 9}
                )

                plt.xticks(fontsize=9)
                plt.yticks(fontsize=9)
                plt.tight_layout()

                st.pyplot(fig)

            st.caption("Shows relationships between Temperature, Humidity, and Precipitation.")

            # 📊 Metrics
            st.subheader("📊 Key Insights")

            m1, m2, m3 = st.columns(3)
            m1.metric("Lowest Temp", f"{df_24['Temperature (°C)'].min():.1f} °C")
            m2.metric("Highest Temp", f"{df_24['Temperature (°C)'].max():.1f} °C")
            m3.metric("Avg Humidity", f"{df_24['Humidity (%)'].mean():.1f} %")

    except Exception as e:
        st.error(f"❌ Error: {e}")