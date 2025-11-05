from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
import markdown2
import os
import logging


app = Flask(__name__, template_folder='templates')

# Production-ready configuration
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Database configuration with environment variables for production
database_url = os.environ.get('DATABASE_URL')
if database_url:
    # Production: Use environment variable (Render, Railway, etc.)
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    print("🔗 Using production database")
else:
    # Development: Try PostgreSQL first, fallback to SQLite
    try:
        app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Aryan2006%@localhost/dev_blog_db'
        print("🔗 Using local PostgreSQL")
    except Exception as e:
        print(f"PostgreSQL connection failed, using SQLite fallback: {e}")
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
        print("🔗 Using SQLite fallback")

db = SQLAlchemy(app)

# Configure logging
logging.basicConfig(level=logging.INFO)


# --- 2. Define the Database Models (The Blueprints) ---

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=True)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content_markdown = db.Column(db.Text, nullable=False)
    content_html = db.Column(db.Text, nullable=False)

    # This column automatically records the creation time on the database server.
    timestamp = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    # This links every post to a specific author in the 'user' table.
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    # This "magic" relationship lets us easily access the author of a post (post.author)
    # and all posts for a user (user.posts).
    author = db.relationship('User', backref=db.backref('posts', lazy=True))


# --- 3. Define the API Endpoints ---

@app.route('/api/posts', methods=['GET'])
def get_posts():
    """Returns a list of all posts, newest first."""
    try:
        posts = Post.query.order_by(Post.timestamp.desc()).all()
        
        post_list = []
        for post in posts:
            # Create a safe excerpt that preserves markdown structure
            excerpt = post.content_markdown[:200] if post.content_markdown else ''
            if len(post.content_markdown or '') > 200:
                # Try to break at a sensible point (end of line or sentence)
                excerpt = excerpt.rsplit('\n', 1)[0] + '...'
            
            post_list.append({
                'id': post.id,
                'title': post.title or 'Untitled',
                'author': post.author.username if post.author else 'Unknown',
                'timestamp': post.timestamp.isoformat(),
                'excerpt': excerpt
            })

        return jsonify(post_list)
    except Exception as e:
        app.logger.error(f"Error fetching posts: {e}")
        return jsonify({'error': 'Failed to fetch posts', 'message': str(e)}), 500


@app.route('/api/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    """Returns the full content of a single post."""
    try:
        post = db.session.get(Post, post_id)
        if not post:
            return jsonify({'error': 'Post not found', 'message': f'No post with ID {post_id}'}), 404

        # Ensure we have both markdown and HTML content
        content_markdown = post.content_markdown or ''
        content_html = post.content_html
        
        # If HTML is missing or empty, regenerate it from markdown
        if not content_html and content_markdown:
            content_html = markdown2.markdown(
                content_markdown,
                extras=[
                    'fenced-code-blocks',
                    'code-friendly',
                    'cuddled-lists',
                    'tables'
                ]
            )

        # Serialize the object into a dictionary for the JSON response
        post_data = {
            'id': post.id,
            'title': post.title or 'Untitled',
            'content_markdown': content_markdown,
            'content_html': content_html,
            'author': post.author.username if post.author else 'Unknown',
            'timestamp': post.timestamp.isoformat()
        }

        return jsonify(post_data)
    except Exception as e:
        app.logger.error(f"Error fetching post {post_id}: {e}")
        return jsonify({'error': 'Failed to fetch post', 'message': str(e)}), 500


@app.route('/api/posts', methods=['POST'])
def create_post():
    """Creates a new blog post from incoming JSON data."""
    try:
        data = request.get_json()

        # Enhanced validation
        if not data:
            return jsonify({'error': 'No data provided', 'message': 'Request body must contain JSON data'}), 400
        
        title = data.get('title', '').strip()
        content_markdown = data.get('content_markdown', '').strip()
        
        if not title:
            return jsonify({'error': 'Title required', 'message': 'Post title cannot be empty'}), 400
        if not content_markdown:
            return jsonify({'error': 'Content required', 'message': 'Post content cannot be empty'}), 400

        # Convert the incoming Markdown content to HTML using extras that support
        # fenced code blocks and preserve code formatting so highlight.js can work.
        try:
            content_html = markdown2.markdown(
                content_markdown,
                extras=[
                    'fenced-code-blocks',
                    'code-friendly',
                    'cuddled-lists',
                    'tables',
                    'break-on-newline'
                ]
            )
        except Exception as e:
            app.logger.error(f"Markdown conversion failed: {e}")
            return jsonify({'error': 'Markdown conversion failed', 'message': str(e)}), 400

        # Get or create default author
        author = db.session.get(User, 1)
        if not author:
            author = User(username='aryan')
            db.session.add(author)
            db.session.flush()  # Get the ID without committing

        # Create a new Post object from our model.
        new_post = Post(
            title=title,
            content_markdown=content_markdown,
            content_html=content_html,
            author_id=author.id
        )

        db.session.add(new_post)
        db.session.commit()

        return jsonify({
            'message': 'Post created successfully', 
            'post_id': new_post.id,
            'title': new_post.title
        }), 201
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error creating post: {e}")
        return jsonify({'error': 'Failed to create post', 'message': str(e)}), 500


# frontend routes

@app.route('/')
def serve_app():
    """Serves the main public-facing blog page."""
    return render_template('index.html')


@app.route('/admin')
def admin_panel():
    """Serves the private admin dashboard for creating posts."""
    return render_template('admin.html')



@app.route('/<path:path>')
def serve_static_paths(path):
    return render_template('index.html')



# Initialize database tables
def init_db():
    """Initialize database tables - works in both dev and production"""
    try:
        with app.app_context():
            db.create_all()
            
            # Test database connection
            try:
                db.session.execute(db.select(db.func.count(Post.id))).scalar()
                print("✅ Database connected successfully")
            except Exception as e:
                print(f"⚠️ Database connection test failed: {e}")
                print("💡 The app will still start, but you may need to check your database setup")
                
    except Exception as e:
        print(f"❌ Failed to initialize database: {e}")
        print("💡 Trying to continue with potentially incomplete setup...")

# Initialize database on import (works for both dev and production)
init_db()

if __name__ == '__main__':
    # Development server only
    print("🚀 Starting Flask development server...")
    print("📝 Admin panel: http://127.0.0.1:5000/admin")
    print("🌐 Blog: http://127.0.0.1:5000/")
    print("⚠️  This is a development server. Do not use in production!")
    
    app.run(debug=True, host='127.0.0.1', port=5000)

# WSGI entry point for production servers (Gunicorn, etc.)
# This is what production servers will use
if __name__ != '__main__':
    # Production mode
    app.config['DEBUG'] = False

