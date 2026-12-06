"""Bind mentor records to their authenticated user identity."""
from alembic import op
import sqlalchemy as sa

revision = '0003_mentor_user_identity'
down_revision = '0002_assessment_results'
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    columns = {column['name'] for column in inspector.get_columns('mentors')}
    if 'user_id' not in columns:
        with op.batch_alter_table('mentors', recreate='always') as batch:
            batch.add_column(sa.Column('user_id', sa.Integer(), nullable=True))
            batch.create_foreign_key('fk_mentors_user_id', 'users', ['user_id'], ['id'])
            batch.create_unique_constraint('uq_mentors_user_id', ['user_id'])


def downgrade():
    with op.batch_alter_table('mentors', recreate='always') as batch:
        batch.drop_constraint('uq_mentors_user_id', type_='unique')
        batch.drop_constraint('fk_mentors_user_id', type_='foreignkey')
        batch.drop_column('user_id')
