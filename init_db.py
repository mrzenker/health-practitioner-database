import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = 'practitioner.db'

# Admin credentials
admin_username = "admin"
admin_password = "ABCD"

hashed_password = generate_password_hash(admin_password)

def init_db():
    """Initialize the database and create the practitioners table if it doesn't exist."""
    with sqlite3.connect(DATABASE) as connection: # opens a connection to the SQLite database ("with" ensures it closes after use)
        cursor = connection.cursor() # create a cursor object to execute SQL commands
        # create practitioner table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS practitioners (
                id INTEGER PRIMARY KEY NOT NULL,
                name TEXT NOT NULL,
                address TEXT NOT NULL,
                postal_code TEXT,
                city TEXT NOT NULL,
                country TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                website TEXT,
                longitude REAL,
                latitude REAL,
                qualifications TEXT,
                area_of_expertise TEXT
                )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT NOT NULL,
                postal_code TEXT,
                city TEXT NOT NULL,
                country TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                website TEXT,
                longitude REAL,
                latitude REAL,
                qualifications TEXT,
                area_of_expertise TEXT,
                submitted_by TEXT NOT NULL,
                submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT CHECK (status IN ('pending', 'approved', 'rejected')) DEFAULT 'pending'
            )
        ''')

        # create admin user table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin (
                id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                hash TEXT NOT NULL
                )
        ''')
        cursor.execute ('''
            INSERT INTO admin (username, hash)
            VALUES (?, ?)
        ''', (admin_username, hashed_password))
        connection.commit()


if __name__ == '__main__':
    init_db()
