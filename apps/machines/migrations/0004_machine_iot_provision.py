"""Setup codes for installer provisioning and reader last-seen tracking.

PostgreSQL-safe: drops stale setup_code indexes before adding the unique constraint
(failed partial deploys left machines_setup_code_*_like behind).
"""

import secrets

from django.db import migrations, models


def backfill_setup_codes(apps, schema_editor):
    """Raw SQL — historical Machine has no setup_code until state_operations run."""
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT id FROM machines
            WHERE setup_code IS NULL OR setup_code = ''
            """
        )
        machine_ids = [row[0] for row in cursor.fetchall()]

        for machine_id in machine_ids:
            for _ in range(32):
                code = secrets.token_hex(4).upper()
                cursor.execute(
                    "SELECT 1 FROM machines WHERE setup_code = %s LIMIT 1",
                    [code],
                )
                if cursor.fetchone():
                    continue
                cursor.execute(
                    "UPDATE machines SET setup_code = %s WHERE id = %s",
                    [code, machine_id],
                )
                break


def _table_columns(schema_editor, table):
    with schema_editor.connection.cursor() as cursor:
        return {
            col.name
            for col in schema_editor.connection.introspection.get_table_description(
                cursor, table
            )
        }


def drop_setup_code_indexes(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(
            """
            DO $$
            DECLARE idx record;
            BEGIN
              FOR idx IN
                SELECT indexname FROM pg_indexes
                WHERE tablename = 'machines'
                  AND indexname LIKE 'machines_setup_code%'
              LOOP
                EXECUTE format('DROP INDEX IF EXISTS %I', idx.indexname);
              END LOOP;
              ALTER TABLE machines DROP CONSTRAINT IF EXISTS machines_setup_code_key;
            END $$;
            """
        )


def apply_postgres_columns_and_unique(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(
            """
            ALTER TABLE machines
              ADD COLUMN IF NOT EXISTS last_iot_seen_at timestamptz NULL;
            ALTER TABLE machines
              ADD COLUMN IF NOT EXISTS setup_code varchar(12) NULL;
            """
        )
        cursor.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS machines_setup_code_uniq
            ON machines (setup_code)
            WHERE setup_code IS NOT NULL AND setup_code <> '';
            """
        )


def apply_sqlite_columns(apps, schema_editor):
    Machine = apps.get_model("machines", "Machine")
    table = Machine._meta.db_table
    existing = _table_columns(schema_editor, table)

    if "last_iot_seen_at" not in existing:
        field = models.DateTimeField(
            null=True,
            blank=True,
            help_text="Last successful IoT status poll or card consume from the reader.",
        )
        field.set_attributes_from_name("last_iot_seen_at")
        schema_editor.add_field(Machine, field)

    if "setup_code" not in existing:
        field = models.CharField(
            max_length=12,
            blank=True,
            null=True,
            help_text="One-time installer code for ESP32 provisioning (not shown to lab managers).",
        )
        field.set_attributes_from_name("setup_code")
        schema_editor.add_field(Machine, field)


def apply_sqlite_unique(apps, schema_editor):
    Machine = apps.get_model("machines", "Machine")
    old_field = models.CharField(max_length=12, blank=True, null=True)
    old_field.set_attributes_from_name("setup_code")
    new_field = models.CharField(
        max_length=12,
        blank=True,
        unique=True,
        db_index=True,
        help_text="One-time installer code for ESP32 provisioning (not shown to lab managers).",
    )
    new_field.set_attributes_from_name("setup_code")
    schema_editor.alter_field(Machine, old_field, new_field)


def forwards_database(apps, schema_editor):
    drop_setup_code_indexes(apps, schema_editor)
    if schema_editor.connection.vendor == "postgresql":
        apply_postgres_columns_and_unique(apps, schema_editor)
    else:
        apply_sqlite_columns(apps, schema_editor)
    backfill_setup_codes(apps, schema_editor)
    if schema_editor.connection.vendor != "postgresql":
        apply_sqlite_unique(apps, schema_editor)


def backwards_database(apps, schema_editor):
    Machine = apps.get_model("machines", "Machine")
    if schema_editor.connection.vendor == "postgresql":
        with schema_editor.connection.cursor() as cursor:
            cursor.execute("DROP INDEX IF EXISTS machines_setup_code_uniq;")
            cursor.execute(
                "ALTER TABLE machines DROP COLUMN IF EXISTS setup_code;"
            )
            cursor.execute(
                "ALTER TABLE machines DROP COLUMN IF EXISTS last_iot_seen_at;"
            )
        return
    for name in ("setup_code", "last_iot_seen_at"):
        field = Machine._meta.get_field(name)
        schema_editor.remove_field(Machine, field)


class Migration(migrations.Migration):

    dependencies = [
        ("machines", "0003_reservation_materials_and_tracking"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(forwards_database, backwards_database),
            ],
            state_operations=[
                migrations.AddField(
                    model_name="machine",
                    name="last_iot_seen_at",
                    field=models.DateTimeField(
                        blank=True,
                        help_text="Last successful IoT status poll or card consume from the reader.",
                        null=True,
                    ),
                ),
                migrations.AddField(
                    model_name="machine",
                    name="setup_code",
                    field=models.CharField(
                        blank=True,
                        db_index=True,
                        help_text="One-time installer code for ESP32 provisioning (not shown to lab managers).",
                        max_length=12,
                        unique=True,
                    ),
                ),
            ],
        ),
    ]
