from flask import Flask, render_template, request, redirect, url_for, jsonify, session, flash
import sqlite3
from datetime import datetime
import os
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-this-in-production'

DATABASE = 'songs.db'
# 管理员密码 - 建议修改为强密码
ADMIN_PASSWORD = 'admin123'  # 请修改为你自己的密码

def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """初始化数据库表"""
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS songs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  song_name TEXT NOT NULL,
                  artist TEXT,
                  genre TEXT,
                  language TEXT,
                  notes TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash('请先登录才能进行此操作', 'error')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'POST':
        password = request.form.get('password', '')
        if password == ADMIN_PASSWORD:
            session['logged_in'] = True
            next_url = request.args.get('next', url_for('index'))
            flash('登录成功！', 'success')
            return redirect(next_url)
        else:
            flash('密码错误，请重试', 'error')
    
    # 如果已登录，重定向到首页
    if session.get('logged_in'):
        return redirect(url_for('index'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """登出"""
    session.pop('logged_in', None)
    flash('已退出登录', 'info')
    return redirect(url_for('index'))

@app.route('/')
def index():
    """主页 - 显示歌曲列表"""
    # 获取查询参数
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    language_filter = request.args.get('language', '', type=str)
    genre_filter = request.args.get('genre', '', type=str)
    
    conn = get_db()
    c = conn.cursor()
    
    # 构建查询条件
    conditions = []
    params = []
    
    if search:
        conditions.append("(song_name LIKE ? OR artist LIKE ? OR notes LIKE ?)")
        search_pattern = f"%{search}%"
        params.extend([search_pattern, search_pattern, search_pattern])
    
    if language_filter:
        conditions.append("language = ?")
        params.append(language_filter)
    
    if genre_filter:
        conditions.append("genre = ?")
        params.append(genre_filter)
    
    where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
    
    # 获取总数
    count_query = f"SELECT COUNT(*) FROM songs{where_clause}"
    c.execute(count_query, params)
    total = c.fetchone()[0]
    
    # 分页查询（每页50首）
    per_page = 50
    offset = (page - 1) * per_page
    query = f"SELECT * FROM songs{where_clause} ORDER BY created_at DESC LIMIT ? OFFSET ?"
    params.extend([per_page, offset])
    c.execute(query, params)
    songs = c.fetchall()
    
    # 获取所有语种和风格用于筛选下拉框
    c.execute("SELECT DISTINCT language FROM songs WHERE language IS NOT NULL AND language != '' ORDER BY language")
    languages = [row[0] for row in c.fetchall()]
    
    c.execute("SELECT DISTINCT genre FROM songs WHERE genre IS NOT NULL AND genre != '' ORDER BY genre")
    genres = [row[0] for row in c.fetchall()]
    
    conn.close()
    
    # 计算分页信息
    total_pages = (total + per_page - 1) // per_page
    
    is_admin = session.get('logged_in', False)
    
    return render_template('index.html', 
                         songs=songs, 
                         page=page, 
                         total_pages=total_pages,
                         total=total,
                         search=search,
                         language_filter=language_filter,
                         genre_filter=genre_filter,
                         languages=languages,
                         genres=genres,
                         is_admin=is_admin)

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_song():
    """添加新歌曲"""
    if request.method == 'POST':
        song_name = request.form.get('song_name', '').strip()
        artist = request.form.get('artist', '').strip()
        genre = request.form.get('genre', '').strip()
        language = request.form.get('language', '').strip()
        notes = request.form.get('notes', '').strip()
        
        if not song_name:
            return render_template('form.html', error='歌名不能为空', 
                                 song_name=song_name, artist=artist, 
                                 genre=genre, language=language, notes=notes)
        
        conn = get_db()
        c = conn.cursor()
        c.execute('''INSERT INTO songs (song_name, artist, genre, language, notes, updated_at)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (song_name, artist, genre, language, notes, datetime.now()))
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
    
    return render_template('form.html')

@app.route('/edit/<int:song_id>', methods=['GET', 'POST'])
@login_required
def edit_song(song_id):
    """编辑歌曲"""
    conn = get_db()
    c = conn.cursor()
    
    if request.method == 'POST':
        song_name = request.form.get('song_name', '').strip()
        artist = request.form.get('artist', '').strip()
        genre = request.form.get('genre', '').strip()
        language = request.form.get('language', '').strip()
        notes = request.form.get('notes', '').strip()
        
        if not song_name:
            c.execute("SELECT * FROM songs WHERE id = ?", (song_id,))
            song = c.fetchone()
            conn.close()
            return render_template('form.html', error='歌名不能为空', 
                                 song_id=song_id, song_name=song_name, 
                                 artist=artist, genre=genre, 
                                 language=language, notes=notes)
        
        c.execute('''UPDATE songs 
                     SET song_name=?, artist=?, genre=?, language=?, notes=?, updated_at=?
                     WHERE id=?''',
                  (song_name, artist, genre, language, notes, datetime.now(), song_id))
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
    
    c.execute("SELECT * FROM songs WHERE id = ?", (song_id,))
    song = c.fetchone()
    conn.close()
    
    if not song:
        return redirect(url_for('index'))
    
    return render_template('form.html', 
                         song_id=song_id,
                         song_name=song['song_name'],
                         artist=song['artist'],
                         genre=song['genre'],
                         language=song['language'],
                         notes=song['notes'])

@app.route('/delete/<int:song_id>', methods=['POST'])
@login_required
def delete_song(song_id):
    """删除歌曲"""
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM songs WHERE id = ?", (song_id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5001))
    app.run(debug=False, host='0.0.0.0', port=port)

