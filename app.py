from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
import markdown2
import os


app = Flask(__name__, template_folder='templates')

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Aryan2006%@localhost/dev_blog_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db = SQLAlchemy(app)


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
    posts = Post.query.order_by(Post.timestamp.desc()).all()

    post_list = []
    for post in posts:
        post_list.append({
            'id': post.id,
            'title': post.title,
            'author': post.author.username,
            'timestamp': post.timestamp.isoformat(),  # Convert datetime to a standard string
            'excerpt': (post.content_markdown[:200] + '...') if len(
                post.content_markdown) > 200 else post.content_markdown
        })

    return jsonify(post_list)


@app.route('/api/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    """Returns the full content of a single post."""
    post = Post.query.get_or_404(post_id)

    # Serialize the object into a dictionary for the JSON response
    post_data = {
        'id': post.id,
        'title': post.title,
        'content_html': post.content_html,
        'author': post.author.username,
        'timestamp': post.timestamp.isoformat()
    }

    return jsonify(post_data)


@app.route('/api/posts', methods=['POST'])
def create_post():
    """Creates a new blog post from incoming JSON data."""
    data = request.get_json()

    # Basic validation
    if not data or not data.get('title') or not data.get('content_markdown'):
        return jsonify({'message': 'Title and content are required'}), 400

    # Convert the incoming Markdown content to HTML.
    content_html = markdown2.markdown(data['content_markdown'])

    # For the MVP, we assign every post to a default user (ID = 1).
    # This logic robustly creates the user if it doesn't exist yet.
    author = User.query.get(1)
    if not author:
        author = User(id=1, username='aryan')
        db.session.add(author)
        db.session.commit()

    # Create a new Post object from our model.
    new_post = Post(
        title=data['title'],
        content_markdown=data['content_markdown'],
        content_html=content_html,
        author_id=author.id
    )

    db.session.add(new_post)
    db.session.commit()

    # Return a success message with the 201 Created status code.
    return jsonify({'message': 'Post created successfully', 'post_id': new_post.id}), 201


# --- 4. Routes to Serve the Frontend Application ---

@app.route('/')
def serve_app():
    """Serves the main public-facing blog page."""
    return render_template('index.html')


@app.route('/admin')
def admin_panel():
    """Serves the private admin dashboard for creating posts."""
    return render_template('admin.html')


# It ensures that if a user reloads on a URL like /#about, Flask still serves the main app.
@app.route('/<path:path>')
def serve_static_paths(path):
    return render_template('index.html')


# --- 5. Run the Application ---
if __name__ == '__main__':
    # This block creates the database tables based on your models
    # the first time you run the app.
    with app.app_context():
        db.create_all()

    app.run(debug=True)
