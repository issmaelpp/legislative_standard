"""popolo_compliance

Revision ID: ed83f1f1b33c
Revises: c7e7788680f7
Create Date: 2026-07-10 13:17:41.999625

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = 'ed83f1f1b33c'
down_revision: Union[str, None] = 'c7e7788680f7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Area: metadata timestamps
    op.add_column('area', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('area', sa.Column('updated_at', sa.DateTime(), nullable=False))

    # Count: metadata timestamps
    op.add_column('count', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('count', sa.Column('updated_at', sa.DateTime(), nullable=False))

    # Event: new fields + timestamps + sources
    op.add_column('event', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('event', sa.Column('updated_at', sa.DateTime(), nullable=False))
    op.add_column('event', sa.Column('identifiers', sa.JSON(), nullable=True))
    op.add_column('event', sa.Column('attendees', sa.JSON(), nullable=True))
    op.add_column('event', sa.Column('sources', sa.JSON(), nullable=True))

    # Membership: timestamps + sources
    op.add_column('membership', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('membership', sa.Column('updated_at', sa.DateTime(), nullable=False))
    op.add_column('membership', sa.Column('sources', sa.JSON(), nullable=True))

    # Motion: timestamps + identifier
    op.add_column('motion', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('motion', sa.Column('updated_at', sa.DateTime(), nullable=False))
    op.add_column('motion', sa.Column('identifier', sqlmodel.sql.sqltypes.AutoString(), nullable=True))

    # Organization: timestamps + abstract + description + sources
    op.add_column('organization', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('organization', sa.Column('updated_at', sa.DateTime(), nullable=False))
    op.add_column('organization', sa.Column('abstract', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.add_column('organization', sa.Column('description', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.add_column('organization', sa.Column('sources', sa.JSON(), nullable=True))

    # Person: timestamps + pronouns + sources
    op.add_column('person', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('person', sa.Column('updated_at', sa.DateTime(), nullable=False))
    op.add_column('person', sa.Column('pronouns', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.add_column('person', sa.Column('sources', sa.JSON(), nullable=True))

    # Post: timestamps + other_label + sources
    op.add_column('post', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('post', sa.Column('updated_at', sa.DateTime(), nullable=False))
    op.add_column('post', sa.Column('other_label', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.add_column('post', sa.Column('sources', sa.JSON(), nullable=True))

    # Speech: redesign using batch mode (SQLite can't ALTER constraints)
    with op.batch_alter_table('speech') as batch_op:
        batch_op.drop_column('start_date')
        batch_op.drop_column('organization_id')
        batch_op.drop_column('attributes')
        batch_op.drop_column('chair')
        batch_op.drop_column('person_id')
        batch_op.drop_column('duration')
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=False))
        batch_op.add_column(sa.Column('updated_at', sa.DateTime(), nullable=False))
        batch_op.add_column(sa.Column('speaker_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('role', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('attribution_text', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('audience_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('audio', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('video', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('title', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('type', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('date', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.create_foreign_key('fk_speech_audience', 'person', ['audience_id'], ['id'])
        batch_op.create_foreign_key('fk_speech_speaker', 'person', ['speaker_id'], ['id'])

    # Vote: timestamps + group (replaces group_id+group_role) + role + pair_id (batch for FK support on SQLite)
    with op.batch_alter_table('vote') as batch_op:
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=False))
        batch_op.add_column(sa.Column('updated_at', sa.DateTime(), nullable=False))
        batch_op.add_column(sa.Column('group', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('role', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.add_column(sa.Column('pair_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch_op.create_foreign_key('fk_vote_pair', 'person', ['pair_id'], ['id'])
        batch_op.drop_column('group_id')
        batch_op.drop_column('group_role')

    # VoteEvent: timestamps + group_result type change (VARCHAR to JSON)
    op.add_column('voteevent', sa.Column('created_at', sa.DateTime(), nullable=False))
    op.add_column('voteevent', sa.Column('updated_at', sa.DateTime(), nullable=False))
    with op.batch_alter_table('voteevent') as batch_op:
        batch_op.alter_column('group_result', type_=sa.JSON(), existing_type=sa.VARCHAR(),
                              existing_nullable=True, postgresql_using='group_result::json')


def downgrade() -> None:
    with op.batch_alter_table('voteevent') as batch_op:
        batch_op.alter_column('group_result', type_=sa.VARCHAR(), existing_type=sa.JSON(),
                              existing_nullable=True)
    op.drop_column('voteevent', 'updated_at')
    op.drop_column('voteevent', 'created_at')

    # Vote: revert using batch mode
    with op.batch_alter_table('vote') as batch_op:
        batch_op.add_column(sa.Column('group_role', sa.VARCHAR(), nullable=True))
        batch_op.add_column(sa.Column('group_id', sa.VARCHAR(), nullable=True))
        batch_op.drop_column('pair_id')
        batch_op.drop_column('role')
        batch_op.drop_column('group')
        batch_op.drop_column('updated_at')
        batch_op.drop_column('created_at')

    # Speech: revert using batch mode
    with op.batch_alter_table('speech') as batch_op:
        batch_op.drop_column('date')
        batch_op.drop_column('type')
        batch_op.drop_column('title')
        batch_op.drop_column('video')
        batch_op.drop_column('audio')
        batch_op.drop_column('audience_id')
        batch_op.drop_column('attribution_text')
        batch_op.drop_column('role')
        batch_op.drop_column('speaker_id')
        batch_op.drop_column('updated_at')
        batch_op.drop_column('created_at')
        batch_op.add_column(sa.Column('duration', sa.INTEGER(), nullable=True))
        batch_op.add_column(sa.Column('person_id', sa.VARCHAR(), nullable=True))
        batch_op.add_column(sa.Column('chair', sa.BOOLEAN(), nullable=True))
        batch_op.add_column(sa.Column('attributes', sa.JSON(), nullable=False))
        batch_op.add_column(sa.Column('organization_id', sa.VARCHAR(), nullable=True))
        batch_op.add_column(sa.Column('start_date', sa.VARCHAR(), nullable=True))
        batch_op.create_foreign_key('fk_speech_person', 'person', ['person_id'], ['id'])
        batch_op.create_foreign_key('fk_speech_organization', 'organization', ['organization_id'], ['id'])

    op.drop_column('post', 'sources')
    op.drop_column('post', 'other_label')
    op.drop_column('post', 'updated_at')
    op.drop_column('post', 'created_at')

    op.drop_column('person', 'sources')
    op.drop_column('person', 'pronouns')
    op.drop_column('person', 'updated_at')
    op.drop_column('person', 'created_at')

    op.drop_column('organization', 'sources')
    op.drop_column('organization', 'description')
    op.drop_column('organization', 'abstract')
    op.drop_column('organization', 'updated_at')
    op.drop_column('organization', 'created_at')

    op.drop_column('motion', 'identifier')
    op.drop_column('motion', 'updated_at')
    op.drop_column('motion', 'created_at')

    op.drop_column('membership', 'sources')
    op.drop_column('membership', 'updated_at')
    op.drop_column('membership', 'created_at')

    op.drop_column('event', 'sources')
    op.drop_column('event', 'attendees')
    op.drop_column('event', 'identifiers')
    op.drop_column('event', 'updated_at')
    op.drop_column('event', 'created_at')

    op.drop_column('count', 'updated_at')
    op.drop_column('count', 'created_at')

    op.drop_column('area', 'updated_at')
    op.drop_column('area', 'created_at')
