from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import current_user
from models import Movie, Showtime
from datetime import date

movies_bp = Blueprint('movies', __name__)

@movies_bp.route('/')
def home():
    genre  = request.args.get('genre', '')
    search = request.args.get('search', '').strip()
    query  = Movie.query.filter_by(is_active=True)
    if search:
        query = query.filter(Movie.title.ilike(f'%{search}%'))
    if genre:
        query = query.filter(Movie.genre.ilike(f'%{genre}%'))
    movies = query.order_by(Movie.rating.desc()).all()
    all_genres = set()
    for m in Movie.query.filter_by(is_active=True).all():
        for g in m.genre_list:
            all_genres.add(g.strip())
    genres = sorted(all_genres)
    return render_template('home.html', movies=movies, genres=genres,
                           selected_genre=genre, search=search)

@movies_bp.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    today = str(date.today())
    showtimes = Showtime.query.filter_by(movie_id=movie_id)\
        .filter(Showtime.show_date >= today)\
        .order_by(Showtime.show_date, Showtime.show_time).all()
    return render_template('movie.html', movie=movie, showtimes=showtimes)

@movies_bp.route('/my-bookings')
def my_bookings():
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    bookings = current_user.bookings
    return render_template('my_bookings.html', bookings=bookings)
