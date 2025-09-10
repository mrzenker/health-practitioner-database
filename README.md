## TCM Practitioner Index

### Video Demo:  <https://youtu.be/sU3PQKh2810)>

### Project Overview:
The TCM Practitioner Index is a web-based platform designed to connect users with trusted Traditional Chinese Medicine (TCM) practitioners around the world. Users can search for practitioners by name, city, or country, view detailed profiles with location maps, and submit new practitioners to be included in the register. An admin dashboard enables administrators to review submissions, approve them into the main practitioner database, or reject them. The app is built with Flask as webframework, SQLite for database management, Mapbox API for geocoding and interactive maps. Additional features include Flask-Session for secure session handling, user authentication for administrators, a "Contact Us" page, and caching prevention for seamless updates.

### Background
I've had a personal chronic health struggle for over 20 years where no doctor or practitioner could help. Until I found Dr Jeff Lan here in Cape Town. His techniques and approach worked and made a huge difference in my life. I'm currently managing a Team of over 50 employees worldwide and am also otherwise well connected globally. I encounter people with chronical illness quite frequently and when I share my story they would always like a referal in their area. I then contact Dr Jeff Lan and ask for recommendations. He shares recommendations of practitioners he has worked with or asks one of his patients or students in that part of the world if they have any recommendations. This ensures that only practitioners recommended by Dr Lan himself or by one of his students / patients who have experienced his powerful work are being recommended. In an effort to streamline this, I've built this app, so people can submit the practitioner to the register and people in need can just search the register.


### Project Files
#### init_db.py
This file contains a script initialising my sqlite file with its various tables. Since I included an admin table with preset username and password, I felt it much easier to initialise it separately. I'm still debating if I will deploy this app. If I do, I will need to protect the username and password with the help of an environmental variable in .env. Here I also practiced to create a connection to the database and creating a cursor object to access the colums and rows without the help of CS50 libraries.

#### practitioner.db
This is the database holding the three tables needed for my app:
1. The admin table to get the admin logged in, to approve and reject submissions.
2. The submissions table, storing submissions by users, displaying on the admin dashboard in status = pending.
3. The practitioner table, storing all admin approved practitioners, making up the publicly searchable register on the web app.

#### app.py
app.py is the backend of this flask application. It uses a total of **10 routes** to facilitate the various functions of this web app.

@app.after_request: Results aren't cached to ensure updates show seemlessly for users.

@app.route("/"): This route simply renders the index or landing page.

@app.route("/admin", methods=["GET", "POST"]): This route ensures users are logged in, to access the admin page. It holds the logic for displaying the submissions on the admin dashboard and also approving or rejecting a submission. Upon entering all pending submissions are displayed. If the admin clicks "approve" a connection to the database is established and the pertaining row in the submissions table is copied to the practitioner table and then deleted from the submissions table. If admin clicks "reject" the entry is simply deleted from the submissions table. I was considering not deleting the submissions after approval or rejection but rather keep them as record and simply change their status to "approved" "rejected". It seems the cleaner design. But to keep the database "light", I decided to simply delete the submissions in this app. I also considered to seperate the logic of displaying the dashboard and approval and rejection into different routes, but in the end it made more sense to keep it together as it wasn't that messy or complex.

@app.route("/all", methods=["GET"]): This route displays the complte contents of the practitioner table on the website, i.e. all practitioners on the website are shown and users can simply scroll through.

@app.route("/contact", methods=["GET", "POST"]): Rendering the Contact Us page. Contact details of the person running the app are provided for any questions, comments or concerns.

@app.route("/login", methods=["GET", "POST"]): creates a safe login for admins. I've used the finance login as a model. At first any previous sessions are cleared and after loging in, the app keep track of the session id. Not sure if me rendering the page with an error each time there is an error is the best design. It was the best that I could come up with and it's working.

@app.route("/logout"): Session is simply cleared and user is redirected to index.

@app.route("/profile/<int:id>", methods=["GET"]): The profile route, allows the user to navigate from the search result for a practitioner to the profile. Most prominently the profile includes a map with the exact location for the practitioner. This route had several challenges and I used lots of Google, ChatGPT, Youtube and the Mapbox documentation to help. Firstly i needed the ID of the practitioner table to dynamically be inserted into the route, so the page navigates to the profile for the selected practitioner. Inserting <int:id> into the URL was the way to solve this.
Further the Mapbox token needed to be fed to the HTML template. In order to do so safely I had to create a environmental variable, load the variable with configure(), and then send it to the template using os.getenv('MAPBOX_ACCESS_TOKEN'),

@app.route("/search", methods=["GET"]): This route governs the search logic of the app. While initially it seemed straight forward, my multifield search, whereby name, city, country should be considered at the same time created some challenges. Any search would retrieve all entries of the website. With Google and ChatGPT I figured out that an empty search value in any fields that where submitted together with the completed field would cause this. So with the help of ChatGPT I built a dynamic search, whereby the database query and the search result would dynamically be built up for additional search term.

@app.route("/submit", methods=["GET", "POST"]): This route governs submissions to the webapp. Error checking is in place making sure all fields are submitted. The information is then added to the submissions table in the practitioner.db with Status pending. A message is displayed showing that the submission was sent successfully and is pending review. If there are issues an error message is shown. The challenging part here was to use geocoding with Mapbox. I needed to have the address converted into coordinates, which can be done using the Mapbox API. With the help of ChatGPT and Mapbox documentation I was able to write a clean code of getting the job done. Again, the environmental variable was of essence to hide the token.

#### HTML Templates:
Almost each of these routes goes together with an HTML template rendering the information using HTML, CSS and Bootstrap. There is no extra HTML template for "logout", it simply gets directed to the index.

The layout.html defines the overall layout which is inserted in all other templates using Jinja.

The profile.html has some additional link and script tags to accommodate Mapbox.

#### styles.css
I had lots of issues displaying information exactly where I wanted to, on a website. So I went really deep into the boostrap documentation understanding rows and columns and different flex containers, and some CSS reading as well as ChatGPT were used to assist as well. I didnt find ChatGPT very useful for this.

I use the bootstrap framework to do the heavy lifting in terms of the layout, supported by some more localised CSS using mostly classes.

To make the search results and profile more visually pleasing I included icons from the font-awesome library which where refrenced with classes in the HTML.


