from typing import Protocol

from app.models.post import Post

class PostRepository(Protocol):
    def add(self, title: str, content: str) -> Post: ...
    def get(self, post_id: int) -> Post | None: ...
    def list_all(self) -> list[Post]: ...


class PostService:
    def __init__(self, repo: PostRepository):
        self.repo = repo


    def create(self, title: str, content: str) -> Post:
        title = title.strip()
        if not title:
            raise ValueError('Title cannot be empty')

        content = content.strip()
        if not content:
            raise ValueError('Content cannot be empty')
        
        return self.repo.add(title.strip(), content.strip())


    def get(self, post_id: int) -> Post | None:
        return self.repo.get(post_id)


    def list_all(self) -> list[Post]:
        return self.repo.list_all()
