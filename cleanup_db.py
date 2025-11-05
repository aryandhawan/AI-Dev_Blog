#!/usr/bin/env python3
"""
Database cleanup script - removes all test posts before deployment
"""

from app import app, db, Post, User

def clear_all_posts():
    """Remove all posts from the database"""
    with app.app_context():
        try:
            # Count existing posts
            post_count = db.session.query(Post).count()
            print(f"📊 Found {post_count} posts in database")
            
            if post_count == 0:
                print("✅ Database is already clean!")
                return
            
            # Delete all posts
            deleted_count = db.session.query(Post).delete()
            db.session.commit()
            
            print(f"🗑️  Deleted {deleted_count} test posts successfully!")
            print("✅ Database is now clean and ready for production!")
            
        except Exception as e:
            print(f"❌ Error cleaning database: {e}")
            db.session.rollback()

if __name__ == "__main__":
    print("🧹 Cleaning up test posts before deployment...")
    clear_all_posts()
    print("🚀 Ready for fresh deployment!")