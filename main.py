
import os
import time
import json
import threading
import requests
from datetime import date, timedelta
from flask import Flask

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]
TMDB_KEY = os.environ["TMDB_KEY"]

app = Flask(__name__)

def post_movie(movie):
    title = movie.get("title", "Noma'lum kino")
    overview = movie.get("overview", "Film haqida ma'lumot hozircha yo'q.")
    overview = overview[:500]
    movie_id = movie["id"]

    caption = (
        f"🎬 {title}\n\n"
        f"🗓 Chiqqan sana: {movie.get('release_date', 'Noma’lum')}\n"
        f"⭐ Reyting: {movie.get('vote_average', 0)}/10\n\n"
        f"📖 Film haqida:\n{overview}\n\n"
        f"🍿 Batafsil: https://www.themoviedb.org/movie/{movie_id}\n\n"
        f"📺 Kino Time — yangi kinolar olami!"
    )

    image = movie.get("poster_path")
    if image:
        photo = "https://image.tmdb.org/t/p/w500" + image
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
        data = {"chat_id": CHANNEL_ID, "photo": photo, "caption": caption}
    else:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        data = {"chat_id": CHANNEL_ID, "text": caption}

    response = requests.post(url, data=data, timeout=30)
    response.raise_for_status()
    print("Joylandi:", title)

def publish_new_movies():
    today = date.today()
    start = today - timedelta(days=14)

    url = "https://api.themoviedb.org/3/discover/movie"
    params = {
        "api_key": TMDB_KEY,
        "language": "en-US",
        "region": "US",
        "primary_release_date.gte": str(start),
        "primary_release_date.lte": str(today),
        "sort_by": "popularity.desc",
        "page": 1
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    movies = response.json().get("results", [])

    try:
        with open("posted.json", "r") as file:
            posted = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        posted = []

    count = 0
    for movie in movies:
        movie_id = movie["id"]
        if movie_id in posted:
            continue

        try:
            post_movie(movie)
            posted.append(movie_id)
            count += 1
            time.sleep(2)
        except Exception as error:
            print("Post xatosi:", error)

        if count >= 5:
            break

    with open("posted.json", "w") as file:
        json.dump(posted, file)

    print("Bugun joylangan kinolar:", count)

def scheduler():
    while True:
        try:
            publish_new_movies()
        except Exception as error:
            print("Xatolik:", error)
        time.sleep(24 * 60 * 60)

@app.route("/")
def home():
    return "Kino Time Auto Bot ishlayapti!"

if __name__ == "__main__":
    threading.Thread(target=scheduler, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
