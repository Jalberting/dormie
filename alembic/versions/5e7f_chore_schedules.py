"""Allow chore schedules to span selected weekdays and daily repeats."""
from alembic import op
import sqlalchemy as sa

revision = "5e7f_chore_schedules"
down_revision = "4d6e_mysql_guards"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    dialect = bind.dialect.name
    if dialect == "sqlite":
        for name in ("assignment_due_insert", "assignment_due_update", "chore_due_history", "week_dates_history"):
            op.execute(f"DROP TRIGGER IF EXISTS {name}")
    if dialect == "mysql":
        for name in ("assignment_due_insert", "assignment_due_update", "chore_due_history", "week_dates_history"):
            op.execute(f"DROP TRIGGER IF EXISTS {name}")
    columns = {c["name"] for c in sa.inspect(bind).get_columns("chore")}
    if "schedule" not in columns:
        op.add_column("chore", sa.Column("schedule", sa.String(length=10), nullable=False, server_default="weekly"))
    if "weekdays" not in columns:
        op.add_column("chore", sa.Column("weekdays", sa.JSON(), nullable=True))
    rows = bind.execute(sa.text("SELECT chore_id, due_weekday FROM chore")).all()
    for chore_id, weekday in rows:
        bind.execute(sa.text("UPDATE chore SET weekdays=COALESCE(weekdays, :days) WHERE chore_id=:id"), {"days": f"[{weekday}]", "id": chore_id})
    # Existing rows are backfilled above. SQLite can't tighten an added column
    # without rebuilding a table referenced by assignment/rating foreign keys.
    inspector = sa.inspect(bind)
    unique_name = next((c["name"] for c in inspector.get_unique_constraints("assignment") if c["column_names"] == ["chore_id", "week_id"]), None)
    if unique_name:
        with op.batch_alter_table("assignment") as batch:
            batch.drop_constraint(unique_name, type_="unique")
    elif dialect == "sqlite":
        with op.batch_alter_table("assignment", naming_convention={"uq": "uq_%(table_name)s_%(column_0_name)s_%(column_1_name)s"}, table_args=(
            sa.CheckConstraint("workload_points BETWEEN 1 AND 5"),
            sa.CheckConstraint("status IN ('pending','completed')"),
            sa.CheckConstraint("(status = 'completed' AND completed_at IS NOT NULL) OR (status = 'pending' AND completed_at IS NULL)"),
        )) as batch:
            batch.drop_constraint("uq_assignment_chore_id_week_id", type_="unique")
    if dialect == "sqlite":
        for operation in ("INSERT", "UPDATE"):
            op.execute(f"""CREATE TRIGGER assignment_due_{operation.lower()} BEFORE {operation} ON assignment
            FOR EACH ROW WHEN NOT EXISTS (SELECT 1 FROM week w WHERE w.week_id=NEW.week_id AND NEW.due_date BETWEEN w.start_date AND w.end_date)
            BEGIN SELECT RAISE(ABORT, 'Assignment due date must be within its week'); END""")
        op.execute("""CREATE TRIGGER chore_due_history BEFORE UPDATE OF due_weekday, weekdays, schedule ON chore
        FOR EACH ROW WHEN (NEW.due_weekday != OLD.due_weekday OR NEW.weekdays != OLD.weekdays OR NEW.schedule != OLD.schedule)
        AND EXISTS (SELECT 1 FROM assignment WHERE chore_id=OLD.chore_id)
        BEGIN SELECT RAISE(ABORT, 'Retire chores to change historical schedules'); END""")
        op.execute("""CREATE TRIGGER week_dates_history BEFORE UPDATE OF start_date, end_date ON week
        FOR EACH ROW WHEN (NEW.start_date != OLD.start_date OR NEW.end_date != OLD.end_date) AND EXISTS (SELECT 1 FROM assignment WHERE week_id=OLD.week_id)
        BEGIN SELECT RAISE(ABORT, 'Assigned week dates are immutable'); END""")
    elif dialect == "mysql":
        for operation in ("INSERT", "UPDATE"):
            op.execute(f"""CREATE TRIGGER assignment_due_{operation.lower()} BEFORE {operation} ON assignment FOR EACH ROW
            BEGIN IF NOT EXISTS (SELECT 1 FROM week w WHERE w.week_id=NEW.week_id AND NEW.due_date BETWEEN w.start_date AND w.end_date) THEN
            SIGNAL SQLSTATE '23000' SET MESSAGE_TEXT='Assignment due date must be within its week'; END IF; END""")
        op.execute("""CREATE TRIGGER chore_due_history BEFORE UPDATE ON chore FOR EACH ROW
        BEGIN IF (NEW.due_weekday != OLD.due_weekday OR NEW.weekdays != OLD.weekdays OR NEW.schedule != OLD.schedule)
        AND EXISTS (SELECT 1 FROM assignment WHERE chore_id=OLD.chore_id) THEN
        SIGNAL SQLSTATE '23000' SET MESSAGE_TEXT='Retire chores to change historical schedules'; END IF; END""")
        op.execute("""CREATE TRIGGER week_dates_history BEFORE UPDATE ON week FOR EACH ROW
        BEGIN IF (NEW.start_date != OLD.start_date OR NEW.end_date != OLD.end_date) AND EXISTS (SELECT 1 FROM assignment WHERE week_id=OLD.week_id) THEN
        SIGNAL SQLSTATE '23000' SET MESSAGE_TEXT='Assigned week dates are immutable'; END IF; END""")


def downgrade():
    raise RuntimeError("Chore schedule migration is irreversible after repeated assignments are created.")
