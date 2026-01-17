import sqlite3
import pandas as pd
import os

# ---------------- CONFIG ----------------
DB_NAME = "user.db"

CSV_FILES = {
    "Customer": "Customer.csv",
    "Employee": "Employee.csv",
    "Invoice": "Invoice.csv",
    "InvoiceLine": "InvoiceLine.csv",
    "Track": "Track.csv",
    "Album": "Album.csv",
    "Artist": "Artist.csv",
    "Genre": "Genre.csv",
    "MediaType": "MediaType.csv",
    "Playlist": "Playlist.csv",
    "PlaylistTrack": "PlaylistTrack.csv",
}

# ---------------- CREATE DB ----------------
if os.path.exists(DB_NAME):
    os.remove(DB_NAME)

conn = sqlite3.connect(DB_NAME)

for table, csv_file in CSV_FILES.items():
    print(f"Loading {csv_file} → {table}")

    df = pd.read_csv(csv_file)

    # Write table
    df.to_sql(
        table,
        conn,
        if_exists="replace",
        index=False
    )

conn.close()
print("✅ user.db created successfully from CSV files")
