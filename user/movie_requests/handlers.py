import logging
import re

from telegram import InlineKeyboardMarkup, Update
from telegram.ext import (
    CallbackQueryHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from common.decorators import (
    is_user_banned,
    is_user_member,
    is_user_member_private_channel,
)
from common.keyboards import (
    build_back_to_home_page_button,
    build_user_keyboard,
    build_back_button,
)
from common.back_to_home_page import back_to_user_home_page_handler
from common.lang_dicts import TEXTS, get_lang, get_owner_thread_lang
from Config import Config
from custom_filters import PrivateChat
from start import start_command
import models

from user.movie_requests.formatting import (
    build_admin_card_html,
    build_user_request_detail_html,
)
from user.movie_requests.keyboards import (
    build_admin_status_keyboard,
    build_user_request_detail_keyboard,
    build_user_requests_list_keyboard,
)
from user.movie_requests.persistence import (
    create_movie_request,
    delete_movie_request,
    get_movie_request,
    list_movie_requests_for_user,
)

logger = logging.getLogger(__name__)

ASK_SERVER, ASK_CONTENT = range(2)

MR_U_PATTERN = r"^mr_u:(\d+)$"


@is_user_banned
@is_user_member_private_channel
@is_user_member
async def new_request_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if PrivateChat().filter(update):
        lang = get_lang(update.effective_user.id)
        await update.callback_query.edit_message_text(
            text=TEXTS[lang]["movie_req_ask_server"],
            reply_markup=InlineKeyboardMarkup(
                build_back_to_home_page_button(lang=lang, is_admin=False)
            ),
        )
        return ASK_SERVER


@is_user_banned
@is_user_member_private_channel
@is_user_member
async def receive_server(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if PrivateChat().filter(update) and update.message and update.message.text:
        lang = get_lang(update.effective_user.id)
        if update.message:
            text = update.message.text.strip()
            context.user_data["movie_req_server"] = text
        else:
            text = context.user_data["movie_req_server"]
        back_buttons = [
            build_back_button(data="back_to_receive_server", lang=lang),
            build_back_to_home_page_button(lang=lang, is_admin=False)[0],
        ]
        await update.message.reply_text(
            text=TEXTS[lang]["movie_req_ask_content"],
            reply_markup=InlineKeyboardMarkup(back_buttons),
        )
        return ASK_CONTENT


@is_user_banned
@is_user_member_private_channel
@is_user_member
async def receive_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not PrivateChat().filter(update) or not update.message:
        return ConversationHandler.END

    lang = get_lang(update.effective_user.id)
    server = context.user_data.get("movie_req_server")

    title_text = None
    photo_file_id = None
    content_kind = None

    if update.message.photo:
        content_kind = models.RequestContentKind.PHOTO
        photo_file_id = update.message.photo[-1].file_id
        cap = (update.message.caption or "").strip()
        title_text = cap if cap else None
    elif update.message.text:
        content_kind = models.RequestContentKind.TEXT
        title_text = update.message.text.strip()
    else:
        await update.message.reply_text(TEXTS[lang]["movie_req_invalid_content"])
        return ASK_CONTENT

    rid = create_movie_request(
        user_id=update.effective_user.id,
        server_identifier=server,
        content_kind=content_kind,
        title_text=title_text,
        photo_file_id=photo_file_id,
    )

    req = get_movie_request(rid)
    admin_lang = get_owner_thread_lang()
    card = build_admin_card_html(req, admin_lang)
    kb = build_admin_status_keyboard(rid, admin_lang)

    try:
        if content_kind == models.RequestContentKind.PHOTO:
            await context.bot.send_photo(
                chat_id=Config.REQUESTS_CHAT_ID,
                photo=photo_file_id,
                caption=card,
                reply_markup=kb,
            )
        else:
            await context.bot.send_message(
                chat_id=Config.REQUESTS_CHAT_ID,
                text=card,
                reply_markup=kb,
                disable_web_page_preview=True,
            )
    except Exception:
        logger.exception("Failed to post movie request to admin chat")
        delete_movie_request(rid)
        await update.message.reply_text(TEXTS[lang]["movie_req_error_post_admin"])
        context.user_data.pop("movie_req_server", None)
        return ConversationHandler.END

    context.user_data.pop("movie_req_server", None)
    await update.message.reply_text(
        text=TEXTS[lang]["movie_req_confirm_received"],
        reply_markup=build_user_keyboard(lang),
    )
    return ConversationHandler.END


async def _send_my_requests_list(
    bot, chat_id: int, lang: models.Language, user_id: int
):
    rows = list_movie_requests_for_user(user_id)
    await bot.send_message(
        chat_id=chat_id,
        text=TEXTS[lang]["movie_req_my_list_title"],
        reply_markup=build_user_requests_list_keyboard(rows, lang),
    )


async def _edit_my_requests_list(update: Update, lang: models.Language, user_id: int):
    rows = list_movie_requests_for_user(user_id)
    await update.callback_query.edit_message_text(
        text=TEXTS[lang]["movie_req_my_list_title"],
        reply_markup=build_user_requests_list_keyboard(rows, lang),
    )


async def _show_my_requests_list_from_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    lang: models.Language,
    user_id: int,
):
    msg = update.callback_query.message
    if msg.photo:
        await msg.delete()
        await _send_my_requests_list(context.bot, msg.chat_id, lang, user_id)
    else:
        await _edit_my_requests_list(update, lang, user_id)


@is_user_banned
@is_user_member_private_channel
@is_user_member
async def my_movie_requests(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if PrivateChat().filter(update):
        lang = get_lang(update.effective_user.id)
        rows = list_movie_requests_for_user(update.effective_user.id)
        if not rows:
            await update.callback_query.answer(
                text=TEXTS[lang]["movie_req_my_list_empty"],
                show_alert=True,
            )
            return
        await _show_my_requests_list_from_callback(
            update, context, lang, update.effective_user.id
        )


@is_user_banned
@is_user_member_private_channel
@is_user_member
async def user_movie_request_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not PrivateChat().filter(update):
        return

    lang = get_lang(update.effective_user.id)
    m = re.match(MR_U_PATTERN, update.callback_query.data)
    if not m:
        return

    rid = int(m.group(1))
    req = get_movie_request(rid)
    if req is None or req.user_id != update.effective_user.id:
        await update.callback_query.answer(
            text=TEXTS[lang]["movie_req_my_not_found"],
            show_alert=True,
        )
        return

    detail = build_user_request_detail_html(req, lang)
    kb = build_user_request_detail_keyboard(lang)
    msg = update.callback_query.message

    if req.content_kind == models.RequestContentKind.PHOTO and req.photo_file_id:
        await msg.delete()
        await context.bot.send_photo(
            chat_id=msg.chat_id,
            photo=req.photo_file_id,
            caption=detail,
            reply_markup=kb,
        )
    else:
        await update.callback_query.edit_message_text(
            text=detail,
            reply_markup=kb,
        )


movie_request_conversation_handler = ConversationHandler(
    entry_points=[
        CallbackQueryHandler(
            callback=new_request_entry,
            pattern=r"^movie_req_new$",
        ),
    ],
    states={
        ASK_SERVER: [
            MessageHandler(
                filters=filters.TEXT & ~filters.COMMAND,
                callback=receive_server,
            ),
        ],
        ASK_CONTENT: [
            MessageHandler(
                filters=(filters.TEXT & ~filters.COMMAND) | filters.PHOTO,
                callback=receive_content,
            ),
        ],
    },
    fallbacks=[
        back_to_user_home_page_handler,
        start_command,
    ],
    name="movie_request_conversation",
    persistent=True,
)

my_movie_requests_handler = CallbackQueryHandler(
    callback=my_movie_requests,
    pattern=r"^movie_req_mine$",
)

user_movie_request_detail_handler = CallbackQueryHandler(
    callback=user_movie_request_detail,
    pattern=MR_U_PATTERN,
)
