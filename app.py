import streamlit as st
import requests
import sqlite3
import pandas as pd

st.set_page_config(page_title="Jakarta Air Quality Dashboard", layout="wide")

st.title("Jakarta Air Quality Dashboard")
st.write("This dashboard shows live air quality data for Jakarta.")

# Jakarta coordinates
latitude = -6.2
longitude = 106.8

# Database setup
conn = sqlite3.connect("air_quality.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS air_quality_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        time TEXT UNIQUE,
        pm25 REAL,
        pm10 REAL,
        no2 REAL,
        ozone REAL,
        carbon_monoxide REAL,
        us_aqi INTEGER
    )
""")
conn.commit()

url = (
    "https://air-quality-api.open-meteo.com/v1/air-quality"
    f"?latitude={latitude}&longitude={longitude}"
    "&current=pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,ozone,us_aqi"
    "&timezone=auto"
)

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()["current"]

    pm10 = data["pm10"]
    pm25 = data["pm2_5"]
    co = data["carbon_monoxide"]
    no2 = data["nitrogen_dioxide"]
    ozone = data["ozone"]
    us_aqi = data["us_aqi"]
    current_time = data["time"]

    st.subheader("Quick summary")
    top1, top2, top3 = st.columns(3)
    with top1:
        st.metric("PM2.5", pm25)
    with top2:
        st.metric("US AQI", us_aqi)
    with top3:
        if us_aqi <= 50:
            st.metric("Status", "GOOD")
        elif us_aqi <= 100:
            st.metric("Status", "MODERATE")
        elif us_aqi <= 150:
            st.metric("Status", "SENSITIVE")
        else:
            st.metric("Status", "UNHEALTHY")

    st.subheader("Current Jakarta air quality")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("PM2.5", pm25)
        st.metric("PM10", pm10)

    with col2:
        st.metric("NO₂", no2)
        st.metric("Ozone", ozone)

    with col3:
        st.metric("Carbon monoxide", co)
        st.metric("US AQI", us_aqi)

    st.write(f"**Time:** {current_time}")

    if us_aqi <= 50:
        st.success("Air quality is currently in the good range.")
    elif us_aqi <= 100:
        st.warning("Air quality is currently moderate.")
    elif us_aqi <= 150:
        st.warning("Air quality may be unhealthy for sensitive groups.")
    else:
        st.error("Air quality is currently unhealthy or worse.")

    st.subheader("Save data")

    if st.button("Save current data"):
        try:
            cursor.execute("""
                INSERT INTO air_quality_data (
                    time, pm25, pm10, no2, ozone, carbon_monoxide, us_aqi
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (current_time, pm25, pm10, no2, ozone, co, us_aqi))
            conn.commit()
            st.success("Data saved to SQLite database!")
        except sqlite3.IntegrityError:
            st.warning("This time period is already saved.")

    st.subheader("Saved records")

    df = pd.read_sql_query("SELECT * FROM air_quality_data ORDER BY id ASC", conn)
    st.dataframe(df, use_container_width=True)

    if not df.empty:
        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download saved data as CSV",
            data=csv,
            file_name="jakarta_air_quality_data.csv",
            mime="text/csv"
        )

        st.subheader("PM2.5 trend")
        chart_data = df[["time", "pm25"]].copy()
        chart_data["time"] = pd.to_datetime(chart_data["time"])
        chart_data["Time"] = chart_data["time"].dt.strftime("%H:%M")
        chart_data = chart_data.rename(columns={"pm25": "PM2.5"})
        st.line_chart(chart_data.set_index("Time")[["PM2.5"]], use_container_width=True)

except requests.exceptions.RequestException:
    st.error("Could not connect to the air quality API. Please try again later.")
except KeyError:
    st.error("The API returned data in an unexpected format.")

st.caption("Built with Python, Streamlit, SQLite, and the Open-Meteo Air Quality API.")

conn.close()