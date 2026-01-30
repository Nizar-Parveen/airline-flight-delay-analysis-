# =========================================
# Airline Flight Delay Analysis
# =========================================

import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

# -----------------------------------------
# STEP 1: Load CSV file
# -----------------------------------------
df = pd.read_csv("flights_uncleaned.csv")

print("First 5 rows:")
print(df.head())

# -----------------------------------------
# STEP 2: DATA CLEANING & FORMAT CHANGE
# -----------------------------------------

# 1️⃣ Date format change (text → date)
df["FL_DATE"] = pd.to_datetime(df["FL_DATE"])

# 2️⃣ Text columns cleaning

df["AIRLINE"] = df["AIRLINE"].fillna("UNKNOWN").str.upper()
df["ORIGIN"] = df["ORIGIN"].fillna("UNKNOWN").str.upper()
df["DEST"] = df["DEST"].fillna("UNKNOWN").str.upper()

# 3️⃣ Cancelled column cleaning
# Empty value → 0
# datatype → integer
df["CANCELLED"] = df["CANCELLED"].fillna(0).astype(int)

# 4️⃣ Delay columns cleaning
delay_columns = [
    "DEP_DELAY",
    "ARR_DELAY",
    "WEATHER_DELAY",
    "AIRLINE_DELAY",
    "SECURITY_DELAY",
    "LATE_AIRCRAFT_DELAY"
]

for col in delay_columns:
    df[col] = df[col].fillna(0).astype(int)

# 5️⃣ Negative delay fix
# Minus delay = early flight → consider as 0
df["DEP_DELAY"] = df["DEP_DELAY"].apply(lambda x: 0 if x < 0 else x)
df["ARR_DELAY"] = df["ARR_DELAY"].apply(lambda x: 0 if x < 0 else x)

# 6️⃣ Cancelled flight delay fix
df.loc[df["CANCELLED"] == 1, ["DEP_DELAY", "ARR_DELAY"]] = 0

print("\nData cleaning completed")

# -----------------------------------------
# SAVE CLEANED DATA TO NEW CSV FILE
# -----------------------------------------
df.to_csv("flights_cleaned.csv", index=False)

print("Cleaned data saved as flights_cleaned.csv")


# -----------------------------------------
# STEP 3: Store data in SQL (SQLite)
# -----------------------------------------

conn = sqlite3.connect("flights.db")

df.to_sql("flights", conn, if_exists="replace", index=False)
print("Data stored in SQLite database")

# -----------------------------------------
# STEP 4: BASIC SQL ANALYSIS
# -----------------------------------------

# Total flights
print("\nTotal Flights:")
print(pd.read_sql("SELECT COUNT(*) FROM flights as", conn))

# Delayed flights
print("\nDelayed flights:")
print(pd.read_sql(
    "SELECT COUNT(*) FROM flights WHERE DEP_DELAY > 0",
    conn
))

# Cancelled flights
print("\nCancelled flights:")
print(pd.read_sql(
    "SELECT COUNT(*) FROM flights WHERE CANCELLED = 1",
    conn
))

# -----------------------------------------
# STEP 5: Delay cause analysis
# -----------------------------------------
print("\nDelay cause summary:")
print(pd.read_sql("""
SELECT
 SUM(WEATHER_DELAY) AS weather_delay,
 SUM(AIRLINE_DELAY) AS airline_delay,
 SUM(SECURITY_DELAY) AS security_delay,
 SUM(LATE_AIRCRAFT_DELAY) AS late_aircraft_delay
FROM flights
""", conn))

# -----------------------------------------
# STEP 6: Monthly performance summary
# -----------------------------------------
monthly = pd.read_sql("""
SELECT
 SUBSTR(FL_DATE,1,7) AS month,
 COUNT(*) AS total_flights,
 AVG(DEP_DELAY) AS avg_departure_delay
FROM flights
GROUP BY month
ORDER BY month
""", conn)

print("\nMonthly performance:")
print(monthly)

# -----------------------------------------
# STEP 7: Visualization
# -----------------------------------------
monthly.plot(x="month", y="avg_departure_delay")
plt.title("Average Departure Delay Per Month")
plt.xlabel("Month")
plt.ylabel("Delay (Minutes)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# -----------------------------------------
# STEP 8: Close database connection
# -----------------------------------------
conn.close()
print("\nProject executed successfully")
