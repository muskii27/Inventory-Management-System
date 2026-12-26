
import sqlite3


def connect_db():
    connection = sqlite3.connect("inventory.db")
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = connect_db()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_table()
    print("Inventory database created successfully!")
