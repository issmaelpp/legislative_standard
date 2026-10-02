"""popolo_concejo_fase_1_4

Revision ID: a1b2c3d4e5f6
Revises: ed83f1f1b33c
Create Date: 2026-07-11 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = 'ed83f1f1b33c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Area: +sources
    op.add_column('area', sa.Column('sources', sa.JSON(), nullable=True))

    # Count: +sources
    op.add_column('count', sa.Column('sources', sa.JSON(), nullable=True))

    # VoteEvent: rename group_result -> group_results
    with op.batch_alter_table('voteevent') as batch_op:
        batch_op.alter_column('group_result', new_column_name='group_results')

    # Motion: +workflow_status
    op.add_column('motion', sa.Column('workflow_status', sqlmodel.sql.sqltypes.AutoString(), nullable=True))

    # Organization: +quorum_threshold
    op.add_column('organization', sa.Column('quorum_threshold', sa.Integer(), nullable=True))

    # Event: +quorum_achieved, +members_present_at_opening
    op.add_column('event', sa.Column('quorum_achieved', sa.Boolean(), nullable=True))
    op.add_column('event', sa.Column('members_present_at_opening', sa.Integer(), nullable=True))

    # New table: legislative_stage
    op.create_table('legislative_stage',
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('motion_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('stage', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('article_number', sa.Integer(), nullable=True),
        sa.Column('vote_event_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('result', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('date', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['motion_id'], ['motion.id'], ),
        sa.ForeignKeyConstraint(['vote_event_id'], ['voteevent.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # New table: committee_report
    op.create_table('committee_report',
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('organization_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('motion_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('text', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('classification', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('recommendation', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('rapporteur_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('date_submitted', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('deadline_date', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organization.id'], ),
        sa.ForeignKeyConstraint(['motion_id'], ['motion.id'], ),
        sa.ForeignKeyConstraint(['rapporteur_id'], ['person.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # New table: agenda_item
    op.create_table('agenda_item',
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('event_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('order', sa.Integer(), nullable=False),
        sa.Column('classification', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('motion_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('has_committee_report', sa.Boolean(), nullable=False),
        sa.Column('note', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['event_id'], ['event.id'], ),
        sa.ForeignKeyConstraint(['motion_id'], ['motion.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # New table: attendance_record
    op.create_table('attendance_record',
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('event_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('person_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('status', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('justification', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('arrived_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('left_at', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['event_id'], ['event.id'], ),
        sa.ForeignKeyConstraint(['person_id'], ['person.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # New table: minutes
    op.create_table('minutes',
        sa.Column('id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('event_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('text', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('approval_status', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('approved_at_event_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('recorded_by_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['event_id'], ['event.id'], ),
        sa.ForeignKeyConstraint(['approved_at_event_id'], ['event.id'], ),
        sa.ForeignKeyConstraint(['recorded_by_id'], ['person.id'], ),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    # Drop new tables
    op.drop_table('minutes')
    op.drop_table('attendance_record')
    op.drop_table('agenda_item')
    op.drop_table('committee_report')
    op.drop_table('legislative_stage')

    # Event: remove new columns
    with op.batch_alter_table('event') as batch_op:
        batch_op.drop_column('members_present_at_opening')
        batch_op.drop_column('quorum_achieved')

    # Organization: remove quorum_threshold
    with op.batch_alter_table('organization') as batch_op:
        batch_op.drop_column('quorum_threshold')

    # Motion: remove workflow_status
    with op.batch_alter_table('motion') as batch_op:
        batch_op.drop_column('workflow_status')

    # VoteEvent: rename back group_results -> group_result
    with op.batch_alter_table('voteevent') as batch_op:
        batch_op.alter_column('group_results', new_column_name='group_result')

    # Count: remove sources
    with op.batch_alter_table('count') as batch_op:
        batch_op.drop_column('sources')

    # Area: remove sources
    with op.batch_alter_table('area') as batch_op:
        batch_op.drop_column('sources')
