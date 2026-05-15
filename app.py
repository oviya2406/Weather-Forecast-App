import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Weather Forecast App", page_icon="🌦️")

st.title("Weather Forecast App")
st.write("Get current weather and 7-day forecast for any city.")

city = st.text_input("Enter city name", "Chennai")

def get_coordinates(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(url, params=params)
    data = response.json()

    if "results" not in data:
        return None

    location = data["results"][0]

    return {
        "name": location["name"],
        "country": location.get("country", ""),
        "latitude": location["latitude"],
        "longitude": location["longitude"]
    }

def get_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "auto"
    }

    response = requests.get(url, params=params)
    return response.json()

if st.button("Get Weather"):
    location = get_coordinates(city)

    if location is None:
        st.error("City not found. Please enter a valid city name.")
    else:
        weather = get_weather(location["latitude"], location["longitude"])

        st.subheader(f"Weather in {location['name']}, {location['country']}")

        current = weather["current"]

        col1, col2, col3 = st.columns(3)

        col1.metric("Temperature", f"{current['temperature_2m']} °C")
        col2.metric("Humidity", f"{current['relative_humidity_2m']} %")
        col3.metric("Wind Speed", f"{current['wind_speed_10m']} km/h")

        st.subheader("7-Day Forecast")

        daily = weather["daily"]

        forecast_data = pd.DataFrame({
            "Date": daily["time"],
            "Max Temp (°C)": daily["temperature_2m_max"],
            "Min Temp (°C)": daily["temperature_2m_min"],
            "Rainfall (mm)": daily["precipitation_sum"]
        })

        st.dataframe(forecast_data)

        st.subheader("Temperature Chart")
        st.line_chart(
            forecast_data.set_index("Date")[["Max Temp (°C)", "Min Temp (°C)"]]
        )