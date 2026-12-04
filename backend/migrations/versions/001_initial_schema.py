"""Initial database schema.

Revision ID: 001_initial_schema
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create initial tables."""
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')

    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('username', sa.String(50), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(255)),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('username'),
    )
    op.create_index('ix_user_email_active', 'users', ['email', 'is_active'])

    op.create_table(
        'disease_metadata',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('disease_name', sa.String(255), nullable=False),
        sa.Column('plant_type', sa.String(100), nullable=False),
        sa.Column('description', sa.Text()),
        sa.Column('symptoms', sa.Text()),
        sa.Column('prevention', sa.Text()),
        sa.Column('treatment', sa.Text()),
        sa.Column('severity', sa.String(50)),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('disease_name'),
    )
    op.create_index('ix_disease_plant', 'disease_metadata', ['plant_type'])

    op.create_table(
        'predictions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('disease_id', postgresql.UUID(as_uuid=True)),
        sa.Column('predicted_disease', sa.String(255), nullable=False),
        sa.Column('confidence_score', sa.Float(), nullable=False),
        sa.Column('top_5_predictions', sa.Text()),
        sa.Column('image_hash', sa.String(64), nullable=False),
        sa.Column('image_filename', sa.String(255)),
        sa.Column('image_url', sa.String(255)),
        sa.Column('inference_time_ms', sa.Float()),
        sa.Column('cached', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['disease_id'], ['disease_metadata.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_prediction_user_created', 'predictions', ['user_id', 'created_at'])
    op.create_index('ix_prediction_disease_created', 'predictions', ['predicted_disease', 'created_at'])
    op.create_index('ix_prediction_image_hash', 'predictions', ['image_hash'])

    op.create_table(
        'upload_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('filename', sa.String(255), nullable=False),
        sa.Column('file_size', sa.Integer()),
        sa.Column('file_type', sa.String(50)),
        sa.Column('upload_status', sa.String(50)),
        sa.Column('prediction_id', postgresql.UUID(as_uuid=True)),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['prediction_id'], ['predictions.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_upload_user_created', 'upload_history', ['user_id', 'created_at'])

    op.create_table(
        'api_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True)),
        sa.Column('method', sa.String(10), nullable=False),
        sa.Column('endpoint', sa.String(255), nullable=False),
        sa.Column('status_code', sa.Integer()),
        sa.Column('response_time_ms', sa.Float()),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_log_user_created', 'api_logs', ['user_id', 'created_at'])
    op.create_index('ix_log_endpoint_created', 'api_logs', ['endpoint', 'created_at'])


def downgrade() -> None:
    """Drop all tables."""
    op.drop_table('api_logs')
    op.drop_table('upload_history')
    op.drop_table('predictions')
    op.drop_table('disease_metadata')
    op.drop_table('users')
