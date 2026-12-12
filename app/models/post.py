from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
from sqlalchemy import Text, String, DateTime, func
from datetime import datetime

class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

if __name__ == "__main__":
    from app.core.database import engine
    Base.metadata.create_all(engine)