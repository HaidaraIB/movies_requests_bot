from telegram import Update
from telegram.ext import CallbackQueryHandler, ContextTypes

from custom_filters import Admin, PermissionFilter
from common.lang_dicts import TEXTS, get_lang, get_owner_thread_lang
from Config import Config

from admin.movie_requests.formatting import build_admin_card_html
from admin.movie_requests.persistence import (
    get_movie_request,
    update_movie_request_status,
)
from admin.movie_requests.notifications import notify_user_request_status
from admin.movie_requests.keyboards import build_admin_status_keyboard

import models

import logging
import re

logger = logging.getLogger(__name__)

MR_S_PATTERN = r"^mr_s:(\d+):(UNDER_REVIEW|UPLOADING|FULFILLED|REJECTED)$"


async def admin_movie_request_status(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):

    actor_lang = get_lang(update.effective_user.id)
    if not (
        Admin().filter(update)
        and PermissionFilter(models.Permission.MANAGE_MOVIE_REQUESTS).filter(update)
    ):
        await update.callback_query.answer(
            text=TEXTS[actor_lang]["you_dont_have_permission_to_manage_movie_requests"],
            show_alert=True,
        )
        return

    if update.effective_chat.id != Config.REQUESTS_CHAT_ID:
        await update.callback_query.answer(
            text=TEXTS[actor_lang][
                "you_are_not_allowed_to_manage_movie_requests_in_this_chat"
            ],
            show_alert=True,
        )
        return

    m = re.match(MR_S_PATTERN, update.callback_query.data)

    admin_lang = get_owner_thread_lang()
    t = TEXTS[admin_lang]

    rid = int(m.group(1))
    new_status = models.RequestStatus[m.group(2)]

    req = get_movie_request(rid)

    update_movie_request_status(rid, new_status)

    try:
        await notify_user_request_status(
            bot=context.bot, user_id=req.user_id, request_id=rid, new_status=new_status
        )
    except Exception:
        logger.exception("Notify user failed for movie request %s", rid)

    req2 = get_movie_request(rid)

    try:
        if req2.content_kind == models.RequestContentKind.PHOTO:
            await update.callback_query.edit_message_caption(
                caption=build_admin_card_html(req2, admin_lang),
                reply_markup=build_admin_status_keyboard(rid, admin_lang),
            )
        else:
            await update.callback_query.edit_message_text(
                text=build_admin_card_html(req2, admin_lang),
                reply_markup=build_admin_status_keyboard(rid, admin_lang),
                disable_web_page_preview=True,
            )
    except Exception:
        logger.exception("Failed to edit admin movie request message")

    await update.callback_query.answer(
        text=t["movie_req_admin_status_updated"],
        show_alert=True,
    )


admin_movie_request_status_handler = CallbackQueryHandler(
    callback=admin_movie_request_status,
    pattern=MR_S_PATTERN,
)
