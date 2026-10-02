"""notas_ciudadanas_fase_1_2

Revision ID: a2b3c4d5e6f7
Revises: a1b2c3d4e5f6
Create Date: 2026-07-21 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


revision: str = 'a2b3c4d5e6f7'
down_revision: Union[str, None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # CitizenNote table
    op.create_table('citizennote',
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('tracking_number', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('citizen_name', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('citizen_phone', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('citizen_document', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('delivered_by_name', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('text', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('status', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('is_urgent', sa.Boolean(), nullable=False),
        sa.Column('received_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('received_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('organization_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('motion_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('event_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('agenda_item_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('committee_organization_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('resolution_text', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('resolution_date', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('derived_to_dem', sa.Boolean(), nullable=False),
        sa.Column('derived_date', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('derived_area', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('internal_notes', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organization.id'], ),
        sa.ForeignKeyConstraint(['received_by_id'], ['person.id'], ),
        sa.ForeignKeyConstraint(['motion_id'], ['motion.id'], ),
        sa.ForeignKeyConstraint(['event_id'], ['event.id'], ),
        sa.ForeignKeyConstraint(['agenda_item_id'], ['agenda_item.id'], ),
        sa.ForeignKeyConstraint(['committee_organization_id'], ['organization.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('citizennote') as batch_op:
        batch_op.create_index(batch_op.f('ix_citizennote_tracking_number'), ['tracking_number'], unique=True)

    # DocumentTemplate table
    op.create_table('documenttemplate',
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('name', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('description', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('template_type', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('content', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('documenttemplate')
    with op.batch_alter_table('citizennote') as batch_op:
        batch_op.drop_index(batch_op.f('ix_citizennote_tracking_number'))
    op.drop_table('citizennote')
