"""Initial schema.

Revision ID: 0001
Revises:
"""
from alembic import op
from app.database.session import Base
from app.database import models  # noqa: F401

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    Base.metadata.create_all(bind=op.get_bind())


def downgrade():
    Base.metadata.drop_all(bind=op.get_bind())

