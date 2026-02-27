"""
⚠️  INTENTIONALLY INSECURE WEB APPLICATION
This app is for educational and security awareness purposes ONLY.
DO NOT deploy this in production.
Vulnerabilities included for learning: SQL Injection, XSS, Insecure file upload,
Plaintext passwords, No CSRF protection, Insecure direct object reference, etc.
"""

from flask import Flask, request, session, redirect, url_for, render_template_string, g
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecret123"  # ⚠️ Hardcoded weak secret key

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

DATABASE = "insecure_app.db"

# ─── DB HELPERS ──────────────────────────────────────────────────────────────

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                bio TEXT,
                profile_pic TEXT DEFAULT 'default.png'
            );
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                title TEXT,
                content TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                filename TEXT,
                caption TEXT,
                uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)
        # Seed a demo user (⚠️ plaintext password)
        try:
            db.execute("INSERT INTO users (username, password, email, bio) VALUES ('admin','admin123','admin@demo.com','Site administrator')")
            db.execute("INSERT INTO users (username, password, email, bio) VALUES ('alice','password','alice@demo.com','Just a regular user')")
            db.execute("INSERT INTO posts (user_id, title, content) VALUES (1,'Welcome Post','This is the first post on our platform! Feel free to explore.')")
            db.execute("INSERT INTO posts (user_id, title, content) VALUES (2,'Hello World','Hi everyone, excited to be here!')")
            db.commit()
        except:
            pass

# ─── HTML TEMPLATE ───────────────────────────────────────────────────────────

BASE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>VulnHub App – {{ page_title }}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
:root {
  --bg: #0c0f0a;
  --surface: #141810;
  --card: #1a1f16;
  --border: #2a3025;
  --accent: #a8c26e;
  --accent2: #e8d56a;
  --danger: #e06c6c;
  --text: #d4dcc8;
  --muted: #6b7a60;
  --radius: 12px;
}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'DM Sans',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;line-height:1.6}
a{color:var(--accent);text-decoration:none}
a:hover{color:var(--accent2)}

/* NAV */
nav{background:var(--surface);border-bottom:1px solid var(--border);padding:0 2rem;display:flex;align-items:center;gap:2rem;height:60px;position:sticky;top:0;z-index:100}
.nav-brand{font-family:'DM Serif Display',serif;font-size:1.4rem;color:var(--accent2);letter-spacing:-0.5px}
.nav-brand span{color:var(--danger)}
nav .spacer{flex:1}
.nav-links{display:flex;gap:1.5rem;align-items:center;font-size:0.9rem}
.nav-links a{color:var(--muted);transition:color .2s}
.nav-links a:hover{color:var(--accent)}
.badge{background:var(--danger);color:#fff;font-size:0.7rem;padding:2px 8px;border-radius:20px;font-family:'DM Mono',monospace}

/* LAYOUT */
.container{max-width:960px;margin:0 auto;padding:2rem 1.5rem}
.page-header{margin-bottom:2rem}
.page-header h1{font-family:'DM Serif Display',serif;font-size:2rem;color:var(--accent2);margin-bottom:.25rem}
.page-header p{color:var(--muted);font-size:.9rem}

/* CARDS */
.card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:1.75rem;margin-bottom:1.25rem}
.card h2{font-family:'DM Serif Display',serif;font-size:1.3rem;color:var(--accent2);margin-bottom:1rem}
.card h3{font-size:1.05rem;color:var(--text);margin-bottom:.5rem}
.card-meta{font-size:.8rem;color:var(--muted);font-family:'DM Mono',monospace;margin-bottom:.75rem}

/* FORMS */
.form-group{margin-bottom:1.1rem}
label{display:block;font-size:.85rem;color:var(--muted);margin-bottom:.4rem;font-family:'DM Mono',monospace}
input[type=text],input[type=password],input[type=email],textarea,select{
  width:100%;padding:.65rem .85rem;background:var(--surface);border:1px solid var(--border);border-radius:8px;
  color:var(--text);font-family:'DM Sans',sans-serif;font-size:.95rem;outline:none;transition:border .2s}
input:focus,textarea:focus{border-color:var(--accent)}
textarea{resize:vertical;min-height:100px}
.btn{display:inline-block;padding:.65rem 1.4rem;border-radius:8px;border:none;cursor:pointer;font-size:.9rem;font-family:'DM Sans',sans-serif;font-weight:500;transition:all .2s}
.btn-primary{background:var(--accent);color:#0c0f0a}
.btn-primary:hover{background:var(--accent2)}
.btn-danger{background:var(--danger);color:#fff}
.btn-ghost{background:transparent;border:1px solid var(--border);color:var(--muted)}
.btn-ghost:hover{border-color:var(--accent);color:var(--accent)}

/* ALERTS */
.alert{padding:.85rem 1.1rem;border-radius:8px;margin-bottom:1.25rem;font-size:.9rem}
.alert-error{background:#3a1515;border:1px solid #6b2020;color:#e06c6c}
.alert-success{background:#1a2e15;border:1px solid #3a6020;color:#a8c26e}
.alert-warn{background:#2e2a10;border:1px solid #6b5a20;color:var(--accent2)}

/* GRID */
.grid-2{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem}
.gallery-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:1rem}
.gallery-item{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden}
.gallery-item img{width:100%;height:160px;object-fit:cover;display:block}
.gallery-item-info{padding:.75rem}
.gallery-item-info p{font-size:.8rem;color:var(--muted)}

/* PROFILE */
.profile-header{display:flex;gap:1.5rem;align-items:center;margin-bottom:1.5rem}
.avatar{width:80px;height:80px;border-radius:50%;border:2px solid var(--accent);object-fit:cover}
.profile-info h2{font-family:'DM Serif Display',serif;font-size:1.5rem;color:var(--accent2)}
.profile-info p{color:var(--muted);font-size:.9rem}

/* SEARCH */
.search-bar{display:flex;gap:.75rem;margin-bottom:1.5rem}
.search-bar input{flex:1}

/* TAGS */
.tag{display:inline-block;background:var(--surface);border:1px solid var(--border);color:var(--muted);padding:2px 10px;border-radius:20px;font-size:.75rem;font-family:'DM Mono',monospace}
.vuln-tag{background:#3a1515;border-color:#6b2020;color:var(--danger)}

/* WARNING BANNER */
.warn-banner{background:#2e2a10;border-bottom:1px solid #6b5a20;padding:.6rem 2rem;font-size:.8rem;color:var(--accent2);display:flex;align-items:center;gap:.5rem;font-family:'DM Mono',monospace}

hr{border:none;border-top:1px solid var(--border);margin:1.5rem 0}

@media(max-width:640px){.grid-2{grid-template-columns:1fr}.gallery-grid{grid-template-columns:repeat(2,1fr)}}
</style>
</head>
<body>
<div class="warn-banner">⚠️ INTENTIONALLY INSECURE APP — For Educational Purposes Only. Do NOT use real credentials.</div>
<nav>
  <div class="nav-brand">Vuln<span>Hub</span></div>
  <div class="spacer"></div>
  <div class="nav-links">
    <a href="/">Home</a>
    <a href="/search">Search</a>
    {% if session.user_id %}
      <a href="/posts/create">New Post</a>
      <a href="/gallery">Gallery</a>
      <a href="/profile/{{ session.username }}">Profile</a>
      <a href="/logout">Logout</a>
      <span class="badge">{{ session.username }}</span>
    {% else %}
      <a href="/login">Login</a>
      <a href="/register">Register</a>
    {% endif %}
  </div>
</nav>

<div class="container">
  {% if error %}<div class="alert alert-error">{{ error }}</div>{% endif %}
  {% if success %}<div class="alert alert-success">{{ success }}</div>{% endif %}
  {{ content }}
</div>
</body></html>"""

def render(page_title, content, error="", success=""):
    return render_template_string(BASE, page_title=page_title, content=content, error=error, success=success)

# ─── ROUTES ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    db = get_db()
    posts = db.execute("""
        SELECT p.*, u.username FROM posts p
        JOIN users u ON p.user_id = u.id
        ORDER BY p.created_at DESC LIMIT 10
    """).fetchall()

    cards = ""
    for p in posts:
        cards += f"""
        <div class="card">
          <h3><a href="/posts/{p['id']}">{p['title']}</a></h3>
          <div class="card-meta">by {p['username']} &nbsp;·&nbsp; {p['created_at']}</div>
          <p style="color:var(--muted);font-size:.9rem">{p['content'][:200]}...</p>
        </div>"""

    content = f"""
    <div class="page-header">
      <h1>Latest Posts</h1>
      <p>Welcome to VulnHub — an intentionally insecure app for learning web security</p>
    </div>
    <div class="alert alert-warn">🔓 This app contains intentional vulnerabilities: SQL Injection, XSS, Insecure Upload, Plaintext Passwords & more. Use it to learn!</div>
    {cards if cards else '<div class="card"><p style="color:var(--muted)">No posts yet.</p></div>'}
    """
    return render("Home", content)


@app.route("/register", methods=["GET","POST"])
def register():
    error = ""
    if request.method == "POST":
        username = request.form.get("username","")
        password = request.form.get("password","")
        email = request.form.get("email","")
        db = get_db()
        try:
            # ⚠️ VULN: Plaintext password storage
            db.execute("INSERT INTO users (username,password,email) VALUES (?,?,?)", (username,password,email))
            db.commit()
            return redirect(url_for("login") + "?success=Account+created")
        except Exception as e:
            error = "Username already exists or invalid input."

    content = """
    <div class="page-header"><h1>Create Account</h1><p>Join VulnHub today</p></div>
    <div class="card" style="max-width:480px">
      <h2>Register</h2>
      <span class="vuln-tag tag">⚠️ Passwords stored in plaintext</span>
      <br><br>
      <form method="POST">
        <div class="form-group"><label>Username</label><input type="text" name="username" required></div>
        <div class="form-group"><label>Email</label><input type="email" name="email"></div>
        <div class="form-group"><label>Password</label><input type="password" name="password" required></div>
        <button class="btn btn-primary" type="submit">Create Account</button>
      </form>
      <hr>
      <p style="font-size:.85rem;color:var(--muted)">Already have an account? <a href="/login">Login here</a></p>
    </div>"""
    return render("Register", content, error=error)


@app.route("/login", methods=["GET","POST"])
def login():
    error = ""
    success = request.args.get("success","")
    if request.method == "POST":
        username = request.form.get("username","")
        password = request.form.get("password","")
        db = get_db()
        # ⚠️ VULN: SQL Injection — try: ' OR '1'='1
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        try:
            user = db.execute(query).fetchone()
        except Exception as e:
            error = f"DB Error: {e}"
            user = None
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("index"))
        else:
            error = "Invalid username or password."

    content = f"""
    <div class="page-header"><h1>Welcome Back</h1><p>Login to your account</p></div>
    <div class="card" style="max-width:480px">
      <h2>Login</h2>
      <span class="vuln-tag tag">⚠️ SQL Injection vulnerable</span>
      <br><br>
      <div class="alert alert-warn" style="font-size:.8rem;font-family:'DM Mono',monospace">
        Try: username = <b>' OR '1'='1</b> , password = <b>anything</b>
      </div>
      <form method="POST">
        <div class="form-group"><label>Username</label><input type="text" name="username" value="admin"></div>
        <div class="form-group"><label>Password</label><input type="password" name="password" value="admin123"></div>
        <button class="btn btn-primary" type="submit">Login</button>
      </form>
      <hr>
      <p style="font-size:.85rem;color:var(--muted)">Demo: admin / admin123 &nbsp;|&nbsp; alice / password</p>
    </div>"""
    return render("Login", content, error=error, success=success)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/profile/<username>")
def profile(username):
    db = get_db()
    # ⚠️ VULN: Insecure Direct Object Reference — view any user's profile
    user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    if not user:
        return render("Not Found", '<div class="card"><p>User not found.</p></div>')

    posts = db.execute("SELECT * FROM posts WHERE user_id=? ORDER BY created_at DESC", (user["id"],)).fetchall()
    post_html = "".join(f'<div class="card"><h3><a href="/posts/{p["id"]}">{p["title"]}</a></h3><div class="card-meta">{p["created_at"]}</div></div>' for p in posts)

    edit_btn = ""
    if session.get("user_id") == user["id"]:
        edit_btn = f'<a href="/profile/edit" class="btn btn-ghost" style="margin-top:.5rem">Edit Profile</a>'

    content = f"""
    <div class="card">
      <div class="profile-header">
        <img class="avatar" src="/static/uploads/{user['profile_pic'] or 'default.png'}" onerror="this.src='https://ui-avatars.com/api/?name={user['username']}&background=a8c26e&color=0c0f0a'">
        <div class="profile-info">
          <h2>{user['username']}</h2>
          <p>{user['email'] or ''}</p>
          <!-- ⚠️ VULN: XSS — bio is rendered unescaped -->
          <p style="margin-top:.5rem">{user['bio'] or 'No bio yet.'}</p>
          {edit_btn}
        </div>
      </div>
      <span class="vuln-tag tag">⚠️ IDOR: you can view any user's profile</span>
      <span class="vuln-tag tag" style="margin-left:.5rem">⚠️ XSS in bio field</span>
    </div>
    <h2 style="font-family:'DM Serif Display',serif;color:var(--accent2);margin-bottom:1rem">Posts by {user['username']}</h2>
    {post_html if post_html else '<div class="card"><p style="color:var(--muted)">No posts yet.</p></div>'}
    """
    return render(f"{username}'s Profile", content)


@app.route("/profile/edit", methods=["GET","POST"])
def edit_profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    db = get_db()
    error = ""
    success = ""
    if request.method == "POST":
        bio = request.form.get("bio","")
        email = request.form.get("email","")
        # ⚠️ VULN: XSS — bio stored without sanitization
        db.execute("UPDATE users SET bio=?, email=? WHERE id=?", (bio, email, session["user_id"]))
        db.commit()
        success = "Profile updated!"

    user = db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    content = f"""
    <div class="page-header"><h1>Edit Profile</h1></div>
    <div class="card" style="max-width:560px">
      <h2>Update Your Info</h2>
      <span class="vuln-tag tag">⚠️ XSS: bio field not sanitized — try: &lt;script&gt;alert(1)&lt;/script&gt;</span>
      <br><br>
      <form method="POST">
        <div class="form-group"><label>Email</label><input type="email" name="email" value="{user['email'] or ''}"></div>
        <div class="form-group"><label>Bio (HTML allowed ⚠️)</label><textarea name="bio">{user['bio'] or ''}</textarea></div>
        <button class="btn btn-primary" type="submit">Save Changes</button>
        &nbsp;<a href="/profile/{session['username']}" class="btn btn-ghost">Cancel</a>
      </form>
    </div>"""
    return render("Edit Profile", content, error=error, success=success)


@app.route("/change-password", methods=["GET","POST"])
def change_password():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    db = get_db()
    error = ""
    success = ""
    if request.method == "POST":
        current = request.form.get("current_password","")
        new_pw = request.form.get("new_password","")
        user = db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
        # ⚠️ VULN: Plaintext password comparison
        if user["password"] == current:
            db.execute("UPDATE users SET password=? WHERE id=?", (new_pw, session["user_id"]))
            db.commit()
            success = "Password changed successfully!"
        else:
            error = "Current password is incorrect."

    content = f"""
    <div class="page-header"><h1>Change Password</h1></div>
    <div class="card" style="max-width:480px">
      <h2>Update Password</h2>
      <span class="vuln-tag tag">⚠️ Passwords stored & compared in plaintext</span>
      <br><br>
      <form method="POST">
        <div class="form-group"><label>Current Password</label><input type="password" name="current_password"></div>
        <div class="form-group"><label>New Password</label><input type="password" name="new_password"></div>
        <button class="btn btn-primary" type="submit">Change Password</button>
      </form>
    </div>"""
    return render("Change Password", content, error=error, success=success)


@app.route("/posts/create", methods=["GET","POST"])
def create_post():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    db = get_db()
    error = ""
    if request.method == "POST":
        title = request.form.get("title","")
        content_text = request.form.get("content","")
        db.execute("INSERT INTO posts (user_id,title,content) VALUES (?,?,?)", (session["user_id"],title,content_text))
        db.commit()
        return redirect(url_for("index"))

    content = """
    <div class="page-header"><h1>Create Post</h1></div>
    <div class="card" style="max-width:640px">
      <h2>New Post</h2>
      <span class="vuln-tag tag">⚠️ No CSRF protection</span>
      <span class="vuln-tag tag" style="margin-left:.5rem">⚠️ XSS: content stored raw</span>
      <br><br>
      <form method="POST">
        <div class="form-group"><label>Title</label><input type="text" name="title" required></div>
        <div class="form-group"><label>Content (HTML allowed ⚠️)</label><textarea name="content" required></textarea></div>
        <button class="btn btn-primary" type="submit">Publish Post</button>
        <a href="/" class="btn btn-ghost" style="margin-left:.5rem">Cancel</a>
      </form>
    </div>"""
    return render("Create Post", content, error=error)


@app.route("/posts/<int:post_id>")
def view_post(post_id):
    db = get_db()
    post = db.execute("SELECT p.*,u.username FROM posts p JOIN users u ON p.user_id=u.id WHERE p.id=?", (post_id,)).fetchone()
    if not post:
        return render("Not Found", '<div class="card"><p>Post not found.</p></div>')

    delete_btn = ""
    if session.get("user_id") == post["user_id"]:
        delete_btn = f'<a href="/posts/{post_id}/delete" class="btn btn-danger" style="margin-top:1rem">Delete Post</a>'

    # ⚠️ VULN: XSS — content rendered unescaped
    content = f"""
    <div class="card">
      <h1 style="font-family:'DM Serif Display',serif;color:var(--accent2)">{post['title']}</h1>
      <div class="card-meta">by <a href="/profile/{post['username']}">{post['username']}</a> &nbsp;·&nbsp; {post['created_at']}</div>
      <span class="vuln-tag tag">⚠️ XSS: content rendered without escaping</span>
      <hr>
      <div style="line-height:1.8">{post['content']}</div>
      {delete_btn}
    </div>
    <a href="/" class="btn btn-ghost">← Back to Posts</a>"""
    return render(post["title"], content)


@app.route("/posts/<int:post_id>/delete")
def delete_post(post_id):
    if not session.get("user_id"):
        return redirect(url_for("login"))
    db = get_db()
    # ⚠️ VULN: No ownership check — any logged-in user can delete any post
    db.execute("DELETE FROM posts WHERE id=?", (post_id,))
    db.commit()
    return redirect(url_for("index"))


@app.route("/gallery", methods=["GET","POST"])
def gallery():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    db = get_db()
    error = ""
    success = ""
    if request.method == "POST":
        file = request.files.get("image")
        caption = request.form.get("caption","")
        if file and file.filename:
            # ⚠️ VULN: No file type validation — any file type accepted
            filename = file.filename  # ⚠️ VULN: No filename sanitization
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            db.execute("INSERT INTO images (user_id,filename,caption) VALUES (?,?,?)", (session["user_id"],filename,caption))
            db.commit()
            success = f"Uploaded: {filename}"
        else:
            error = "No file selected."

    images = db.execute("""
        SELECT i.*,u.username FROM images i JOIN users u ON i.user_id=u.id ORDER BY i.uploaded_at DESC
    """).fetchall()

    img_grid = ""
    for img in images:
        img_grid += f"""
        <div class="gallery-item">
          <img src="/static/uploads/{img['filename']}" alt="{img['caption']}" onerror="this.style.display='none'">
          <div class="gallery-item-info">
            <p>{img['caption'] or 'No caption'}</p>
            <p>by {img['username']}</p>
          </div>
        </div>"""

    content = f"""
    <div class="page-header"><h1>Image Gallery</h1><p>Upload and view images</p></div>
    <div class="card">
      <h2>Upload Image</h2>
      <span class="vuln-tag tag">⚠️ No file type validation</span>
      <span class="vuln-tag tag" style="margin-left:.5rem">⚠️ No filename sanitization</span>
      <span class="vuln-tag tag" style="margin-left:.5rem">⚠️ Path traversal possible</span>
      <br><br>
      <form method="POST" enctype="multipart/form-data">
        <div class="grid-2">
          <div class="form-group"><label>Image File (any type accepted ⚠️)</label><input type="file" name="image" style="color:var(--text);padding:.5rem"></div>
          <div class="form-group"><label>Caption</label><input type="text" name="caption" placeholder="Describe your image..."></div>
        </div>
        <button class="btn btn-primary" type="submit">Upload</button>
      </form>
    </div>
    <h2 style="font-family:'DM Serif Display',serif;color:var(--accent2);margin-bottom:1rem">All Images</h2>
    <div class="gallery-grid">
      {img_grid if img_grid else '<p style="color:var(--muted)">No images uploaded yet.</p>'}
    </div>"""
    return render("Gallery", content, error=error, success=success)


@app.route("/search")
def search():
    query = request.args.get("q","")
    db = get_db()
    results = []
    vuln_note = ""
    if query:
        # ⚠️ VULN: SQL Injection in search
        raw_query = f"SELECT p.*,u.username FROM posts p JOIN users u ON p.user_id=u.id WHERE p.title LIKE '%{query}%' OR p.content LIKE '%{query}%'"
        try:
            results = db.execute(raw_query).fetchall()
            vuln_note = f'<div class="alert alert-warn" style="font-size:.8rem;font-family:\'DM Mono\',monospace">SQL executed: <b>{raw_query}</b></div>'
        except Exception as e:
            vuln_note = f'<div class="alert alert-error">SQL Error: {e}</div>'

    result_html = ""
    for p in results:
        result_html += f"""
        <div class="card">
          <h3><a href="/posts/{p['id']}">{p['title']}</a></h3>
          <div class="card-meta">by {p['username']} · {p['created_at']}</div>
          <p style="color:var(--muted);font-size:.9rem">{p['content'][:150]}...</p>
        </div>"""

    content = f"""
    <div class="page-header"><h1>Search</h1><p>Find posts and content</p></div>
    <div class="card">
      <span class="vuln-tag tag">⚠️ SQL Injection vulnerable search</span>
      <span class="vuln-tag tag" style="margin-left:.5rem">⚠️ XSS: query reflected in page</span>
      <br><br>
      <form method="GET" class="search-bar">
        <input type="text" name="q" value="{query}" placeholder="Search posts... (try: ' OR '1'='1' --)">
        <button class="btn btn-primary" type="submit">Search</button>
      </form>
    </div>
    {vuln_note}
    {"".join(f'<div class="alert alert-warn">Showing results for: {query}</div>') if query else ""}
    {result_html if result_html else ('<div class="card"><p style="color:var(--muted)">No results found.</p></div>' if query else "")}
    """
    return render("Search", content)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
