"""generated_document_fase3

Revision ID: b4c5d6e7f8a9
Revises: a3b4c5d6e7f8
Create Date: 2026-08-04 10:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
import sqlmodel
from alembic import op


revision: str = 'b4c5d6e7f8a9'
down_revision: Union[str, None] = 'a3b4c5d6e7f8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('generated_document',
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('template_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('citizen_note_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('motion_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('document_identifier', sqlmodel.sql.sqltypes.AutoString(length=100), nullable=True),
        sa.Column('rendered_text', sqlmodel.sql.sqltypes.AutoString(length=100000), nullable=False),
        sa.Column('content_hash', sqlmodel.sql.sqltypes.AutoString(length=64), nullable=True),
        sa.Column('signature_status', sa.Enum(
            'UNSIGNED', 'SIGNED', 'COUNTERSIGNED',
            name='signaturestatus'), nullable=False, server_default='UNSIGNED'),
        sa.Column('signed_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('signed_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('countersigned_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('countersigned_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('rendered_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.ForeignKeyConstraint(['template_id'], ['documenttemplate.id'], ),
        sa.ForeignKeyConstraint(['citizen_note_id'], ['citizennote.id'], ),
        sa.ForeignKeyConstraint(['motion_id'], ['motion.id'], ),
        sa.ForeignKeyConstraint(['signed_by_id'], ['user.id'], ),
        sa.ForeignKeyConstraint(['countersigned_by_id'], ['user.id'], ),
        sa.ForeignKeyConstraint(['rendered_by_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(
        op.f('ix_generated_document_citizen_note_id'),
        'generated_document', ['citizen_note_id'], unique=False
    )
    op.create_index(
        op.f('ix_generated_document_motion_id'),
        'generated_document', ['motion_id'], unique=False
    )


def downgrade() -> None:
    op.drop_index(
        op.f('ix_generated_document_motion_id'),
        table_name='generated_document'
    )
    op.drop_index(
        op.f('ix_generated_document_citizen_note_id'),
        table_name='generated_document'
    )
    op.drop_table('generated_document')
