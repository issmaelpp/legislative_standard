"""add_slug_to_person_org_event_motion

Revision ID: 2c3006c98425
Revises: a2b3c4d5e6f7
Create Date: 2026-07-23 12:09:45.288528

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = '2c3006c98425'
down_revision: Union[str, None] = 'a2b3c4d5e6f7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("person") as batch_op:
        batch_op.add_column(sa.Column('slug', sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True))
    with op.batch_alter_table("organization") as batch_op:
        batch_op.add_column(sa.Column('slug', sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True))
    with op.batch_alter_table("event") as batch_op:
        batch_op.add_column(sa.Column('slug', sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True))
    with op.batch_alter_table("motion") as batch_op:
        batch_op.add_column(sa.Column('slug', sqlmodel.sql.sqltypes.AutoString(length=255), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("person") as batch_op:
        batch_op.drop_column('slug')
    with op.batch_alter_table("organization") as batch_op:
        batch_op.drop_column('slug')
    with op.batch_alter_table("event") as batch_op:
        batch_op.drop_column('slug')
    with op.batch_alter_table("motion") as batch_op:
        batch_op.drop_column('slug')
