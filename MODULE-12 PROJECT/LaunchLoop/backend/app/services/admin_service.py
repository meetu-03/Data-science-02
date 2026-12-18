"""Admin management service."""
from sqlalchemy.orm import Session
from app.middleware.errors import AppError
from app.repositories.user_repository import UserRepository
from app.repositories.word_repository import WordRepository
from app.schemas.admin import AdminUserItem, AdminWordItem, PaginatedAdminUsers, PaginatedAdminWords


class AdminService:
    def __init__(self, user_repo: UserRepository, word_repo: WordRepository) -> None:
        self.user_repo = user_repo
        self.word_repo = word_repo

    def list_users(self, db: Session, page: int, limit: int) -> PaginatedAdminUsers:
        users, total = self.user_repo.list_paginated(db, page=page, limit=limit)
        return PaginatedAdminUsers(
            items=[AdminUserItem.model_validate(u) for u in users],
            total=total,
            page=page,
            limit=limit,
        )

    def list_words(self, db: Session, page: int, limit: int) -> PaginatedAdminWords:
        words, total = self.word_repo.list_paginated(db, page=page, limit=limit)
        return PaginatedAdminWords(
            items=[AdminWordItem.model_validate(w) for w in words],
            total=total,
            page=page,
            limit=limit,
        )

    def delete_word(self, db: Session, word_id: int) -> None:
        deleted = self.word_repo.delete_by_id(db, word_id=word_id)
        if not deleted:
            raise AppError(
                status_code=404,
                code="WORD_NOT_FOUND",
                message="Dictionary word entry not found.",
            )
