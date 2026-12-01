"""Bloques documentales de órdenes. Revision: d6e7f8a9b0c1."""
from alembic import op
import sqlalchemy as sa
revision = 'd6e7f8a9b0c1'
down_revision = 'c5d6e7f8a9b0'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('session_order_item',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('event_id', sa.String(), sa.ForeignKey('event.id'), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.Column('order_kind', sa.String(), nullable=False),
        sa.Column('section', sa.String(), nullable=False),
        sa.Column('text', sa.String(), nullable=False),
        sa.Column('committee', sa.String()), sa.Column('expediente', sa.String()),
        sa.Column('despacho', sa.String()), sa.Column('item_type', sa.String()),
        sa.Column('is_fragment', sa.Boolean(), nullable=False),
        sa.Column('review_status', sa.String(), nullable=False),
        sa.Column('source', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('event_id', 'position'))
    op.create_index('ix_session_order_item_event_id', 'session_order_item', ['event_id'])


def downgrade():
    op.drop_index('ix_session_order_item_event_id', table_name='session_order_item')
    op.drop_table('session_order_item')
