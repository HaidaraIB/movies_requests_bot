import models
from sqlalchemy.orm import joinedload


def create_movie_request(
    user_id: int,
    server_identifier: str,
    content_kind: models.RequestContentKind,
    title_text: str | None,
    photo_file_id: str | None,
) -> int:
    with models.session_scope() as s:
        r = models.MovieRequest(
            user_id=user_id,
            server_identifier=server_identifier,
            content_kind=content_kind,
            title_text=title_text,
            photo_file_id=photo_file_id,
            status=models.RequestStatus.SUBMITTED,
        )
        s.add(r)
        s.flush()
        return r.id


def delete_movie_request(request_id: int) -> None:
    with models.session_scope() as s:
        row = s.get(models.MovieRequest, request_id)
        if row:
            s.delete(row)


def get_movie_request(request_id: int) -> models.MovieRequest | None:
    with models.session_scope() as s:
        return (
            s.query(models.MovieRequest)
            .options(joinedload(models.MovieRequest.user))
            .filter(models.MovieRequest.id == request_id)
            .one_or_none()
        )


def list_movie_requests_for_user(
    user_id: int, limit: int = 40
) -> list[models.MovieRequest]:
    with models.session_scope() as s:
        return (
            s.query(models.MovieRequest)
            .filter(models.MovieRequest.user_id == user_id)
            .order_by(models.MovieRequest.created_at.desc())
            .limit(limit)
            .all()
        )
