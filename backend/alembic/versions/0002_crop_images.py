"""Store uploaded crop photos in the database for ephemeral deployments."""
from alembic import op
from sqlalchemy import Column, ForeignKey, Integer, LargeBinary, String, inspect

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    # Revision 0001 uses metadata.create_all, so fresh databases already have
    # this table. Existing databases need it added here.
    if "crop_images" not in inspect(op.get_bind()).get_table_names():
        op.create_table(
            "crop_images",
            Column("analysis_id", Integer, ForeignKey("crop_analyses.id", ondelete="CASCADE"), primary_key=True),
            Column("mime_type", String(30), nullable=False),
            Column("content", LargeBinary, nullable=False),
        )


def downgrade():
    if "crop_images" in inspect(op.get_bind()).get_table_names():
        op.drop_table("crop_images")
