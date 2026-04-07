# Jakarta Air Quality Dashboard

A beginner-friendly environmental data project built with Python, Streamlit, SQLite, and the Open-Meteo Air Quality API.

## Overview
This dashboard retrieves live air quality data for Jakarta and shows key pollution indicators such as PM2.5, PM10, nitrogen dioxide, ozone, carbon monoxide, and US AQI. It also allows records to be saved into SQLite, exported as CSV, and viewed in a simple PM2.5 trend chart.

## Features
- Fetches live Jakarta air quality data
- Displays PM2.5, PM10, NO₂, ozone, carbon monoxide, and US AQI
- Provides a simple air quality status label
- Saves historical records into SQLite
- Prevents duplicate time-period entries
- Exports saved data as CSV
- Visualises PM2.5 trend over time

## Tools and technologies
- Python
- Streamlit
- SQLite
- Pandas
- Requests
- Open-Meteo Air Quality API

## How to run locally
```bash
pip install -r requirements.txt
streamlit run app.py