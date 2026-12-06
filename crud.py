from sqlalchemy.orm import Session
from fastapi import HTTPException
from models import Post, Comment


def get_posts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Post).order_by(Post.id.desc()).offset(skip).limit(limit).all()


def get_post(db: Session, post_id: int):
    post = db.query(Post).filter(Post.id == post_id).first()

    if not post:
        raise HTTPException(status_code=404, detail="Публикация не найдена")

    return post


def get_comments_by_post(db: Session, post_id: int):
    return db.query(Comment).filter(Comment.post_id == post_id).all()


def search_posts(db: Session, query: str):
    return db.query(Post).filter(
        Post.title.ilike(f"%{query}%") |
        Post.content.ilike(f"%{query}%")
    ).all()


def get_posts_by_user(db: Session, username: str):
    return db.query(Post).filter(Post.author == username).all()


def create_post(db: Session, title: str, content: str, author: str):
    post = Post(title=title, content=content, author=author)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post_id: int):
    post = get_post(db, post_id)
    db.delete(post)
    db.commit()
    return post


def add_comment(db: Session, post_id: int, content: str, author: str):
    get_post(db, post_id)

    comment = Comment(
        post_id=post_id,
        content=content,
        author=author
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment