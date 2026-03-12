"""
seed_data.py — Run once to populate database with real TMDB movies + posters.
Usage: python seed_data.py
"""
import ast, os, sys, csv
from datetime import date, timedelta

# ── TMDB poster paths (no API key needed — public image CDN) ──────────────
# URL pattern: https://image.tmdb.org/t/p/w500/<poster_path>
POSTER_MAP = {
    19995:  '/jRXYjXNq0Cs2TcJjLkki24MLp7u.jpg',  # Avatar
    285:    '/tkhbyDetfOf5onfLBOafMPRGgXL.jpg',   # Pirates of Caribbean 3
    49026:  '/hr0L2aueqlP2BYQ17EZxgQTvVyt.jpg',  # The Dark Knight Rises
    38757:  '/gNhChuw47oDRy9JXKB3gRVTTGY9.jpg',  # Tangled
    99861:  '/t90Y3G8UGQp0f0DrP60wRu9gfrH.jpg',  # Avengers: Age of Ultron
    767:    '/9r3mqJECbYmGNwfU2Y2qs2yKOFl.jpg',  # Harry Potter HBP
    58:     '/vO0rikpDxQGWFPHGOk6FhpFzl5V.jpg',  # Pirates: Dead Man's Chest
    49521:  '/6ApDtO7xaWAfnVp6UiWbkiukMQs.jpg',  # Man of Steel
    24428:  '/cezWGskPY5x7GaglTTRN4Fugfb8.jpg',  # The Avengers
    122917: '/lC4cjWpkHhHFaNyJCCJpE1RkCpR.jpg',  # Hobbit: Battle of Five Armies
    1930:   '/fU4QBJOC6PBJoZA1AHdVDvlHPQw.jpg',  # Amazing Spider-Man
    57158:  '/yHA9Fc37VmpUA5UncTxxo3rTGVA.jpg',  # Hobbit: Desolation of Smaug
    254:    '/eFa3H27TgJEcf2ECRE9bFmzZYOB.jpg',  # King Kong
    597:    '/9xjZS2rlVxm8SFx8kPC3aIGCOYQ.jpg',  # Titanic
    271110: '/rAGiXaUfDiyqch8SDJK0Yg3UHR.jpg',   # Captain America: Civil War
    135397: '/dkMD5qlogeRMiEixC4YNPUvax2T.jpg',  # Jurassic World
    37724:  '/0PMkHUheFbwSFbpnJKkxC8EZxNr.jpg',  # Skyfall
    558:    '/9I6ee8bPMRNMnL2EhXVqBScBioA.jpg',  # Spider-Man 2
    68721:  '/qhPtAc1TzkFqkBoveeLNwrb6b50.jpg',  # Iron Man 3
    62211:  '/3kgnFqMv0BT2lQCdm4PBaFkfPsO.jpg',  # Monsters University
    102382: '/bP6iIMuB0EYhokJ5bkPMJuCdJoJ.jpg',  # Amazing Spider-Man 2
    10193:  '/AbbXspMSPEFruhLGrTsv1uTOnQa.jpg',  # Toy Story 3
    168259: '/dkMD5qlogeRMiEixC4YNPUvax2T.jpg',  # Furious 7
    72190:  '/gAt1PrsrFY1nX6UzebeiHP8njE9.jpg',  # World War Z
    127585: '/anHwj9IupRoRZZ98WTBvHpTiE6A.jpg',  # X-Men: Days of Future Past
    54138:  '/tb86hYNsAYEqdcfixB2D4XRiSCh.jpg',  # Star Trek Into Darkness
    64682:  '/3CxUndGhUcZdt1Zggjdb2HkLLQX.jpg',  # The Great Gatsby
    68726:  '/iLBMplKnEKtFc0mxBPzMh3E5FAE.jpg',  # Pacific Rim
    105864: '/lVoB8kzUOcBxCGiN9QSzVxwVCwh.jpg',  # The Good Dinosaur
    62177:  '/oF1MJcRiZX9Fcy5KqKWEhONqGpz.jpg',  # Brave
    188927: '/rJnAtqHMVmKijcEADGvMHFwfDPa.jpg',  # Star Trek Beyond
    10681:  '/sIRK4NYe6SHbYVXMDO4aRDGnA8.jpg',   # WALL-E
    17979:  '/fV0Yv8tkAeXv3VMOPZ0yjlIxS0X.jpg',  # A Christmas Carol
    411:    '/sVPhzZMBSEfvvb0KxkHlLvMFaSO.jpg',  # Chronicles of Narnia
    155:    '/qJ2tW6WMUDux911r6m7haRef0WH.jpg',  # The Dark Knight
    14160:  '/cWERd8rgbw7bCMZlwP207HUQFgJ.jpg',  # Up
    1726:   '/78lPtwv72eTNqFW9COBYI0dWDJa.jpg',  # Iron Man
    44826:  '/dGKnkf0wBsX1RRpEtcQrBTHbA6.jpg',   # Hugo
    137113: '/lgGkAYcGMVjm9V1Mq1H6eBPqEwl.jpg',  # Edge of Tomorrow
    150540: '/aAmfIX34Sdou7gMFnNf8BnalX5.jpg',   # Inside Out
    278927: '/nYu7GUlWHm5V8UtjGFkYRKmNnXM.jpg',  # The Jungle Book
    10138:  '/9BBTo108USfnS0oiq7W5Zs7mSss.jpg',  # Iron Man 2
    102651: '/l10Yl7nPALxlHlFWFoEjzVNHaDT.jpg',  # Maleficent
    119450: '/uYAGdEpRfFNW6M9b4TRqdlBxrsq.jpg',  # Dawn of Planet of Apes
    100402: '/5TQ6JioFZHpBpZAwnXHQNVGVsLh.jpg',  # Captain America Winter Soldier
    177572: '/kftn3MiQpFuEEydJZ9tBU7TbDKi.jpg',  # Big Hero 6
    82690:  '/vbOMJMFYCG0nFIDFcfYUhPORkOW.jpg',  # Wreck-It Ralph
    10191:  '/ygGmAO60T8dsOAfGQibMBFnBHcf.jpg',  # How to Train Your Dragon
    118340: '/r7vmZjiyZw9rpJMQJdXpjgiCOk9.jpg',  # Guardians of the Galaxy
    157336: '/nBNZadXqJSdt05SHLqgT0HuC5Gm.jpg',  # Interstellar
}
POSTER_BASE = 'https://image.tmdb.org/t/p/w500'

def get_poster(tmdb_id):
    path = POSTER_MAP.get(int(tmdb_id))
    return f'{POSTER_BASE}{path}' if path else ''

def seed():
    from app import create_app
    from extensions import db
    from models import User, Movie, Showtime, Seat

    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
        print('Tables created.')

        # ── USERS ──────────────────────────────────────────────
        admin = User(name='Admin', email='admin@cinemax.com', is_admin=True)
        admin.set_password('admin123')
        user  = User(name='Demo User', email='user@cinemax.com')
        user.set_password('user123')
        db.session.add_all([admin, user])
        db.session.commit()
        print('Users created.')

        # ── MOVIES ─────────────────────────────────────────────
        CSV_PATH = 'tmdb_5000_movies.csv'
        if not os.path.exists(CSV_PATH):
            print(f'ERROR: {CSV_PATH} not found.')
            sys.exit(1)

        LANG_MAP = {
            'en': 'English', 'fr': 'French', 'es': 'Spanish',
            'hi': 'Hindi',   'ja': 'Japanese','ko': 'Korean',
            'de': 'German',
        }
        movies_added = 0
        movie_ids    = []

        with open(CSV_PATH, encoding='utf-8') as f:
            for row in csv.DictReader(f):
                try:
                    rating   = float(row.get('vote_average') or 0)
                    votes    = int(row.get('vote_count') or 0)
                    lang     = row.get('original_language', 'en')
                    rt       = row.get('runtime', '')
                    runtime  = int(float(rt)) if rt else None
                    title    = (row.get('title') or '').strip()
                    overview = (row.get('overview') or '').strip()
                    tmdb_id  = int(row.get('id') or 0)

                    if (lang == 'en' and rating >= 6.5 and votes >= 200
                            and title and overview and runtime):

                        items  = ast.literal_eval(row.get('genres', '[]'))
                        genres = ', '.join(i['name'] for i in items)
                        year   = int(str(row.get('release_date', '0')).split('-')[0]) \
                                 if row.get('release_date') else None

                        # ── POSTER URL from hardcoded map ──────
                        poster_url = get_poster(tmdb_id)

                        m = Movie(
                            title        = title,
                            genre        = genres,
                            overview     = overview[:800],
                            release_year = year,
                            runtime      = runtime,
                            rating       = rating,
                            language     = LANG_MAP.get(lang, 'English'),
                            poster_url   = poster_url,
                            is_active    = True
                        )
                        db.session.add(m)
                        db.session.flush()
                        movie_ids.append(m.id)
                        movies_added += 1
                        if movies_added >= 50:
                            break
                except Exception:
                    continue

        db.session.commit()
        posters_loaded = sum(1 for mid in movie_ids
                             if Movie.query.get(mid).poster_url)
        print(f'{movies_added} movies imported — {posters_loaded} with posters.')

        # ── SHOWTIMES ──────────────────────────────────────────
        times = ['10:00', '13:00', '16:00', '19:00', '22:00']
        today = date.today()
        shows = 0

        for i, mid in enumerate(movie_ids[:10]):
            for day in range(7):
                show_date = str(today + timedelta(days=day))
                for show_time in times[i % 3:(i % 3) + 3]:
                    st = Showtime(movie_id=mid, show_date=show_date,
                                  show_time=show_time, price=200.0)
                    db.session.add(st)
                    db.session.flush()
                    for row in ['A','B','C','D','E','F','G','H','I','J']:
                        for num in range(1, 11):
                            db.session.add(Seat(
                                showtime_id=st.id, row=row, number=num,
                                seat_label=f'{row}{num}', status='available'
                            ))
                    shows += 1

        db.session.commit()
        print(f'{shows} showtimes created.')
        print('\n✅ Done! Run: python app.py')
        print('   Admin : admin@cinemax.com / admin123')
        print('   User  : user@cinemax.com  / user123')

if __name__ == '__main__':
    seed()
