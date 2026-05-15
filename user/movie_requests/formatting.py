from common.lang_dicts import TEXTS
from common.common import STATUS_TEXT_KEYS
import models

import html


def customer_html_link(user: models.User | None, fallback_user_id: int) -> str:
    if user is None:
        uid = fallback_user_id
        return f'<a href="tg://user?id={uid}"><code>{html.escape(str(uid))}</code></a>'
    name = html.escape(user.name or "")
    if user.username:
        url = f"https://t.me/{user.username.lstrip('@')}"
    else:
        url = f"tg://user?id={user.user_id}"
    return f'<a href="{url}">{name}</a>'


def format_request_content_html(
    request: models.MovieRequest, lang: models.Language
) -> str:
    if request.content_kind == models.RequestContentKind.PHOTO:
        if request.title_text:
            return TEXTS[lang]["movie_req_content_text"].format(
                title=html.escape(request.title_text)
            )
        return html.escape(TEXTS[lang]["movie_req_content_poster"])
    return TEXTS[lang]["movie_req_content_text"].format(
        title=html.escape(request.title_text or "")
    )


def list_line_for_user(
    request: models.MovieRequest, user_lang: models.Language, index: int
) -> str:
    if request.title_text and request.title_text.strip():
        raw = request.title_text.strip()
    elif request.content_kind == models.RequestContentKind.PHOTO:
        raw = TEXTS[user_lang]["movie_req_content_poster"]
    else:
        raw = "—"
    raw = raw[:80] + ("…" if len(raw) > 80 else "")
    title_bit = html.escape(raw)
    st = html.escape(TEXTS[user_lang][STATUS_TEXT_KEYS[request.status]])
    return f"{index}. #{request.id} — {title_bit} — <b>{st}</b>"


def build_user_request_detail_html(
    request: models.MovieRequest, lang: models.Language
) -> str:
    server = html.escape(request.server_identifier or "")
    content = format_request_content_html(request, lang)
    st = html.escape(TEXTS[lang][STATUS_TEXT_KEYS[request.status]])
    rid = html.escape(str(request.id))
    t = TEXTS[lang]
    return (
        f"<b>{html.escape(t['movie_req_admin_request_id'])} #{rid}</b>\n\n"
        f"<b>{html.escape(t['movie_req_admin_label_server'])}</b>:\n"
        f"{server}\n\n"
        f"<b>{html.escape(t['movie_req_admin_label_request'])}</b>:\n"
        f"{content}\n\n"
        f"<b>{html.escape(t['movie_req_admin_label_status'])}</b>:\n"
        f"{st}"
    )


def build_admin_card_html(
    request: models.MovieRequest,
    admin_lang: models.Language,
) -> str:
    cid = customer_html_link(request.user, request.user_id)
    uid = html.escape(str(request.user_id))
    server = html.escape(request.server_identifier or "")
    content = format_request_content_html(request, admin_lang)
    st = html.escape(TEXTS[admin_lang][STATUS_TEXT_KEYS[request.status]])
    rid = html.escape(str(request.id))
    t = TEXTS[admin_lang]
    return (
        f"<b>{html.escape(t['movie_req_admin_request_id'])} #{rid}</b>\n\n"
        f"<b>{html.escape(t['movie_req_admin_label_customer'])}</b>:\n"
        f"{cid}\n"
        f"<code>{uid}</code>\n\n"
        f"<b>{html.escape(t['movie_req_admin_label_server'])}</b>:\n"
        f"{server}\n\n"
        f"<b>{html.escape(t['movie_req_admin_label_request'])}</b>:\n"
        f"{content}\n\n"
        f"<b>{html.escape(t['movie_req_admin_label_status'])}</b>:\n"
        f"{st}"
    )
