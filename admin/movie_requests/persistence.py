import models
from sqlalchemy.orm import joinedload


def get_movie_request(request_id: int) -> models.MovieRequest | None:
    with models.session_scope() as s:
        return (
            s.query(models.MovieRequest)
            .options(joinedload(models.MovieRequest.user))
            .filter(models.MovieRequest.id == request_id)
            .one_or_none()
        )


def update_movie_request_status(
    request_id: int, new_status: models.RequestStatus
) -> tuple[models.RequestStatus | None, models.RequestStatus | None]:
    """Returns (previous_status, new_status) if updated, or (None, None) if row missing."""
    with models.session_scope() as s:
        row = s.get(models.MovieRequest, request_id)
        if not row:
            return None, None
        prev = row.status
        row.status = new_status
        return prev, new_status
