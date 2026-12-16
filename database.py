
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


# Database file will be created in the project folder
DB_PATH = Path(__file__).resolve().parent / "citytwin.db"


# 1. Create database and table
def initialize_database():

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interventions (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                intervention_type TEXT NOT NULL
                CHECK (
                    intervention_type IN (
                        'Tree Plantation',
                        'Cool Roofs',
                        'Shaded Corridor'
                    )
                ),

                latitude REAL NOT NULL,
                longitude REAL NOT NULL,

                end_latitude REAL,
                end_longitude REAL,

                created_at TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


# 2. Validate geographical coordinates
def validate_coordinates(latitude, longitude):

    latitude = float(latitude)
    longitude = float(longitude)

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")

    return latitude, longitude


# 3. Add an intervention location
def add_intervention(
    intervention_type,
    latitude,
    longitude,
    end_latitude=None,
    end_longitude=None
):

    valid_types = [
        "Tree Plantation",
        "Cool Roofs",
        "Shaded Corridor"
    ]

    if intervention_type not in valid_types:
        raise ValueError("Invalid intervention type")

    latitude, longitude = validate_coordinates(
        latitude, longitude
    )

    # Corridors require two locations
    if intervention_type == "Shaded Corridor":

        if end_latitude is None or end_longitude is None:
            raise ValueError("Corridor requires start and end coordinates")

        end_latitude, end_longitude = validate_coordinates(
            end_latitude, end_longitude
        )

    else:
        end_latitude = None
        end_longitude = None

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO interventions (
                intervention_type,
                latitude,
                longitude,
                end_latitude,
                end_longitude,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            intervention_type,
            latitude,
            longitude,
            end_latitude,
            end_longitude,
            datetime.now(timezone.utc).isoformat()
        ))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# 4. Retrieve saved intervention locations
def get_interventions(intervention_type=None):

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        if intervention_type:

            cursor.execute("""
                SELECT * FROM interventions
                WHERE intervention_type = ?
                ORDER BY id
            """, (intervention_type,))

        else:

            cursor.execute("""
                SELECT * FROM interventions
                ORDER BY id
            """)

        records = cursor.fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()


# 5. Delete an intervention location
def delete_intervention(intervention_id):

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM interventions
            WHERE id = ?
        """, (intervention_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# 6. Test database initialization
if __name__ == "__main__":

    initialize_database()

    print("================================")
    print("CITYTWIN DATABASE")
    print("================================")

    print("Database created successfully!")
    print("Database location:", DB_PATH)

    records = get_interventions()

    print("Existing intervention records:", len(records))

