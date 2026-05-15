from telegram import InlineKeyboardMarkup, InlineKeyboardButton
import models
from common.lang_dicts import BUTTONS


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
