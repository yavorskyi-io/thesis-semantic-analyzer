"""create initial tables

Revision ID: 7de5b1890e36
Revises: 
Create Date: 2026-12-27 19:15:41.905876
"""
from typing import Sequence, Union

import pgvector.sqlalchemy
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = '7de5b1890e36'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.create_table('thesis_topics',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('title', sa.String(length=500), nullable=False),
    sa.Column('abstract', sa.Text(), nullable=True),
    sa.Column('keywords', postgresql.ARRAY(sa.String(length=100)), server_default='{}', nullable=False),
    sa.Column('year', sa.Integer(), nullable=False),
    sa.Column('student_name', sa.String(length=255), nullable=True),
    sa.Column('supervisor_name', sa.String(length=255), nullable=True),
    sa.Column('specialty', sa.String(length=128), nullable=True),
    sa.Column('source_file_path', sa.String(length=512), nullable=True),
    sa.Column('embedding', pgvector.sqlalchemy.vector.VECTOR(dim=768), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_thesis_topics_embedding_hnsw', 'thesis_topics', ['embedding'], unique=False, postgresql_using='hnsw', postgresql_with={'m': 16, 'ef_construction': 64}, postgresql_ops={'embedding': 'vector_cosine_ops'})
    op.create_index(op.f('ix_thesis_topics_supervisor_name'), 'thesis_topics', ['supervisor_name'], unique=False)
    op.create_index('ix_thesis_topics_title_trgm', 'thesis_topics', ['title'], unique=False, postgresql_using='gin', postgresql_ops={'title': 'gin_trgm_ops'})
    op.create_index(op.f('ix_thesis_topics_year'), 'thesis_topics', ['year'], unique=False)
    op.create_table('users',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('full_name', sa.String(length=255), nullable=False),
    sa.Column('password_hash', sa.String(length=255), nullable=False),
    sa.Column('role', sa.String(length=32), server_default='reviewer', nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("role IN ('admin', 'reviewer')", name='ck_users_role'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_table('check_history',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('user_id', sa.UUID(), nullable=True),
    sa.Column('check_type', sa.String(length=32), nullable=False),
    sa.Column('query_title', sa.String(length=500), nullable=True),
    sa.Column('max_similarity', sa.Float(), nullable=True),
    sa.Column('uniqueness_score', sa.Float(), nullable=True),
    sa.Column('status', sa.String(length=32), nullable=True),
    sa.Column('details', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("check_type IN ('single_topic', 'batch', 'document_compare')", name='ck_check_history_type'),
    sa.CheckConstraint("status IS NULL OR status IN ('unique', 'moderate', 'high_risk')", name='ck_check_history_status'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_check_history_check_type'), 'check_history', ['check_type'], unique=False)
    op.create_index(op.f('ix_check_history_created_at'), 'check_history', ['created_at'], unique=False)
    op.create_index(op.f('ix_check_history_user_id'), 'check_history', ['user_id'], unique=False)
    op.create_table('document_chunks',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('thesis_id', sa.UUID(), nullable=False),
    sa.Column('section_name', sa.String(length=255), nullable=True),
    sa.Column('chunk_index', sa.Integer(), nullable=False),
    sa.Column('content', sa.Text(), nullable=False),
    sa.Column('embedding', pgvector.sqlalchemy.vector.VECTOR(dim=768), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['thesis_id'], ['thesis_topics.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('thesis_id', 'chunk_index', name='uq_document_chunks_thesis_chunk')
    )
    op.create_index('ix_document_chunks_embedding_hnsw', 'document_chunks', ['embedding'], unique=False, postgresql_using='hnsw', postgresql_with={'m': 16, 'ef_construction': 64}, postgresql_ops={'embedding': 'vector_cosine_ops'})
    op.create_index(op.f('ix_document_chunks_thesis_id'), 'document_chunks', ['thesis_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_document_chunks_thesis_id'), table_name='document_chunks')
    op.drop_index('ix_document_chunks_embedding_hnsw', table_name='document_chunks', postgresql_using='hnsw', postgresql_with={'m': 16, 'ef_construction': 64}, postgresql_ops={'embedding': 'vector_cosine_ops'})
    op.drop_table('document_chunks')
    op.drop_index(op.f('ix_check_history_user_id'), table_name='check_history')
    op.drop_index(op.f('ix_check_history_created_at'), table_name='check_history')
    op.drop_index(op.f('ix_check_history_check_type'), table_name='check_history')
    op.drop_table('check_history')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
    op.drop_index(op.f('ix_thesis_topics_year'), table_name='thesis_topics')
    op.drop_index('ix_thesis_topics_title_trgm', table_name='thesis_topics', postgresql_using='gin', postgresql_ops={'title': 'gin_trgm_ops'})
    op.drop_index(op.f('ix_thesis_topics_supervisor_name'), table_name='thesis_topics')
    op.drop_index('ix_thesis_topics_embedding_hnsw', table_name='thesis_topics', postgresql_using='hnsw', postgresql_with={'m': 16, 'ef_construction': 64}, postgresql_ops={'embedding': 'vector_cosine_ops'})
    op.drop_table('thesis_topics')
