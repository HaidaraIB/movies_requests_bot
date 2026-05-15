import models
from common.lang_dicts import TEXTS
from telegram import Bot

_NOTIFY_KEYS = {
    models.RequestStatus.UNDER_REVIEW: "movie_req_notify_under_review",
    models.RequestStatus.UPLOADING: "movie_req_notify_uploading",
    models.RequestStatus.FULFILLED: "movie_req_notify_fulfilled",
    models.RequestStatus.REJECTED: "movie_req_notify_rejected",
}


async def notify_user_request_status(
    bot: Bot, user_id: int, request_id: int, new_status: models.RequestStatus
) -> None:
    if new_status not in _NOTIFY_KEYS:
        return
    with models.session_scope() as s:
        u = s.get(models.User, user_id)
        lang = u.lang if u else models.Language.ARABIC
    key = _NOTIFY_KEYS[new_status]
    text = TEXTS[lang][key].format(request_id=request_id)
    await bot.send_message(chat_id=user_id, text=text)
