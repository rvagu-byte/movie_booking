  CineMax — Movie Ticket Booking System
  ================================================================


ABOUT
-----
CineMax is a full-stack movie ticket booking web application
built with Python and Flask. Users can browse movies, pick a
showtime, select seats on an interactive seat map, and confirm
bookings. An admin panel lets you manage movies and showtimes.

Movie data is loaded from the TMDB 5000 Movies dataset (Kaggle).
No API keys or paid services required.


TECH STACK
----------
  Backend     : Python + Flask
  Database    : SQLite (via Flask-SQLAlchemy)
  Auth        : Flask-Login + Werkzeug (bcrypt)
  Frontend    : Jinja2 templates + Tailwind CSS (CDN)
  Dataset     : tmdb_5000_movies.csv (Kaggle)


PROJECT STRUCTURE
-----------------
  movie_booking/
  ├── app.py                  Flask app factory
  ├── extensions.py           db and login_manager (fixes circular import)
  ├── models.py               5 database models
  ├── seed_data.py            Loads TMDB CSV into database (run once)
  ├── requirements.txt        Python dependencies
  ├── tmdb_5000_movies.csv    Kaggle dataset
  ├── routes/
  │   ├── auth.py             Login, Register, Logout
  │   ├── movies.py           Homepage, Search, Movie Detail
  │   ├── booking.py          Seat Map, Book, Cancel, /api/seats
  │   └── admin.py            Dashboard, Movies, Showtimes
  └── templates/
      ├── base.html           Master layout
      ├── home.html           Movie grid with search + genre filter
      ├── movie.html          Movie detail + showtimes
      ├── seats.html          Interactive seat map
      ├── confirmation.html   Booking confirmed + reference code
      ├── my_bookings.html    User booking history
      ├── login.html
      ├── register.html
      └── admin/
          ├── dashboard.html
          ├── movies.html
          ├── add_movie.html
          ├── showtimes.html
          └── add_showtime.html


HOW TO RUN
----------

Step 1 — Open CMD and navigate to project folder:

    cd "C:\Users\ROHITH\desktop bin\software enginnering\cinemax_movie_booking\movie_booking"

Step 2 — Install dependencies (first time only):

    pip install flask flask-sqlalchemy flask-login werkzeug

Step 3 — Delete old database if it exists (first time only):

    del cinemax.db

Step 4 — Seed the database (first time only):

    python seed_data.py

    You should see:
      Tables created.
      Users created.
      50 movies imported.
      210 showtimes created.
      Done!

Step 5 — Start the server:

    python app.py

Step 6 — Open your browser and go to:

    http://localhost:5000


EVERY TIME AFTER THAT
---------------------
Only two commands needed:

    cd "C:\Users\ROHITH\desktop bin\software enginnering\cinemax_movie_booking\movie_booking"
    python app.py


LOGIN CREDENTIALS
-----------------
  Admin
    Email    : admin@cinemax.com
    Password : admin123
    Access   : Full access including Admin Panel

  User
    Email    : user@cinemax.com
    Password : user123
    Access   : Browse, book, view and cancel bookings


FEATURES
--------
  - Browse 50 real movies from TMDB dataset
  - Search movies by title
  - Filter movies by genre
  - Interactive seat map (Rows A-J, 10 seats each = 100 seats)
  - Seat map auto-refreshes every 15 seconds
  - Max 10 seats per booking
  - Unique booking reference code (CX + 8 chars)
  - Cancel booking and seats are freed automatically
  - Admin dashboard with total movies, bookings, users, revenue
  - Add movies and showtimes from admin panel
  - Prevent double-booking (server-side validation)
  - Seat availability API response under 5 seconds


CINEMA SETUP
------------
  Screen     : 1
  Rows       : A to J (10 rows)
  Seats      : 10 per row
  Total      : 100 seats per showtime
  Price      : Rs. 200 per seat (flat)


MOVIE POSTERS
-------------
  Posters load from TMDB public image CDN (free, no API key needed).
  Requires internet connection in the browser.
  If a poster fails to load, a styled gradient card is shown
  with the movie title and genre automatically.


DATABASE TABLES
---------------
  users     - id, name, email, password_hash, is_admin
  movies    - id, title, genre, overview, release_year,
              runtime, rating, language, poster_url, is_active
  showtimes - id, movie_id, show_date, show_time, price
  seats     - id, showtime_id, row, number, seat_label, status
  bookings  - id, booking_ref, user_id, showtime_id,
              seats, total_price, status, booked_at


IMPORTANT NOTES
---------------
  - Run seed_data.py only ONCE.
    Running it again drops all data and rebuilds from scratch.

  - The app runs fully offline after setup.
    Internet is only needed for Tailwind CSS and Google Fonts
    CDN when the browser loads pages, and for movie posters.

  - To stop the server press Ctrl + C in CMD.


  Built by Rohith Prasad Vagu — GITAM University, 2026
================================================================
