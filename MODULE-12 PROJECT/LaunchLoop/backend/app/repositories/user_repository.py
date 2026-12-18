"""User repository for database operations."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models.user import User


class UserRepository:
    def get_by_id(self, db: Session, user_id: int) -> User | None:
        return db.get(User, user_id)

    def get_by_email(self, db: Session, email: str) -> User | None:
        return db.scalar(select(User).where(User.email == email.lower().strip()))

    def create(self, db: Session, name: str, email: str, password_hash: str, role: str = "user") -> User:
        user = User(
            name=name.strip(),
            email=email.lower().strip(),
            password_hash=password_hash,
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def list_paginated(self, db: Session, page: int, limit: int) -> tuple[list[User], int]:
        total = db.scalar(select(func.count(User.id))) or 0
        offset = (page - 1) * limit
        items = list(
            db.scalars(select(User).order_by(User.created_at.desc(), User.id.desc()).offset(offset).limit(limit)).all()
        )
        return items, int(total)
