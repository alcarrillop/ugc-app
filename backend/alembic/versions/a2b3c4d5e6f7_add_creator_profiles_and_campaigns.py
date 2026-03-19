"""add creator_profiles and campaigns

Revision ID: a2b3c4d5e6f7
Revises: d1928e35af7a
Create Date: 2026-03-19 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a2b3c4d5e6f7'
down_revision: Union[str, None] = 'd1928e35af7a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Creator Profiles
    op.create_table(
        'creator_profiles',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('physical_description', sa.Text(), nullable=True),
        # HeyGen avatar
        sa.Column('heygen_avatar_id', sa.String(255), nullable=True),
        sa.Column('avatar_training_status', sa.String(20), nullable=False, server_default='not_started'),
        sa.Column('training_video_url', sa.String(500), nullable=True),
        # Voice clone
        sa.Column('voice_id', sa.String(255), nullable=True),
        sa.Column('voice_provider', sa.String(50), nullable=True),
        sa.Column('voice_training_status', sa.String(20), nullable=False, server_default='not_started'),
        sa.Column('training_audio_url', sa.String(500), nullable=True),
        # Flux LoRA
        sa.Column('lora_model_id', sa.String(255), nullable=True),
        sa.Column('lora_trigger_word', sa.String(100), nullable=True),
        sa.Column('lora_training_status', sa.String(20), nullable=False, server_default='not_started'),
        sa.Column('training_photos_url', sa.Text(), nullable=True),
        # Timestamps
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # Campaigns
    op.create_table(
        'campaigns',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('brand_id', sa.Integer(), sa.ForeignKey('brands.id'), nullable=False),
        sa.Column('product_id', sa.Integer(), sa.ForeignKey('products.id'), nullable=True),
        sa.Column('creator_profile_id', sa.Integer(), sa.ForeignKey('creator_profiles.id'), nullable=False),
        sa.Column('platform', sa.String(20), nullable=False, server_default='instagram'),
        sa.Column('language', sa.String(10), nullable=False, server_default='es'),
        sa.Column('status', sa.String(20), nullable=False, server_default='pending'),
        sa.Column('custom_prompt', sa.Text(), nullable=True),
        sa.Column('total_credits_used', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
    )

    # Add new columns to contents table
    op.add_column('contents', sa.Column('creator_profile_id', sa.Integer(), sa.ForeignKey('creator_profiles.id'), nullable=True))
    op.add_column('contents', sa.Column('campaign_id', sa.Integer(), sa.ForeignKey('campaigns.id'), nullable=True))

    # Drop old avatar_id foreign key and column
    # For SQLite, we need to use batch mode
    with op.batch_alter_table('contents') as batch_op:
        batch_op.drop_column('avatar_id')


def downgrade() -> None:
    with op.batch_alter_table('contents') as batch_op:
        batch_op.add_column(sa.Column('avatar_id', sa.Integer(), nullable=True))
        batch_op.drop_column('campaign_id')
        batch_op.drop_column('creator_profile_id')

    op.drop_table('campaigns')
    op.drop_table('creator_profiles')
