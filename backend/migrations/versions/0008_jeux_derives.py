"""jeux dérivés du Flux et gabarits importés rattachés à leur compte

Revision ID: 0008_jeux_derives
Revises: 0007_rappels_abonnement
Create Date: 2026-12-28 18:00:00

"""
from alembic import op
import sqlalchemy as sa


revision = '0008_jeux_derives'
down_revision = '0007_rappels_abonnement'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('datasets') as batch:
        batch.add_column(sa.Column('derive_de', sa.String(length=8), nullable=True))
        batch.create_index('ix_datasets_derive_de', ['derive_de'])
    with op.batch_alter_table('marketplace_items') as batch:
        batch.add_column(sa.Column('proprietaire_id', sa.String(length=8), nullable=True))


def downgrade():
    with op.batch_alter_table('marketplace_items') as batch:
        batch.drop_column('proprietaire_id')
    with op.batch_alter_table('datasets') as batch:
        batch.drop_index('ix_datasets_derive_de')
        batch.drop_column('derive_de')
