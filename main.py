from flask import Flask, jsonify, redirect
import string
import random
import mysql.connector
from datetime import datetime, timedelta

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="short"
)

cursor = db.cursor()


app = Flask(__name__)

chars = string.ascii_letters + string.digits

@app.route('/generate/<path:url>')
def home(url):
    url = url.strip()
    
    if url.startswith("127.0.0.1:5000/") or url.startswith("localhost:5000/"):
        return jsonify({'error': 'Cannot shorten a short link'}), 400
    
    normalized_url = url.replace("http://www.", "").replace("https://www.", "").replace("http://", "").replace("https://", "").replace("www.", "")
    cursor.execute("SELECT * FROM links WHERE url = %s", (normalized_url,))
    result = cursor.fetchone()
    if result is not None:
        return jsonify({'url': result[2]})
    else:
        
        while True:
            data = ''.join(random.choices(chars, k=6))
            cursor.execute("SELECT * FROM links WHERE name = %s", (data,))
            if cursor.fetchone() is None:
                break
        date_with_offset = datetime.now() + timedelta(days=2)
        cursor.execute("INSERT INTO links (name, url, expires_on) VALUES (%s, %s, %s)", (data, normalized_url, date_with_offset))
        db.commit()
        return jsonify({'url': data})

@app.route('/<short_name>')
def redirect_to_url(short_name):
    cursor.execute("SELECT * FROM links WHERE name = %s", (short_name,))
    result = cursor.fetchone()
    if result is not None:
        return redirect("http://" + result[1])
    else:
        return jsonify({'error': 'Short name not found'}), 404
    
@app.route('/get_url/<short_name>')
def get_url(short_name):
    cursor.execute("SELECT * FROM links WHERE name = %s", (short_name,))
    result = cursor.fetchone()
    if result is not None:
        return jsonify({'url': "http://" + result[1]}), 302
    else:
        return jsonify({'error': 'Short name not found'}), 404
if __name__ == '__main__':

    app.run(debug = True)

