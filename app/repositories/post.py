from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.post import Post


class SqlPostRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, title: str, content: str) -> Post:
        post = Post(title=title, content=content)
        self.db.add(post)
        self.db.commit()
        self.db.refresh(post)
        return post


    def get(self, post_id: int) -> Post | None:
        return self.db.get(Post, post_id)


    def list_all(self) -> list[Post]:
        return self.db.scalars(select(Post)).all()