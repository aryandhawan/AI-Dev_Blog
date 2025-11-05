# 🧠 AI Dev Blog

A modern, responsive blog website with neural network animation background, built with Flask and featuring AI/tech content.

## Quick Start

### Option 1: With PostgreSQL (Production-like)
1. Install PostgreSQL and create database `dev_blog_db`
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python app.py`

### Option 2: SQLite Development Mode (Easy)
1. Install dependencies: `pip install -r requirements.txt`
2. Run: `python app.py` (automatically falls back to SQLite if PostgreSQL unavailable)

### Option 3: Virtual Environment (Recommended)
```powershell
cd "c:\Users\Aryan\OneDrive\Desktop\python\web development in course\Blog website"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

## Usage

- **Blog**: http://127.0.0.1:5000/
- **Admin Panel**: http://127.0.0.1:5000/admin

### Writing Posts with Code

In the admin panel, use fenced code blocks:

```markdown
```python
def hello():
    print("Hello, World!")
```
```

## Architecture

- **Backend**: Flask + SQLAlchemy
- **Database**: PostgreSQL (production) / SQLite (development)
- **Frontend**: Vanilla JS + CSS with syntax highlighting
- **Markdown**: Server-side rendering with `markdown2`, client-side with `marked`

## Troubleshooting

### "Error loading post"
1. Open DevTools (F12) → Console tab
2. Look for detailed error messages
3. Check Network tab for API response status

### Database Issues
- App automatically falls back to SQLite if PostgreSQL unavailable
- Delete `blog.db` to reset SQLite database
- Check PostgreSQL service is running for production setup

### Code Blocks Not Highlighting
- Ensure fenced code blocks have language specified: ```python
- Check that both opening and closing ``` are on their own lines
- Use the "Code Block" button in admin panel toolbar

## Files

- `app.py` - Main Flask application
- `templates/index.html` - Blog frontend
- `templates/admin.html` - Admin panel
- `requirements.txt` - Python dependencies
- `blog.db` - SQLite database (created automatically)