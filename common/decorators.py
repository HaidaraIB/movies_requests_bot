from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from Config import Config
from telegram.constants import ChatMemberStatus
import functools
import models


def is_user_banned(func):
    @functools.wraps(func)
    async def wrapper(
        update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs
    ):
        with models.session_scope() as s:
            user = s.get(models.User, update.effective_user.id)
            if user and user.is_banned:
                return ConversationHandler.END
        return await func(update, context, *args, **kwargs)

    return wrapper


def add_new_user(func):
    @functools.wraps(func)
    async def wrapper(
        update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs
    ):
        with models.session_scope() as s:
            user = s.get(models.User, update.effective_user.id)
            if not user:
                tg_user = update.effective_user
                user = models.User(
                    user_id=tg_user.id,
                    username=tg_user.username if tg_user.username else "",
                    name=tg_user.full_name,
                )
                s.add(user)
        return await func(update, context, *args, **kwargs)

    return wrapper


def is_user_member(func):
    @functools.wraps(func)
    async def wrapper(
        update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs
    ):
        from common.force_join import check_if_user_member

        is_user_member = await check_if_user_member(update=update, context=context)
        if not is_user_member:
            return ConversationHandler.END
        return await func(update, context, *args, **kwargs)

    return wrapper


def is_user_member_private_channel(func):
    @functools.wraps(func)
    async def wrapper(
        update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs
    ):
        chat_member = await context.bot.get_chat_member(
            chat_id=Config.PRIVATE_CHANNEL_ID,
            user_id=update.effective_user.id,
        )
        if chat_member.status == ChatMemberStatus.LEFT:
            return ConversationHandler.END
        return await func(update, context, *args, **kwargs)

    return wrapper
