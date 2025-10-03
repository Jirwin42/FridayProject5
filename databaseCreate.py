import sqlite3
# Created by Gemmni

# --- Database Connection and Table Creation ---
# This script connects to (or creates) an SQLite database file named 'customers.db'.
# It then creates the 'Customer' table with the specified columns if it doesn't already exist.

try:
    # Connect to the SQLite database. If the file doesn't exist, it will be created.
    conn = sqlite3.connect('customers.db')
    cursor = conn.cursor()

    # SQL statement to create the Customer table.
    # Using "IF NOT EXISTS" prevents an error if the script is run multiple times.
    create_table_query = """
    CREATE TABLE IF NOT EXISTS Customer (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        Name TEXT NOT NULL,
        Birthday TEXT NOT NULL,
        Email TEXT NOT NULL,
        PhoneNumber TEXT,
        Address TEXT,
        PreferredContact TEXT NOT NULL
    );
    """

    # Execute the SQL statement
    cursor.execute(create_table_query)

    # Commit the changes to the database
    conn.commit()

    print("Database 'customers.db' and table 'Customer' created successfully.")

except sqlite3.Error as e:
    print(f"Database error: {e}")

finally:
    # Close the database connection
    if conn:
        conn.close()
        print("Database connection closed.")
