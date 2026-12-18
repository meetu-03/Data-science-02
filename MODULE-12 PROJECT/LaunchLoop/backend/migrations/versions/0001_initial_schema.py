"""Create initial LexiPulse relational schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-07
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False, server_default="user"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_role", "users", ["role"], unique=False)

    op.create_table(
        "words",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("word", sa.String(length=120), nullable=False),
        sa.Column("phonetic", sa.String(length=120), nullable=True),
        sa.Column("audio_url", sa.String(length=500), nullable=True),
        sa.Column("source", sa.String(length=255), nullable=False),
        sa.Column("raw_payload", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("word", name="uq_words_word"),
    )
    op.create_index("ix_words_word", "words", ["word"], unique=True)

    op.create_table(
        "meanings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("word_id", sa.Integer(), nullable=False),
        sa.Column("part_of_speech", sa.String(length=64), nullable=False),
        sa.ForeignKeyConstraint(["word_id"], ["words.id"], name="fk_meanings_word_id", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_meanings_word_id", "meanings", ["word_id"], unique=False)

    op.create_table(
        "definitions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("meaning_id", sa.Integer(), nullable=False),
        sa.Column("definition_text", sa.Text(), nullable=False),
        sa.Column("example_text", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["meaning_id"], ["meanings.id"], name="fk_definitions_meaning_id", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_definitions_meaning_id", "definitions", ["meaning_id"], unique=False)

    op.create_table(
        "synonyms",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("definition_id", sa.Integer(), nullable=False),
        sa.Column("synonym_word", sa.String(length=120), nullable=False),
        sa.ForeignKeyConstraint(["definition_id"], ["definitions.id"], name="fk_synonyms_definition_id", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_synonyms_definition_id", "synonyms", ["definition_id"], unique=False)
    op.create_index("ix_synonyms_synonym_word", "synonyms", ["synonym_word"], unique=False)

    op.create_table(
        "antonyms",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("definition_id", sa.Integer(), nullable=False),
        sa.Column("antonym_word", sa.String(length=120), nullable=False),
        sa.ForeignKeyConstraint(["definition_id"], ["definitions.id"], name="fk_antonyms_definition_id", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_antonyms_definition_id", "antonyms", ["definition_id"], unique=False)
    op.create_index("ix_antonyms_antonym_word", "antonyms", ["antonym_word"], unique=False)

    op.create_table(
        "search_history",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("word_id", sa.Integer(), nullable=False),
        sa.Column("searched_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_search_history_user_id", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["word_id"], ["words.id"], name="fk_search_history_word_id", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "word_id", name="uq_search_history_user_word"),
    )
    op.create_index("ix_search_history_user_id", "search_history", ["user_id"], unique=False)
    op.create_index("ix_search_history_word_id", "search_history", ["word_id"], unique=False)
    op.create_index("ix_search_history_searched_at", "search_history", ["searched_at"], unique=False)

    op.create_table(
        "api_cache",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("search_term", sa.String(length=120), nullable=False),
        sa.Column("response_payload", sa.JSON(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("search_term", name="uq_api_cache_search_term"),
    )
    op.create_index("ix_api_cache_search_term", "api_cache", ["search_term"], unique=True)
    op.create_index("ix_api_cache_expires_at", "api_cache", ["expires_at"], unique=False)


def downgrade() -> None:
    op.drop_table("api_cache")
    op.drop_table("search_history")
    op.drop_table("antonyms")
    op.drop_table("synonyms")
    op.drop_table("definitions")
    op.drop_table("meanings")
    op.drop_table("words")
    op.drop_table("users")
