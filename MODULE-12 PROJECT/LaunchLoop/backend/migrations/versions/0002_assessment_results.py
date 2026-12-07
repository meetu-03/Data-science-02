"""Persist normalized assessment answers, results and skill scores."""
from alembic import op
import sqlalchemy as sa

revision = '0002_assessment_results'
down_revision = '0001_launchloop_schema'
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    existing_columns = {column['name'] for column in inspector.get_columns('questions')}
    foreign_keys = {fk.get('name') for fk in inspector.get_foreign_keys('questions')}
    missing_columns = {'module_id', 'topic', 'skill_id', 'time_limit'} - existing_columns
    missing_fks = {'fk_questions_module_id', 'fk_questions_skill_id'} - foreign_keys
    if missing_columns or (op.get_bind().dialect.name == 'sqlite' and missing_fks):
        with op.batch_alter_table('questions') as batch:
            if 'module_id' not in existing_columns:
                batch.add_column(sa.Column('module_id', sa.Integer(), nullable=True))
            if 'topic' not in existing_columns:
                batch.add_column(sa.Column('topic', sa.String(length=120), nullable=False, server_default='General'))
            if 'skill_id' not in existing_columns:
                batch.add_column(sa.Column('skill_id', sa.Integer(), nullable=True))
            if 'time_limit' not in existing_columns:
                batch.add_column(sa.Column('time_limit', sa.Integer(), nullable=False, server_default='120'))
            if 'fk_questions_module_id' not in foreign_keys:
                batch.create_foreign_key('fk_questions_module_id', 'course_modules', ['module_id'], ['id'])
            if 'fk_questions_skill_id' not in foreign_keys:
                batch.create_foreign_key('fk_questions_skill_id', 'skills', ['skill_id'], ['id'])
    if not inspector.has_table('assessment_answers'):
        op.create_table(
        'assessment_answers',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('attempt_id', sa.Integer(), sa.ForeignKey('assessment_attempts.id'), nullable=False),
        sa.Column('question_id', sa.Integer(), sa.ForeignKey('questions.id'), nullable=False),
        sa.Column('answer', sa.Text(), nullable=False, server_default=''),
        sa.Column('is_correct', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column('marks_earned', sa.Integer(), nullable=False, server_default='0'),
        sa.UniqueConstraint('attempt_id', 'question_id'),
        )
    if not inspector.has_table('assessment_results'):
        op.create_table(
        'assessment_results',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('attempt_id', sa.Integer(), sa.ForeignKey('assessment_attempts.id'), nullable=False, unique=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('score', sa.Integer(), nullable=False),
        sa.Column('total', sa.Integer(), nullable=False),
        sa.Column('percentage', sa.Integer(), nullable=False),
        sa.Column('weak_topics', sa.Text(), nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        )
    if not inspector.has_table('skill_scores'):
        op.create_table(
        'skill_scores',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('result_id', sa.Integer(), sa.ForeignKey('assessment_results.id'), nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('skill_name', sa.String(length=120), nullable=False),
        sa.Column('score', sa.Integer(), nullable=False),
        sa.Column('total', sa.Integer(), nullable=False),
        )


def downgrade():
    op.drop_table('skill_scores')
    op.drop_table('assessment_results')
    op.drop_table('assessment_answers')
    op.drop_constraint('fk_questions_skill_id', 'questions', type_='foreignkey')
    op.drop_constraint('fk_questions_module_id', 'questions', type_='foreignkey')
    op.drop_column('questions', 'time_limit')
    op.drop_column('questions', 'skill_id')
    op.drop_column('questions', 'topic')
    op.drop_column('questions', 'module_id')
