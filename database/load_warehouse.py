
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from getpass import getpass

# ------------------------------------------------
# 1. DATABASE CONNECTION
# ------------------------------------------------

print("Connecting to PostgreSQL...")

password = getpass("Enter your PostgreSQL password: ")

conn = psycopg2.connect(
    host="localhost",
    database="EV_Charging_DW",
    user="postgres",
    password=password,
    port="5432"
)

cur = conn.cursor()
print("Database connected successfully!")

# ------------------------------------------------
# 2. LOAD CLEANED DATASET
# ------------------------------------------------

df = pd.read_csv(
    "ev_charging_cleaned.csv",
    dtype={"UserID": str, "ChargerID": str}
)

df["StartDatetime"] = pd.to_datetime(df["StartDatetime"])

df["Duration"] = pd.to_numeric(df["Duration"])
df["Demand"] = pd.to_numeric(df["Demand"])

df = df.dropna(
    subset=[
        "UserID", "ChargerID", "Location",
        "StartDatetime", "Duration", "Demand"
    ]
)

print("Dataset loaded:", len(df), "records")

# ------------------------------------------------
# 3. CLEAR EXISTING WAREHOUSE DATA
# ------------------------------------------------
# This makes the script safe to run again.
# It clears existing records in these six tables.

cur.execute("""
TRUNCATE TABLE
    fact_charging_session,
    dim_date,
    dim_time,
    dim_charger,
    dim_location,
    dim_user
RESTART IDENTITY CASCADE;
""")

# ------------------------------------------------
# 4. POPULATE DATE DIMENSION
# ------------------------------------------------

dates = sorted(df["StartDatetime"].dt.date.unique())

date_rows = []

for d in dates:
    date_rows.append((
        int(d.strftime("%Y%m%d")),
        d,
        d.day,
        d.month,
        d.strftime("%B"),
        (d.month - 1) // 3 + 1,
        d.year,
        d.strftime("%A"),
        d.weekday() >= 5
    ))

cur.executemany("""
INSERT INTO dim_date
(date_key, full_date, day, month, month_name,
 quarter, year, day_of_week, is_weekend)
VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
""", date_rows)

print("Date dimension loaded:", len(date_rows))

# ------------------------------------------------
# 5. POPULATE TIME DIMENSION
# ------------------------------------------------

time_rows = []

for hour in range(24):
    if 5 <= hour < 12:
        period = "Morning"
    elif 12 <= hour < 17:
        period = "Afternoon"
    elif 17 <= hour < 21:
        period = "Evening"
    else:
        period = "Night"

    time_rows.append((hour, hour, period))

cur.executemany("""
INSERT INTO dim_time (time_key, hour, time_period)
VALUES (%s, %s, %s)
""", time_rows)

print("Time dimension loaded: 24 records")

# ------------------------------------------------
# 6. POPULATE CHARGER DIMENSION
# ------------------------------------------------

charger_df = (
    df[["ChargerID", "ChargerCompany", "ChargerType"]]
    .drop_duplicates(subset=["ChargerID"])
)

charger_rows = [
    (
        str(row.ChargerID),
        str(row.ChargerCompany),
        str(row.ChargerType)
    )
    for row in charger_df.itertuples(index=False)
]

cur.executemany("""
INSERT INTO dim_charger
(charger_id, charger_company, charger_type)
VALUES (%s, %s, %s)
""", charger_rows)

cur.execute("SELECT charger_key, charger_id FROM dim_charger")
charger_map = {charger_id: key for key, charger_id in cur.fetchall()}

print("Charger dimension loaded:", len(charger_rows))

# ------------------------------------------------
# 7. POPULATE LOCATION DIMENSION
# ------------------------------------------------

locations = sorted(df["Location"].astype(str).unique())

cur.executemany("""
INSERT INTO dim_location (location_name)
VALUES (%s)
""", [(location,) for location in locations])

cur.execute("""
SELECT location_key, location_name FROM dim_location
""")

location_map = {
    name: key for key, name in cur.fetchall()
}

print("Location dimension loaded:", len(locations))

# ------------------------------------------------
# 8. POPULATE USER DIMENSION
# ------------------------------------------------

users = sorted(df["UserID"].astype(str).unique())

cur.executemany("""
INSERT INTO dim_user (user_id)
VALUES (%s)
""", [(user,) for user in users])

cur.execute("SELECT user_key, user_id FROM dim_user")

user_map = {user_id: key for key, user_id in cur.fetchall()}

print("User dimension loaded:", len(users))

# ------------------------------------------------
# 9. POPULATE FACT TABLE
# ------------------------------------------------

fact_rows = []

for row in df.itertuples(index=False):

    start = row.StartDatetime

    date_key = int(start.strftime("%Y%m%d"))
    time_key = start.hour

    fact_rows.append((
        date_key,
        time_key,
        charger_map[str(row.ChargerID)],
        location_map[str(row.Location)],
        user_map[str(row.UserID)],
        float(row.Duration),
        float(row.Demand)
    ))

execute_values(
    cur,
    """
    INSERT INTO fact_charging_session
    (date_key, time_key, charger_key, location_key,
     user_key, duration, demand)
    VALUES %s
    """,
    fact_rows,
    page_size=1000
)

print("Fact table loaded:", len(fact_rows))

# ------------------------------------------------
# 10. COMMIT AND VERIFY
# ------------------------------------------------

conn.commit()

print("\nWAREHOUSE LOADING COMPLETED!")

tables = [
    "dim_date",
    "dim_time",
    "dim_charger",
    "dim_location",
    "dim_user",
    "fact_charging_session"
]

for table in tables:
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    count = cur.fetchone()[0]
    print(f"{table}: {count} records")

cur.close()
conn.close()

print("\nPostgreSQL connection closed.")
