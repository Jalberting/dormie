"""Clear legacy single-weekday defaults from chore schedules."""
from alembic import op
import sqlalchemy as sa

revision = "6a8f_clear_legacy_days"
down_revision = "5e7f_chore_schedules"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        op.execute("DROP TRIGGER IF EXISTS chore_due_history")
    elif bind.dialect.name == "mysql":
        op.execute("DROP TRIGGER IF EXISTS chore_due_history")
    bind.execute(sa.text("UPDATE chore SET weekdays='[]'"))


def downgrade():
    pass
