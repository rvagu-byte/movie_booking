from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Showtime, Seat, Booking
import random, string
from datetime import datetime

booking_bp = Blueprint('booking', __name__)

def gen_ref():
    return 'CX' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

@booking_bp.route('/seats/<int:showtime_id>')
@login_required
def seat_map(showtime_id):
    showtime = Showtime.query.get_or_404(showtime_id)
    seats    = Seat.query.filter_by(showtime_id=showtime_id).order_by(Seat.row, Seat.number).all()
    rows = {}
    for seat in seats:
        rows.setdefault(seat.row, []).append(seat)
    return render_template('seats.html', showtime=showtime, rows=rows)

@booking_bp.route('/api/seats/<int:showtime_id>')
def api_seats(showtime_id):
    seats = Seat.query.filter_by(showtime_id=showtime_id).all()
    return jsonify([{'id': s.id, 'label': s.seat_label, 'status': s.status} for s in seats])

@booking_bp.route('/book', methods=['POST'])
@login_required
def book():
    showtime_id  = request.form.get('showtime_id', type=int)
    selected_ids = request.form.getlist('seat_ids')
    if not selected_ids:
        flash('Please select at least one seat.', 'error')
        return redirect(url_for('booking.seat_map', showtime_id=showtime_id))
    showtime = Showtime.query.get_or_404(showtime_id)
    seats = Seat.query.filter(
        Seat.id.in_(selected_ids),
        Seat.showtime_id == showtime_id
    ).all()
    unavailable = [s.seat_label for s in seats if s.status != 'available']
    if unavailable:
        flash(f'Seats {", ".join(unavailable)} were just booked. Please reselect.', 'error')
        return redirect(url_for('booking.seat_map', showtime_id=showtime_id))
    for seat in seats:
        seat.status = 'booked'
    seat_labels = sorted([s.seat_label for s in seats])
    total_price = showtime.price * len(seats)
    booking = Booking(
        booking_ref = gen_ref(),
        user_id     = current_user.id,
        showtime_id = showtime_id,
        seats       = ','.join(seat_labels),
        total_price = total_price,
        status      = 'confirmed'
    )
    db.session.add(booking)
    db.session.commit()
    return redirect(url_for('booking.confirmation', booking_id=booking.id))

@booking_bp.route('/confirmation/<int:booking_id>')
@login_required
def confirmation(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        flash('Unauthorized.', 'error')
        return redirect(url_for('movies.home'))
    return render_template('confirmation.html', booking=booking)

@booking_bp.route('/cancel/<int:booking_id>', methods=['POST'])
@login_required
def cancel(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        flash('Unauthorized.', 'error')
        return redirect(url_for('movies.my_bookings'))
    if booking.status == 'confirmed':
        booking.status = 'cancelled'
        for label in booking.seats.split(','):
            seat = Seat.query.filter_by(
                showtime_id=booking.showtime_id,
                seat_label=label.strip()
            ).first()
            if seat:
                seat.status = 'available'
        db.session.commit()
        flash('Booking cancelled successfully.', 'success')
    return redirect(url_for('movies.my_bookings'))
