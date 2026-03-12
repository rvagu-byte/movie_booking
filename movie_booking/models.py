from extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin      = db.Column(db.Boolean, default=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    bookings      = db.relationship('Booking', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Movie(db.Model):
    __tablename__ = 'movies'
    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(200), nullable=False)
    genre        = db.Column(db.String(200))
    overview     = db.Column(db.Text)
    release_year = db.Column(db.Integer)
    runtime      = db.Column(db.Integer)
    rating       = db.Column(db.Float, default=0.0)
    language     = db.Column(db.String(50), default='English')
    poster_url   = db.Column(db.String(500))
    is_active    = db.Column(db.Boolean, default=True)
    showtimes    = db.relationship('Showtime', backref='movie', lazy=True, cascade='all, delete-orphan')

    @property
    def genre_list(self):
        return [g.strip() for g in self.genre.split(',')] if self.genre else []

class Showtime(db.Model):
    __tablename__ = 'showtimes'
    id         = db.Column(db.Integer, primary_key=True)
    movie_id   = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=False)
    show_date  = db.Column(db.String(20), nullable=False)
    show_time  = db.Column(db.String(10), nullable=False)
    price      = db.Column(db.Float, default=200.0)
    seats      = db.relationship('Seat', backref='showtime', lazy=True, cascade='all, delete-orphan')

    @property
    def available_count(self):
        return Seat.query.filter_by(showtime_id=self.id, status='available').count()

    @property
    def total_seats(self):
        return Seat.query.filter_by(showtime_id=self.id).count()

class Seat(db.Model):
    __tablename__ = 'seats'
    id          = db.Column(db.Integer, primary_key=True)
    showtime_id = db.Column(db.Integer, db.ForeignKey('showtimes.id'), nullable=False)
    row         = db.Column(db.String(2), nullable=False)
    number      = db.Column(db.Integer, nullable=False)
    status      = db.Column(db.String(20), default='available')
    seat_label  = db.Column(db.String(5))
    __table_args__ = (db.UniqueConstraint('showtime_id', 'row', 'number'),)

class Booking(db.Model):
    __tablename__ = 'bookings'
    id          = db.Column(db.Integer, primary_key=True)
    booking_ref = db.Column(db.String(20), unique=True, nullable=False)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    showtime_id = db.Column(db.Integer, db.ForeignKey('showtimes.id'), nullable=False)
    seats       = db.Column(db.String(200), nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status      = db.Column(db.String(20), default='confirmed')
    booked_at   = db.Column(db.DateTime, default=datetime.utcnow)
    showtime    = db.relationship('Showtime')
