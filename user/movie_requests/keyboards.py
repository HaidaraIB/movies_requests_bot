from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from common.keyboards import build_back_button, build_back_to_home_page_button
from common.lang_dicts import BUTTONS
import models


def build_admin_status_keyboard(
    request_id: int, lang: models.Language
) -> InlineKeyboardMarkup:
    prefix = f"mr_s:{request_id}:"
    keyboard = [
        [
            InlineKeyboardButton(
                text=BUTTONS[lang]["movie_req_btn_under_review"],
                callback_data=prefix + models.RequestStatus.UNDER_REVIEW.name,
            ),
            InlineKeyboardButton(
                text=BUTTONS[lang]["movie_req_btn_uploading"],
                callback_data=prefix + models.RequestStatus.UPLOADING.name,
            ),
        ],
        [
            InlineKeyboardButton(
                text=BUTTONS[lang]["movie_req_btn_fulfilled"],
                callback_data=prefix + models.RequestStatus.FULFILLED.name,
            ),
            InlineKeyboardButton(
                text=BUTTONS[lang]["movie_req_btn_rejected"],
                callback_data=prefix + models.RequestStatus.REJECTED.name,
            ),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def build_user_requests_list_keyboard(
    requests: list[models.MovieRequest], lang: models.Language
) -> InlineKeyboardMarkup:
    id_buttons = [
        InlineKeyboardButton(text=f"#{r.id}", callback_data=f"mr_u:{r.id}")
        for r in requests
    ]
    keyboard = [id_buttons[i : i + 3] for i in range(0, len(id_buttons), 3)]
    keyboard.append(build_back_to_home_page_button(lang=lang, is_admin=False)[0])
    return InlineKeyboardMarkup(keyboard)


def build_user_request_detail_keyboard(lang: models.Language) -> InlineKeyboardMarkup:
    keyboard = [
        build_back_button(data="movie_req_mine", lang=lang),
        build_back_to_home_page_button(lang=lang, is_admin=False)[0],
    ]
    return InlineKeyboardMarkup(keyboard)
