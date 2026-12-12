from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.post import SqlPostRepository
from app.schemas.post import PostCreate, PostRead
from app.services.post import PostRepository, PostService

router = APIRouter(prefix="/posts", tags=["posts"])

def get_post_repo(db: Session = Depends(get_db)) -> PostRepository:
    return SqlPostRepository(db)

def get_post_service(repo: PostRepository = Depends(get_post_repo)) -> PostService:
    return PostService(repo)

@router.post("", response_model=PostRead, status_code=201)
def create_post(data: PostCreate, service: PostService = Depends(get_post_service)):
    try:
        return service.create(data.title, data.content)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

@router.get("", response_model=list[PostRead])
def list_all(service: PostService = Depends(get_post_service)):
    return service.list_all()

@router.get("/{post_id}", response_model=PostRead)
def get_post(post_id:int, service: PostService = Depends(get_post_service)):
    post = service.get(post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return post