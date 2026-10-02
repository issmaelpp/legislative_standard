"""completitud_sistema_fase2

Revision ID: a3b4c5d6e7f8
Revises: 2c3006c98425
Create Date: 2026-08-03 21:30:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
import sqlmodel
from alembic import op


revision: str = 'a3b4c5d6e7f8'
down_revision: Union[str, None] = '2c3006c98425'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('citizen_note_status_history',
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('status', sa.Enum(
            'RECEIVED', 'IN_PRESIDENCY', 'IN_SECRETARIAT', 'IN_AGENDA',
            'IN_SESSION', 'IN_COMMITTEE', 'DISPATCHED', 'IN_VOTING',
            'RESOLVED', 'REJECTED', 'ARCHIVED', 'DERIVED_TO_DEM', 'COMPLETED',
            name='citizennotestatus'), nullable=False),
        sa.Column('changed_at', sa.DateTime(), nullable=False),
        sa.Column('note_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('changed_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('comment', sqlmodel.sql.sqltypes.AutoString(length=500), nullable=True),
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.ForeignKeyConstraint(['changed_by_id'], ['user.id'], ),
        sa.ForeignKeyConstraint(['note_id'], ['citizennote.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(
        op.f('ix_citizen_note_status_history_note_id'),
        'citizen_note_status_history', ['note_id'], unique=False
    )

    op.add_column('committee_report',
        sa.Column('notification_date', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.add_column('committee_report',
        sa.Column('extension_granted', sa.Boolean(), nullable=False, server_default=sa.text('0')))

    import uuid
    from datetime import datetime
    conn = op.get_bind()
    notes = conn.execute(
        sa.text("SELECT id, status, updated_at FROM citizennote")
    ).fetchall()
    for note in notes:
        note_id, status, updated_at = note
        now_iso = updated_at if updated_at else datetime.now().isoformat()
        conn.execute(
            sa.text(
                "INSERT INTO citizen_note_status_history "
                "(id, note_id, status, changed_at, created_at, updated_at) "
                "VALUES (:id, :note_id, :status, :changed_at, :created_at, :updated_at)"
            ),
            {
                "id": f"csh-{uuid.uuid4().hex[:12]}",
                "note_id": note_id,
                "status": status.upper() if status else status,
                "changed_at": now_iso,
                "created_at": now_iso,
                "updated_at": now_iso,
            }
        )


def downgrade() -> None:
    op.drop_column('committee_report', 'extension_granted')
    op.drop_column('committee_report', 'notification_date')
    op.drop_index(
        op.f('ix_citizen_note_status_history_note_id'),
        table_name='citizen_note_status_history'
    )
    op.drop_table('citizen_note_status_history')