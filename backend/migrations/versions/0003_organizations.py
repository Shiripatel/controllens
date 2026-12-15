"""organizations (multi-tenancy)

Adds the Organization tenant and stamps users, engagements and the audit log with
it. Existing rows are moved into one default organization so a database created
before this migration keeps working.

Revision ID: 0003
Revises: 0002
"""
from alembic import op
import sqlalchemy as sa

revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None

DEFAULT_NAME = "ControlLens"
DEFAULT_SLUG = "controllens"


def upgrade():
    op.create_table(
        'organizations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('slug', sa.String(length=80), nullable=False),
        sa.Column('kind', sa.String(length=20), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('organizations', schema=None) as b:
        b.create_index(b.f('ix_organizations_slug'), ['slug'], unique=True)

    bind = op.get_bind()
    has_rows = bind.execute(sa.text("SELECT COUNT(*) FROM users")).scalar()

    # One organization to hold whatever is already in the database.
    default_id = None
    if has_rows:
        bind.execute(
            sa.text("INSERT INTO organizations (name, slug, kind, status, created_at) "
                    "VALUES (:n, :s, 'firm', 'active', CURRENT_TIMESTAMP)"),
            {"n": DEFAULT_NAME, "s": DEFAULT_SLUG})
        default_id = bind.execute(
            sa.text("SELECT id FROM organizations WHERE slug = :s"), {"s": DEFAULT_SLUG}).scalar()

    # users.org_id / engagements.org_id: add nullable, backfill, then make required.
    for table in ("users", "engagements"):
        with op.batch_alter_table(table, schema=None) as b:
            b.add_column(sa.Column('org_id', sa.Integer(), nullable=True))
        if default_id is not None:
            bind.execute(sa.text(f"UPDATE {table} SET org_id = :o"), {"o": default_id})
        with op.batch_alter_table(table, schema=None) as b:
            b.alter_column('org_id', existing_type=sa.Integer(), nullable=False)
            b.create_index(b.f(f'ix_{table}_org_id'), ['org_id'])
            b.create_foreign_key(f'fk_{table}_org_id_organizations', 'organizations',
                                 ['org_id'], ['id'])

    # audit_log.org_id stays nullable: rows written before organizations existed have
    # no owning tenant, and their hashes were computed without one.
    with op.batch_alter_table('audit_log', schema=None) as b:
        b.add_column(sa.Column('org_id', sa.Integer(), nullable=True))
        b.create_index(b.f('ix_audit_log_org_id'), ['org_id'])


def downgrade():
    with op.batch_alter_table('audit_log', schema=None) as b:
        b.drop_index(b.f('ix_audit_log_org_id'))
        b.drop_column('org_id')
    for table in ("engagements", "users"):
        with op.batch_alter_table(table, schema=None) as b:
            b.drop_constraint(f'fk_{table}_org_id_organizations', type_='foreignkey')
            b.drop_index(b.f(f'ix_{table}_org_id'))
            b.drop_column('org_id')
    with op.batch_alter_table('organizations', schema=None) as b:
        b.drop_index(b.f('ix_organizations_slug'))
    op.drop_table('organizations')
