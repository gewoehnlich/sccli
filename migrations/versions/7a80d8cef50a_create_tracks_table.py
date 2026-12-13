"""create tracks table

Revision ID: 7a80d8cef50a
Revises: 2380ab3375d9
Create Date: 2026-10-11 00:28:30.790498

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7a80d8cef50a'
down_revision: Union[str, Sequence[str], None] = '2380ab3375d9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "tracks",
        sa.Column("id", sa.Integer, primary_key=True, nullable=False),
        sa.Column("artwork_url", sa.String, nullable=True),
        sa.Column("bpm", sa.Float, nullable=True),
        sa.Column("comment_count", sa.Integer, nullable=True),
        sa.Column("commentable", sa.Boolean, nullable=False),
        sa.Column("created_at", sa.String, nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("duration", sa.Integer, nullable=False),
        sa.Column("favoritings_count", sa.Integer, nullable=True),
        sa.Column("genre", sa.String, nullable=True),
        sa.Column("key_signature", sa.String, nullable=True),
        sa.Column("metadata_artist", sa.String, nullable=True),
        sa.Column("permalink_url", sa.String, nullable=False),
        sa.Column("playback_count", sa.Integer, nullable=True),
        sa.Column("sharing", sa.String, nullable=True),
        sa.Column("stream_url", sa.String, nullable=False),
        sa.Column("streamable", sa.Boolean, nullable=False),
        sa.Column("tag_list", sa.String, nullable=False),
        sa.Column("title", sa.String, nullable=False),
        sa.Column("uri", sa.String, nullable=False),
        sa.Column("urn", sa.String, nullable=False),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("user_favorite", sa.Boolean, nullable=False),
        sa.Column("user_playback_count", sa.Integer, nullable=False),
        sa.Column("waveform_url", sa.String, nullable=False),
        sa.Column("access", sa.String, nullable=False),
        sa.Column("reposts_count", sa.Integer, nullable=True),
        sa.Column("reveal_stats", sa.Boolean, nullable=False),
        sa.Column("reveal_comments", sa.Boolean, nullable=False),
        sa.Column("station_urn", sa.String, nullable=True),
        sa.Column("secret_uri", sa.String, nullable=True),
        sa.Column("liked_at", sa.String, nullable=True),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("tracks")
