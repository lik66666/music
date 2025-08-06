from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import os
import sqlite3
from datetime import datetime

app = Flask(__name__, static_folder='../frontend', static_url_path='/')
CORS(app)

# 配置
MUSIC_FOLDER = os.path.join(os.path.dirname(__file__), 'music')
DATABASE = os.path.join(os.path.dirname(__file__), 'music.db')

# 确保音乐文件夹存在
os.makedirs(MUSIC_FOLDER, exist_ok=True)


# 数据库初始化
def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            album TEXT,
            filename TEXT NOT NULL UNIQUE,
            duration REAL,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


# 初始化数据库
init_db()


# 数据库操作辅助函数
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# API路由
@app.route('/')
def index():
    return app.send_static_file('index.html')


@app.route('/api/playlist')
def get_playlist():
    conn = get_db()
    songs = conn.execute('SELECT * FROM songs ORDER BY added_at DESC').fetchall()
    conn.close()

    return jsonify([{
        'id': song['id'],
        'title': song['title'],
        'artist': song['artist'],
        'album': song['album'],
        'filename': song['filename'],
        'duration': song['duration']
    } for song in songs])


@app.route('/api/music/<filename>')
def get_music(filename):
    return send_from_directory(MUSIC_FOLDER, filename)


@app.route('/api/songs', methods=['POST'])
def add_song():
    # 这个接口用于添加歌曲到数据库，实际应用中可能需要配合文件上传功能
    data = request.json
    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO songs (title, artist, album, filename, duration) VALUES (?, ?, ?, ?, ?)',
            (data['title'], data['artist'], data['album'], data['filename'], data['duration'])
        )
        conn.commit()
        return jsonify({'status': 'success'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'status': 'error', 'message': '歌曲已存在'}), 400
    finally:
        conn.close()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
