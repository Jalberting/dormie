"""Store resident removal votes."""
from alembic import op
import sqlalchemy as sa

revision = "7b9c_resident_removal_votes"
down_revision = "6a8f_clear_legacy_days"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "resident_removal_vote",
        sa.Column("vote_id", sa.Integer(), primary_key=True),
        sa.Column("target_resident_id", sa.Integer(), sa.ForeignKey("resident.resident_id", ondelete="CASCADE"), nullable=False),
        sa.Column("voter_resident_id", sa.Integer(), sa.ForeignKey("resident.resident_id", ondelete="CASCADE"), nullable=False),
        sa.CheckConstraint("target_resident_id != voter_resident_id"),
        sa.UniqueConstraint("target_resident_id", "voter_resident_id"),
    )
    op.create_index("ix_resident_removal_vote_target_resident_id", "resident_removal_vote", ["target_resident_id"])
    op.create_index("ix_resident_removal_vote_voter_resident_id", "resident_removal_vote", ["voter_resident_id"])


def downgrade():
    op.drop_table("resident_removal_vote")
