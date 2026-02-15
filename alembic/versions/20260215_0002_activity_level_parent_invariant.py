from typing import Sequence, Union

from alembic import op

revision: str = "20260215_0002"
down_revision: Union[str, Sequence[str], None] = "20260215_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE OR REPLACE FUNCTION validate_activity_hierarchy()
        RETURNS trigger
        AS $$
        DECLARE
            parent_level integer;
        BEGIN
            IF NEW.parent_id IS NULL THEN
                IF NEW.level <> 1 THEN
                    RAISE EXCEPTION 'Root activity level must be 1';
                END IF;
            ELSE
                SELECT level INTO parent_level
                FROM activities
                WHERE id = NEW.parent_id
                FOR SHARE;

                IF parent_level IS NULL THEN
                    RAISE EXCEPTION 'Parent activity % does not exist', NEW.parent_id;
                END IF;

                IF NEW.id IS NOT NULL AND NEW.parent_id = NEW.id THEN
                    RAISE EXCEPTION 'Activity cannot reference itself as parent';
                END IF;

                IF NEW.level <> parent_level + 1 THEN
                    RAISE EXCEPTION 'Activity level must equal parent level + 1';
                END IF;
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_validate_activity_hierarchy
        BEFORE INSERT OR UPDATE OF parent_id, level ON activities
        FOR EACH ROW
        EXECUTE FUNCTION validate_activity_hierarchy();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_validate_activity_hierarchy ON activities;")
    op.execute("DROP FUNCTION IF EXISTS validate_activity_hierarchy();")
