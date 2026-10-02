"""fase5_integridad_comunicaciones_streaming

Revision ID: c5d6e7f8a9b0
Revises: b4c5d6e7f8a9
Create Date: 2026-08-04 12:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
import sqlmodel
from alembic import op


revision: str = 'c5d6e7f8a9b0'
down_revision: Union[str, None] = 'b4c5d6e7f8a9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('minutes',
        sa.Column('content_hash', sqlmodel.sql.sqltypes.AutoString(length=64), nullable=True))
    op.add_column('minutes',
        sa.Column('signature_status', sa.Enum(
            'UNSIGNED', 'SIGNED', 'COUNTERSIGNED',
            name='signaturestatus'), nullable=False, server_default='UNSIGNED'))
    op.add_column('minutes',
        sa.Column('signed_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.add_column('minutes',
        sa.Column('signed_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.add_column('minutes',
        sa.Column('countersigned_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.add_column('minutes',
        sa.Column('countersigned_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.create_foreign_key(None, 'minutes', 'user', ['signed_by_id'], ['id'])
    op.create_foreign_key(None, 'minutes', 'user', ['countersigned_by_id'], ['id'])

    op.create_table('minutes_version',
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('minutes_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('text', sqlmodel.sql.sqltypes.AutoString(length=100000), nullable=True),
        sa.Column('approval_status_snapshot', sa.Enum(
            'PENDING', 'APPROVED', 'APPROVED_WITH_CORRECTIONS',
            name='minutesapprovalstatus'), nullable=False),
        sa.Column('edited_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('change_summary', sqlmodel.sql.sqltypes.AutoString(length=500), nullable=True),
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.ForeignKeyConstraint(['minutes_id'], ['minutes.id'], ),
        sa.ForeignKeyConstraint(['edited_by_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(
        op.f('ix_minutes_version_minutes_id'),
        'minutes_version', ['minutes_id'], unique=False
    )

    op.create_table('official_communication',
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('identifier', sqlmodel.sql.sqltypes.AutoString(length=50), nullable=True, unique=True),
        sa.Column('comm_type', sa.Enum(
            'ORDINANCE_TRANSMISSION', 'NOTE_DERIVATION', 'REPORT_REQUEST', 'OTHER',
            name='communicationtype'), nullable=False),
        sa.Column('motion_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('citizen_note_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('content', sqlmodel.sql.sqltypes.AutoString(length=50000), nullable=False),
        sa.Column('status', sa.Enum(
            'DRAFT', 'SENT', 'RECEIVED',
            name='communicationstatus'), nullable=False, server_default='DRAFT'),
        sa.Column('issued_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('issued_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('sent_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('recipient', sqlmodel.sql.sqltypes.AutoString(length=200), nullable=True),
        sa.Column('received_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('received_by_name', sqlmodel.sql.sqltypes.AutoString(length=200), nullable=True),
        sa.Column('receipt_reference', sqlmodel.sql.sqltypes.AutoString(length=200), nullable=True),
        sa.Column('notes', sqlmodel.sql.sqltypes.AutoString(length=5000), nullable=True),
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.ForeignKeyConstraint(['motion_id'], ['motion.id'], ),
        sa.ForeignKeyConstraint(['citizen_note_id'], ['citizennote.id'], ),
        sa.ForeignKeyConstraint(['issued_by_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(
        op.f('ix_official_communication_identifier'),
        'official_communication', ['identifier'], unique=True
    )

    op.add_column('event',
        sa.Column('stream_url', sqlmodel.sql.sqltypes.AutoString(length=500), nullable=True))
    op.add_column('event',
        sa.Column('recording_url', sqlmodel.sql.sqltypes.AutoString(length=500), nullable=True))


def downgrade() -> None:
    op.drop_column('event', 'recording_url')
    op.drop_column('event', 'stream_url')

    op.drop_index(
        op.f('ix_official_communication_identifier'),
        table_name='official_communication'
    )
    op.drop_table('official_communication')

    op.drop_index(
        op.f('ix_minutes_version_minutes_id'),
        table_name='minutes_version'
    )
    op.drop_table('minutes_version')

    op.drop_constraint(None, 'minutes', type_='foreignkey')
    op.drop_constraint(None, 'minutes', type_='foreignkey')
    op.drop_column('minutes', 'countersigned_at')
    op.drop_column('minutes', 'countersigned_by_id')
    op.drop_column('minutes', 'signed_at')
    op.drop_column('minutes', 'signed_by_id')
    op.drop_column('minutes', 'signature_status')
    op.drop_column('minutes', 'content_hash')
