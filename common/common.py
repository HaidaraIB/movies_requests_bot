from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes
from common.keyboards import build_request_buttons
import os
import uuid
from datetime import datetime
from custom_filters import HasPermission
import html
import models

from common.lang_dicts import TEXTS

STATUS_TEXT_KEYS = {
    models.RequestStatus.SUBMITTED: "movie_req_status_submitted",
    models.RequestStatus.UNDER_REVIEW: "movie_req_status_under_review",
    models.RequestStatus.UPLOADING: "movie_req_status_uploading",
    models.RequestStatus.FULFILLED: "movie_req_status_fulfilled",
    models.RequestStatus.REJECTED: "movie_req_status_rejected",
}


def check_hidden_permission_requests_keyboard(
    context: ContextTypes.DEFAULT_TYPE, admin_id: int
):
    if not HasPermission.check(admin_id, models.Permission.VIEW_IDS):
        reply_markup = ReplyKeyboardRemove()
    elif (
        not context.user_data.get("request_keyboard_hidden", None)
        or not context.user_data["request_keyboard_hidden"]
    ):
        context.user_data["request_keyboard_hidden"] = False
        request_buttons = build_request_buttons()
        reply_markup = ReplyKeyboardMarkup(request_buttons, resize_keyboard=True)
        request_buttons = build_request_buttons()
        reply_markup = ReplyKeyboardMarkup(request_buttons, resize_keyboard=True)
    else:
        reply_markup = ReplyKeyboardRemove()
    return reply_markup


def uuid_generator():
    return uuid.uuid4().hex


def create_folders():
    os.makedirs("data", exist_ok=True)


def format_datetime(d: datetime):
    return d.strftime("%Y-%m-%d %H:%M:%S")


def format_float(f: float):
    return "{:,.2f}".format(f).rstrip("0").rstrip(".")
