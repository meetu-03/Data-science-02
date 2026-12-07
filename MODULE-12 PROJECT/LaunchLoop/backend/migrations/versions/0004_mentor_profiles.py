"""Add editable mentor profile information."""
from alembic import op
import sqlalchemy as sa

revision = '0004_mentor_profiles'
down_revision = '0003_mentor_user_identity'
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    columns = {column['name'] for column in inspector.get_columns('mentors')}
    if {'bio', 'expertise', 'experience_years'} - columns:
        with op.batch_alter_table('mentors') as batch:
            if 'bio' not in columns:
                batch.add_column(sa.Column('bio', sa.Text(), nullable=False, server_default=''))
            if 'expertise' not in columns:
                batch.add_column(sa.Column('expertise', sa.String(length=500), nullable=False, server_default=''))
            if 'experience_years' not in columns:
                batch.add_column(sa.Column('experience_years', sa.Integer(), nullable=False, server_default='0'))


def downgrade():
    with op.batch_alter_table('mentors', recreate='always') as batch:
        batch.drop_column('experience_years')
        batch.drop_column('expertise')
        batch.drop_column('bio')
