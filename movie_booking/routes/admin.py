from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models import Movie, Showtime, Seat, Booking, User
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'error')
            return redirect(url_for('movies.home'))
        return f(*args, **kwargs)
    return decorated

def create_seats_for_showtime(showtime_id):
    for row in ['A','B','C','D','E','F','G','H','I','J']:
        for num in range(1, 11):
            db.session.add(Seat(
                showtime_id=showtime_id, row=row, number=num,
                seat_label=f'{row}{num}', status='available'
            ))

@admin_bp.route('/')
@admin_required
def dashboard():
    total_movies   = Movie.query.count()
    total_bookings = Booking.query.filter_by(status='confirmed').count()
    total_users    = User.query.filter_by(is_admin=False).count()
    revenue        = db.session.query(db.func.sum(Booking.total_price))\
                       .filter_by(status='confirmed').scalar() or 0
    recent_bookings = Booking.query.order_by(Booking.booked_at.desc()).limit(10).all()
    return render_template('admin/dashboard.html',
        total_movies=total_movies, total_bookings=total_bookings,
        total_users=total_users, revenue=revenue,
        recent_bookings=recent_bookings)

@admin_bp.route('/movies')
@admin_required
def movies():
    movies = Movie.query.order_by(Movie.id.desc()).all()
    return render_template('admin/movies.html', movies=movies)

@admin_bp.route('/movies/add', methods=['GET', 'POST'])
@admin_required
def add_movie():
    if request.method == 'POST':
        movie = Movie(
            title        = request.form['title'],
            genre        = request.form['genre'],
            overview     = request.form['overview'],
            release_year = request.form.get('release_year', type=int),
            runtime      = request.form.get('runtime', type=int),
            rating       = request.form.get('rating', type=float, default=0.0),
            language     = request.form.get('language', 'English'),
            poster_url   = request.form.get('poster_url', ''),
            is_active    = True
        )
        db.session.add(movie)
        db.session.commit()
        flash(f'Movie "{movie.title}" added!', 'success')
        return redirect(url_for('admin.movies'))
    return render_template('admin/add_movie.html')

@admin_bp.route('/movies/toggle/<int:movie_id>', methods=['POST'])
@admin_required
def toggle_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    movie.is_active = not movie.is_active
    db.session.commit()
    return redirect(url_for('admin.movies'))

@admin_bp.route('/showtimes')
@admin_required
def showtimes():
    showtimes = Showtime.query.order_by(Showtime.show_date.desc()).all()
    return render_template('admin/showtimes.html', showtimes=showtimes)

@admin_bp.route('/showtimes/add', methods=['GET', 'POST'])
@admin_required
def add_showtime():
    movies = Movie.query.filter_by(is_active=True).order_by(Movie.title).all()
    if request.method == 'POST':
        showtime = Showtime(
            movie_id  = request.form.get('movie_id', type=int),
            show_date = request.form['show_date'],
            show_time = request.form['show_time'],
            price     = request.form.get('price', type=float, default=200.0)
        )
        db.session.add(showtime)
        db.session.flush()
        create_seats_for_showtime(showtime.id)
        db.session.commit()
        flash('Showtime added with 100 seats!', 'success')
        return redirect(url_for('admin.showtimes'))
    return render_template('admin/add_showtime.html', movies=movies)
