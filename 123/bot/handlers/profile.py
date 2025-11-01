from aiogram import Router, F
from aiogram.types import CallbackQuery
from bot.database.db import db
from bot.utils.keyboards import (
    get_profile_keyboard,
    get_history_keyboard,
    get_language_keyboard,
    get_main_menu_keyboard
)
from bot.utils.localization import i18n

router = Router()


@router.callback_query(F.data == "menu_profile")
async def show_profile(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    if not user:
        # Create user if not exists
        user = await db.create_user(
            tg_id=callback.from_user.id,
            username=callback.from_user.username,
            lang="ru"
        )
    lang = user.get("lang", "ru")

    # Compute stats from generation history
    history = await db.get_generation_history(user.get("id"), limit=100)
    counts = {"text": 0, "video": 0, "image": 0, "music": 0}
    for item in history:
        t = item.get("type")
        if t in counts:
            counts[t] += 1

    username = callback.from_user.username or callback.from_user.full_name or "-"
    tg_id = user.get("tg_id", "-")
    balance = user.get("coins", 0)  # Используем колонку 'coins' вместо 'balance'

    if lang == "ru":
        profile_text = (
            f"👤 Юзер: {username}\n"
            f"🆔 Telegram ID: {tg_id}\n"
            f"💰 Баланс: {balance} монет\n\n"
            f"📊 Статистика генераций:\n"
            f"Текст: {counts['text']}\n"
            f"Видео: {counts['video']}\n"
            f"Картинки: {counts['image']}\n"
            f"Музыка: {counts['music']}"
        )
    else:
        profile_text = (
            f"👤 User: {username}\n"
            f"🆔 Telegram ID: {tg_id}\n"
            f"💰 Balance: {balance} coins\n\n"
            f"📊 Generation stats:\n"
            f"Text: {counts['text']}\n"
            f"Video: {counts['video']}\n"
            f"Images: {counts['image']}\n"
            f"Music: {counts['music']}"
        )

    await callback.message.edit_text(
        profile_text,
        reply_markup=get_profile_keyboard(lang)
    )





@router.callback_query(F.data == "profile_change_language")
async def change_language(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    await callback.message.edit_text(
        i18n.get("choose_language", lang),
        reply_markup=get_language_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "profile_history")
async def show_history(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    if not user:
        # Create user if not exists
        user = await db.create_user(
            tg_id=callback.from_user.id,
            username=callback.from_user.username,
            lang="ru"
        )
    lang = user.get("lang", "ru")

    history = await db.get_generation_history(user.get("id"), limit=10)

    if not history:
        await callback.message.edit_text(
            i18n.get("history_section", lang) + "\n\n" + i18n.get("history_empty", lang),
            reply_markup=get_history_keyboard(lang)
        )
    else:
        history_text = i18n.get("history_section", lang) + "\n\n"
        type_icons = {"text": "💬", "image": "🖼", "video": "🎬", "music": "🎵"}

        for i, item in enumerate(history, 1):
            icon = type_icons.get(item["type"], "📄")
            prompt_short = item["prompt"][:50] + "..." if len(item["prompt"]) > 50 else item["prompt"]
            history_text += f"{i}️⃣ {icon} {item['type'].title()} — \"{prompt_short}\"\n"

        await callback.message.edit_text(
            history_text,
            reply_markup=get_history_keyboard(lang)
        )

    await callback.answer()


@router.callback_query(F.data == "history_clear")
async def clear_history(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    if not user:
        # Create user if not exists
        user = await db.create_user(
            tg_id=callback.from_user.id,
            username=callback.from_user.username,
            lang="ru"
        )
    lang = user.get("lang", "ru")

    await db.clear_generation_history(user.get("id"))

    await callback.message.edit_text(
        i18n.get("history_cleared", lang),
        reply_markup=get_profile_keyboard(lang)
    )
    await callback.answer()
