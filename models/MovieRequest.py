import sqlalchemy as sa
from sqlalchemy.orm import relationship
from enum import Enum
from datetime import datetime
import html

from models.DB import Base
from models.Language import Language
from common.lang_dicts import TEXTS

class RequestContentKind(str, Enum):
    TEXT = "TEXT"
    PHOTO = "PHOTO"


class RequestStatus(str, Enum):
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    UPLOADING = "UPLOADING"
    FULFILLED = "FULFILLED"
    REJECTED = "REJECTED"


class MovieRequest(Base):
    __tablename__ = "movie_requests"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column(
        sa.BigInteger,
        sa.ForeignKey("users.user_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    server_identifier = sa.Column(sa.String, nullable=False)
    content_kind = sa.Column(sa.Enum(RequestContentKind), nullable=False)
    title_text = sa.Column(sa.String, nullable=True)
    photo_file_id = sa.Column(sa.String, nullable=True)
    status = sa.Column(
        sa.Enum(RequestStatus),
        nullable=False,
        default=RequestStatus.SUBMITTED,
    )

    created_at = sa.Column(sa.DateTime, default=datetime.now)
    updated_at = sa.Column(sa.DateTime, default=datetime.now, onupdate=datetime.now)

    # relationships
    user = relationship("User", back_populates="movie_requests")


    def __repr__(self):
        return (
            f"MovieRequest(id={self.id}, user_id={self.user_id}, status={self.status})"
        )
    
