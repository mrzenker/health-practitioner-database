import sqlite3
import requests
import os

from flask import Flask, redirect, render_template, request, session, flash
from flask_session import Session
from dotenv import load_dotenv
from werkzeug.security import check_password_hash

# Configure application
app = Flask(__name__)

# Disable template caching
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Configure session to use filesystem
app.config["SESSION_TYPE"] = "filesystem"  # Server-side session storage
app.config["SESSION_PERMANENT"] = False   # Sessions expire when the browser closes
app.config["SECRET_KEY"] = "your-secret-key"  # Required for signing session cookies

# Initialize Flask-Session
Session(app)

# Configure database connection
DATABASE = 'practitioner.db'

# Set up mapbox
def configure():
    load_dotenv()

# Prevent caching of responses
@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
def index():
    """Render Landing Page"""
    return render_template("index.html")


@app.route("/admin", methods=["GET", "POST"])
def admin():
    """Render Admin Dashboard Page"""
    # Used ChatGPT to assist me fit dashboard display + approval and rejection functionality into one route. Specifically using the action + submission_id values in HTML to be able to create related variables in app.py

    # Check if user is logged in
    if not session.get("user_id"):
        return redirect("/login")

    error = None

    if request.method == "POST":
        # Variables for input from HTML form
        action = request.form.get("action")
        submission_id = request.form.get("submission_id")

        try:
            with sqlite3.connect(DATABASE) as connection:
                connection.row_factory = sqlite3.Row
                cursor = connection.cursor()

                # If admin clicks approve copy to practitioners and delete from submissions
                if action == "approve":
                    cursor.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,))
                    submission = cursor.fetchone()

                    if submission:
                        query = '''
                            INSERT INTO practitioners (name, address, postal_code, city, country, phone, email, website, longitude, latitude, qualifications, area_of_expertise)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        '''
                        data = submission['name'], submission['address'], submission['postal_code'], submission['city'], submission['country'], submission['phone'], submission['email'], submission['website'], submission['longitude'], submission['latitude'], submission['qualifications'], submission ['area_of_expertise']
                        cursor.execute(query, data)

                        cursor.execute("DELETE FROM submissions WHERE id = ?", (submission_id,))
                        connection.commit()
                    else:
                        error = "Submission not found."

                # Else if rejected it is deleted
                elif action == "reject":
                    cursor.execute("DELETE FROM submissions WHERE id = ?", (submission_id,))
                    connection.commit()

        except sqlite3.Error as db_error:
            error = f"Database error: {db_error}."


    # Fetch pending submissions to display on the admin dashboard
    try:
        with sqlite3.connect(DATABASE) as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()
            query = '''
                SELECT * FROM submissions WHERE status = "pending";
            '''
            cursor.execute(query)
            submissions = cursor.fetchall()

    except sqlite3.Error as db_error:
        error = f"Database error: {db_error}."

    return render_template("admin.html", submissions=submissions, error=error)


@app.route("/all", methods=["GET"])
def all():
    """Render page showing all practitioners on file"""
    error = None
    practitioners = None

    # Connect to database to read all entries
    try:
        with sqlite3.connect(DATABASE) as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()
            query = '''
                SELECT * FROM practitioners ORDER BY NAME ASC
            '''
            cursor.execute(query)
            practitioners = cursor.fetchall()

    except sqlite3.Error as db_error:
        error = f"Database error: {db_error}."

    return render_template("all.html", error=error, practitioners=practitioners)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    """Render Contact us"""
    return render_template("contact.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log admin in"""
    # Forget any user_id
    session.clear()

    # Set variable
    username = request.form.get("username")
    password = request.form.get("password")

    if request.method == "POST":
        # Ensure username was submitted
        if not username:
            return render_template("login.html", error="Must provide admin name.", status=403)

        # Ensure password was submitted
        elif not password:
            return render_template("login.html", error="Must provide admin password.", status=403)

        # Query database for username
        with sqlite3.connect(DATABASE) as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()
            query = '''
                SELECT * FROM admin WHERE username = ?
            '''
            cursor.execute(query, (username,))
            rows = cursor.fetchone()

        # Ensure username exists and password is correct
        if rows is None:
            return render_template("login.html", error="invalid username and/or password", status=403)

        if not check_password_hash(rows["hash"], password):
            return render_template("login.html", error="invalid username and/or password", status=403)

        # Remember which user has logged in
        session["user_id"] = rows["id"]

        # Direct admin to verification page
        return redirect("/admin")

    # User reached route via GET (as by clicking a link or via redirect)
    return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to index
    return redirect("/")


@app.route("/profile/<int:id>", methods=["GET"]) # Insert practitioner id dynamically into route, used ChatGPT to come up with this
def profile(id):
    """Render specific practitioner's profile"""
    # Environmental variables are loaded
    configure()
    # Initiate variables
    error = None
    practitioner = None

    try:
        # Query database for selected practitoner for profile
        with sqlite3.connect(DATABASE) as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()
            query = '''
                SELECT * FROM practitioners
                WHERE id = ?
            '''
            cursor.execute(query, (id,))
            practitioner = cursor.fetchone()

    except sqlite3.Error as db_error:
        error = f"Database error: {db_error}."

    return render_template("profile.html", error=error, practitioner = practitioner, mapbox_token=os.getenv('MAPBOX_ACCESS_TOKEN')) # send mapbox rokwn to template so it can render map, ChatGPT, Youtube, Reddit assisted with building the environmental variable and embedding it here.


@app.route("/search", methods=["GET"])
def search():
    """Render search form and search results"""

    # Initialize variables with default values
    error = None
    practitioners = []

    if request.args:
        # Access the search query
        name = request.args.get("name", "").strip()
        city = request.args.get("city", "").strip()
        country = request.args.get("country", "").strip()

        # Check if the search query is empty
        if not (name or city or country):
            return render_template("search.html", error="Please enter a search term.")

        # Build a dynamic search result
        # Set a baseline query
        query = "SELECT * FROM practitioners WHERE 1=1"
        search_result = []

        # If available build the query and add results dynamically
        # ChatGPT assisted me building below logic
        if name:
            query += " AND name LIKE ?"
            search_result.append(f"%{name}%")
        if city:
            query += " AND city LIKE ?"
            search_result.append(f"%{city}%")
        if country:
            query += " AND country LIKE ?"
            search_result.append(f"%{country}%")

        # Order results by alphabet
        query += " ORDER BY NAME ASC"

        # Connect to the database and close it after use
        try:
            with sqlite3.connect(DATABASE) as connection:
                connection.row_factory = sqlite3.Row
                cursor = connection.cursor()
                cursor.execute(query, search_result)
                practitioners = cursor.fetchall()

                # Check if any results were found
                if not practitioners:
                    error = "No results found."

        except sqlite3.Error as db_error:
            error = f"Database error: {db_error}."

    return render_template("search.html", error = error, practitioners=practitioners)


@app.route("/submit", methods=["GET", "POST"])
def submit():
    """Show submission form and add practitioners to the database"""
    if request.method == "POST":
        # Set up mapbox
        configure()

        # Access form data
        name = request.form.get("name", "").strip()
        address = request.form.get("address", "").strip()
        city = request.form.get("city", "").strip()
        country = request.form.get("country", "").strip()
        postal_code = request.form.get("postal_code", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        website = request.form.get("website", "").strip()
        qualifications = request.form.get("qualifications", "").strip()
        area_of_expertise = request.form.get("area_of_expertise", "").strip()
        submitted_by = request.form.get("submitted_by", "").strip()

        # Ensure form is not empty
        if not (name and address and city and country and phone and submitted_by):
            return render_template("submit.html", error="All fields are required")

        # Set variable for complete address
        full_address = f"{address}, {postal_code}, {city}, {country}"

        # Build Mapbox geocoding query to convert address to coordinates - including referencing the token from .env file
        # Mapbox documentation and ChatGPT assisted the below design
        geocode_url = "https://api.mapbox.com/search/geocode/v6/forward"
        params = {
                "q": full_address,
                "access_token": os.getenv('MAPBOX_ACCESS_TOKEN'),
        }

        response = requests.get(geocode_url, params=params)
        data = response.json()
        longitude = data["features"][0]["geometry"]["coordinates"][0]
        latitude = data["features"][0]["geometry"]["coordinates"][1]

        # connect to the database and close it after use
        with sqlite3.connect(DATABASE) as connection:
            cursor = connection.cursor()

            query = '''
                INSERT INTO submissions (name, address, city, country, postal_code, phone, email, website, longitude, latitude, qualifications, area_of_expertise, submitted_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''

            # explicitly constructing the tuple
            values = (name, address, city, country, postal_code, phone, email, website, longitude, latitude, qualifications, area_of_expertise, submitted_by)

            # submit
            try:
                cursor.execute(query, values)
                connection.commit()
                return render_template("submit.html", success="Your submission was successful! It is now under review!")

            except sqlite3.Error as e:
                return render_template("submit.html", error=f"Database error: {str(e)}")

    # If request is GET, render form
    return render_template("submit.html")

