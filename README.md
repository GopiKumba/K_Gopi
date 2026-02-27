# 🔓 VulnHub — Intentionally Insecure Web App

> ⚠️ **FOR EDUCATIONAL PURPOSES ONLY** — This application contains intentional security vulnerabilities to help students understand common web security risks. **DO NOT deploy in production. DO NOT use real passwords.**

---

## 📋 Features

| Feature | Route | Description |
|---|---|---|
| User Registration | `/register` | Create a new account |
| User Login | `/login` | Login with credentials |
| User Profile | `/profile/<username>` | View any user's profile |
| Edit Profile | `/profile/edit` | Update bio and email |
| Change Password | `/change-password` | Change your password |
| Create Post | `/posts/create` | Write and publish a post |
| View Post | `/posts/<id>` | Read a specific post |
| Image Gallery | `/gallery` | Upload images and browse gallery |
| Search | `/search` | Search posts by keyword |

---

## 🚀 Quick Start

### Option 1 — Run Locally

```bash
pip install flask
python app.py
```
Open: http://localhost:5000

### Option 2 — Run with Docker

```bash
# Build the image
docker build -t vulnhub-app .

# Run the container
docker run -p 5000:5000 vulnhub-app
```
Open: http://localhost:5000

### Option 3 — Docker Compose

```bash
docker-compose up
```

### Option 4 — Pull from Docker Hub

```bash
docker pull <your-dockerhub-username>/vulnhub-app
docker run -p 5000:5000 <your-dockerhub-username>/vulnhub-app
```

---

## 🔑 Demo Credentials

| Username | Password |
|---|---|
| admin | admin123 |
| alice | password |

---

## 🐛 Intentional Vulnerabilities (Learning Reference)

### 1. SQL Injection
- **Where:** Login form, Search bar
- **How to test:** Username = `' OR '1'='1` and any password
- **Why it's bad:** Attacker can bypass authentication or dump the entire database

### 2. Cross-Site Scripting (XSS)
- **Where:** Profile bio, Post content
- **How to test:** Enter `<script>alert('XSS')</script>` in bio or post content
- **Why it's bad:** Attacker can steal session cookies, redirect users, deface pages

### 3. Plaintext Password Storage
- **Where:** Database — `users` table, `password` column
- **Why it's bad:** If the database is leaked, all passwords are immediately exposed

### 4. Insecure File Upload
- **Where:** Gallery upload
- **Why it's bad:** Accepts any file type (including `.php`, `.py`), no filename sanitization — can lead to Remote Code Execution

### 5. Insecure Direct Object Reference (IDOR)
- **Where:** `/profile/<username>` — any profile is viewable by anyone
- **Why it's bad:** Sensitive data exposed to unauthorized users

### 6. Missing Authorization Check
- **Where:** `/posts/<id>/delete` — any logged-in user can delete any post
- **Why it's bad:** No ownership verification before performing destructive actions

### 7. No CSRF Protection
- **Where:** All forms
- **Why it's bad:** Attackers can craft malicious pages that submit forms on behalf of logged-in users

### 8. Hardcoded Secret Key
- **Where:** `app.secret_key = "supersecret123"` in source code
- **Why it's bad:** Session tokens can be forged if key is known

### 9. Debug Mode in Production
- **Where:** `app.run(debug=True)`
- **Why it's bad:** Exposes detailed error messages and interactive debugger to attackers

---

## 🛡️ How to Fix (Secure Versions)

| Vulnerability | Fix |
|---|---|
| SQL Injection | Use parameterized queries / ORM |
| XSS | Use `{{ variable \| e }}` Jinja2 escaping / CSP headers |
| Plaintext Passwords | Use `bcrypt` or `argon2` hashing |
| Insecure Upload | Validate MIME type, use `werkzeug.utils.secure_filename`, store outside webroot |
| IDOR | Check session ownership before serving data |
| Missing Auth Check | Verify `session.user_id == post.user_id` before delete |
| No CSRF | Use `flask-wtf` CSRF tokens |
| Hardcoded Secret | Load from environment variable |
| Debug Mode | Set `debug=False`, use `FLASK_ENV=production` |

---

## 🗂️ Project Structure

```
insecure-webapp/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker container config
├── docker-compose.yml  # Docker Compose config
├── README.md           # This file
├── insecure_app.db     # SQLite database (auto-created)
└── static/
    └── uploads/        # Uploaded images (auto-created)
```

---

## 📤 Push to Docker Hub

```bash
# Tag your image
docker tag vulnhub-app <your-username>/vulnhub-app:latest

# Login to Docker Hub
docker login

# Push
docker push <your-username>/vulnhub-app:latest
```

---

*Built for cybersecurity education. Never deploy this in a real environment.*
