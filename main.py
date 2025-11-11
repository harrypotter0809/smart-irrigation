import streamlit as st
import requests
import pandas as pd
import random
import time
import plotly.express as px

# -------------------------------
# CONFIGURATION
# -------------------------------
API_KEY = "1fe1ac47121e0b87282c244c8f59c08b"

st.set_page_config(
    page_title="Smart Irrigation Dashboard",
    page_icon="💧",
    layout="wide"
)

# -------------------------------
# CUSTOM STYLING
# -------------------------------
st.markdown("""
    <style>
        .stApp {
            background: linear-gradient(135deg, #e8f5e9, #e0f7fa);
            color: #003300;
        }
        h1, h2, h3, h4 {
            color: #0077b6;
        }
        .css-1d391kg {
            background-color: transparent;
        }
        .block-container {
            padding-top: 2rem;
        }
    </style>
""", unsafe_allow_html=True)

# -------------------------------
# FUNCTIONS
# -------------------------------
def get_weather_data(api_key, lat, lon):
    url = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        st.error("⚠ Error fetching weather data. Please check your API key or coordinates.")
        return None


def parse_weather_data(weather_data):
    parsed = []
    for forecast in weather_data['list']:
        parsed.append({
            'datetime': forecast['dt_txt'],
            'temperature': forecast['main']['temp'],
            'humidity': forecast['main']['humidity'],
            'rain_3h': forecast.get('rain', {}).get('3h', 0),
            'precipitation_probability': forecast.get('pop', 0),
            'wind_speed': forecast['wind']['speed']
        })
    return parsed


def collect_moisture_data(fields):
    return {f"Field_{i+1}": random.uniform(0, 1) for i in range(fields)}


def efficient_water_allocation(moisture_data, weather_data, crop_water_requirement):
    irrigation_plan = {}
    current_weather = weather_data[0]

    rain = current_weather['rain_3h']
    temp = current_weather['temperature']
    humidity = current_weather['humidity']

    rain_factor = 1 - min(rain / 10, 1)
    temp_factor = 1 + (temp - 25) / 25
    humidity_factor = 1 - (humidity / 100)

    for field, moisture in moisture_data.items():
        irrigation_need = crop_water_requirement[field] * (1 - moisture)
        irrigation_need *= rain_factor * temp_factor * humidity_factor
        irrigation_plan[field] = irrigation_need

    total_water = 100
    total_need = sum(irrigation_plan.values())
    if total_need > total_water:
        scaling_factor = total_water / total_need
        irrigation_plan = {f: n * scaling_factor for f, n in irrigation_plan.items()}

    return irrigation_plan


# -------------------------------
# SIDEBAR
# -------------------------------
st.sidebar.title("🌿 Smart Irrigation System")
section = st.sidebar.radio(
    "Navigate to:",
    ["Overview", "Weather & Map", "Irrigation Plan", "Upload CSV"]
)

st.sidebar.info("Tip: Enter your coordinates below to simulate irrigation data 💧")

# -------------------------------
# MAIN DASHBOARD
# -------------------------------
st.title("💧 Smart Irrigation Management Dashboard")
st.markdown("An intelligent system for efficient water allocation using weather and soil moisture data.")

lat = st.text_input("Enter Latitude:", "16.5167")
lon = st.text_input("Enter Longitude:", "80.6167")

fields = 5
crop_water_requirement = {
    'Field_1': 1.0,
    'Field_2': 1.2,
    'Field_3': 0.9,
    'Field_4': 1.1,
    'Field_5': 0.8
}

# Button to generate irrigation plan
if st.button("🚀 Generate Irrigation Plan"):
    weather_data = get_weather_data(API_KEY, lat, lon)
    if weather_data:
        parsed_weather = parse_weather_data(weather_data)
        df_weather = pd.DataFrame(parsed_weather)
        moisture_data = collect_moisture_data(fields)
        irrigation_plan = efficient_water_allocation(moisture_data, parsed_weather, crop_water_requirement)
        df_plan = pd.DataFrame(list(irrigation_plan.items()), columns=["Field", "Water Allocation (units)"])

        # -------------------------------
        # SECTION 1: OVERVIEW
        # -------------------------------
        if section == "Overview":
            st.header("🌦 Weather Summary")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Average Temperature", f"{df_weather['temperature'].mean():.1f}°C")
            with col2:
                st.metric("Average Humidity", f"{df_weather['humidity'].mean():.1f}%")
            with col3:
                st.metric("Average Wind Speed", f"{df_weather['wind_speed'].mean():.1f} m/s")

            st.subheader("📊 Temperature & Humidity Trends")
            fig = px.line(df_weather, x="datetime", y=["temperature", "humidity"],
                          labels={"value": "Measurement", "datetime": "Time"},
                          title="Forecast for Next 5 Days")
            st.plotly_chart(fig, use_container_width=True)

        # -------------------------------
        # SECTION 2: WEATHER & MAP
        # -------------------------------
        if section == "Weather & Map":
            st.header("📍 Location Map")
            st.map(pd.DataFrame({'lat': [float(lat)], 'lon': [float(lon)]}))

            st.subheader("🌦 Latest Weather Forecast")
            st.dataframe(df_weather.head())

        # -------------------------------
        # SECTION 3: IRRIGATION PLAN
        # -------------------------------
        if section == "Irrigation Plan":
            st.header("🚜 Irrigation Distribution Plan")
            st.dataframe(df_plan)

            fig2 = px.bar(df_plan, x="Field", y="Water Allocation (units)",
                          title="Water Allocation per Field", color="Field")
            st.plotly_chart(fig2, use_container_width=True)

            st.subheader("💧 Irrigation Simulation")
            for field, water in irrigation_plan.items():
                st.write(f"Irrigating {field} 🌱")
                progress = st.progress(0)
                for i in range(100):
                    time.sleep(0.01)
                    progress.progress(i + 1)
                st.success(f"✅ {field} Irrigation Complete ({water:.2f} units)")
            st.balloons()

        # -------------------------------
        # SECTION 4: CSV UPLOAD
        # -------------------------------
        if section == "Upload CSV":
            uploaded_file = st.file_uploader("Upload your field data CSV file:", type=["csv"])
            if uploaded_file:
                uploaded_df = pd.read_csv(uploaded_file)
                st.success("CSV uploaded successfully!")
                st.dataframe(uploaded_df.head())
                st.bar_chart(uploaded_df)

st.markdown("---")
st.caption("🌱 Developed with ❤ using Streamlit, Python, and OpenWeather API.")
