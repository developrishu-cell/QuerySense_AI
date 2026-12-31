
import csv
import mysql.connector

CSV_PATH = r"C:\Users\devel\OneDrive\Desktop\Data Science and ML\Projects\QuerySense_AI\data\data.csv"

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="9811451523",
    database="querysense_ai"
)

cursor = conn.cursor()

# Read CSV
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    if "text" not in reader.fieldnames:
        raise ValueError("CSV must contain a 'text' column")

    query = """
        INSERT INTO complaints (message)
        VALUES (%s)
    """

    batch = []
    total = 0

    for row in reader:
        batch.append((row["text"],))

        if len(batch) == 500:
            cursor.executemany(query, batch)
            conn.commit()
            total += len(batch)
            print(f"Inserted: {total}")
            batch.clear()

    if batch:
        cursor.executemany(query, batch)
        conn.commit()
        total += len(batch)

print(f"\nImport successful! Total inserted: {total}")

cursor.close()
conn.close()
