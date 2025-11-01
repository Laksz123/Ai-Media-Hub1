from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.database.db import db
from bot.services.openrouter import generate_text
from bot.utils.keyboards import (
    get_text_menu_keyboard,
    get_text_settings_keyboard,
    get_text_model_keyboard,
    get_text_role_keyboard,
    get_finish_dialog_keyboard,
    get_model_cost
)
from bot.utils.localization import i18n

router = Router()


class TextStates(StatesGroup):
    waiting_for_message = State()


@router.callback_query(F.data == "menu_text")
async def show_text_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    model = user.get("text_model", "openai/gpt-5-text")
    
    # Map API model to display name
    model_display_map = {
        "openai/gpt-5-text": "GPT-5 Text",
        "openai/gpt-5-image-mini": "GPT-5",
        "openai/gpt-4.1": "GPT-4.1",
        "openai/o4-mini": "GPT-4o",
        "qwen/qwen3-vl-30b-a3b-thinking": "Qwen-3",
        "deepseek/deepseek-v3.2-exp": "DeepSeek-3.2",
        "google/gemini-2.5-flash-preview-09-2025": "Gemini-2.5",
        "x-ai/grok-4-fast": "Grok-4",
        "anthropic/claude-haiku-4.5": "Claude-Haiku-4.5",
        "anthropic/claude-sonnet-4.5": "Claude-Sonnet-4.5"
    }
    model_display = model_display_map.get(model, model.upper())
    
    cost = get_model_cost(model)

    if lang == "en":
        section_text = (
            f"📝 Text\nChat with AI assistant.\n"
            f"Model: {model_display}\n"
            f"Cost per generation: {cost} 💰"
        )
    else:
        section_text = (
            f"📝 Текст\nЧат с ассистентом ИИ.\n"
            f"Модель: {model_display}\n"
            f"Цена за генерацию: {cost} 💰"
        )

    await callback.message.edit_text(
        section_text,
        reply_markup=get_text_menu_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "text_settings")
async def show_text_settings(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("text_settings", lang),
        reply_markup=get_text_settings_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "text_choose_model")
async def show_text_models(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    selected_model = user.get("text_model", None)

    await callback.message.edit_text(
        i18n.get("choose_model", lang),
        reply_markup=get_text_model_keyboard(lang, selected_model)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("textmodel_"))
async def select_text_model(callback: CallbackQuery):
    model = callback.data.replace("textmodel_", "")
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await db.update_user(callback.from_user.id, {"text_model": model})

    await callback.message.edit_text(
        i18n.get("model_selected", lang).format(model.upper()),
        reply_markup=get_text_model_keyboard(lang, model)
    )
    await callback.answer()


@router.callback_query(F.data == "text_choose_role")
async def show_text_roles(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("choose_role", lang),
        reply_markup=get_text_role_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("textrole_"))
async def select_text_role(callback: CallbackQuery):
    role = callback.data.replace("textrole_", "")
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    if role == "none":
        await db.update_user(callback.from_user.id, {"text_role": None})
        await callback.message.edit_text(
            i18n.get("role_disabled", lang),
            reply_markup=get_text_settings_keyboard(lang)
        )
    else:
        await db.update_user(callback.from_user.id, {"text_role": role})
        role_display = role.replace("_", " ").title()
        await callback.message.edit_text(
            i18n.get("role_selected", lang).format(role_display),
            reply_markup=get_text_settings_keyboard(lang)
        )
    await callback.answer()


@router.callback_query(F.data == "text_new_dialog")
async def start_new_dialog(callback: CallbackQuery, state: FSMContext):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await db.finish_dialog(user.get("id"))

    # Получаем выбранные модель и роль
    model = user.get("text_model", "-")
    role = user.get("text_role") or "-"
    model_display = model.split("/")[-1].upper() if model != "-" else "-"
    role_display = role.replace("_", " ").title() if role != "-" else "-"

    info_text = f"\n\nМодель: {model_display}\nРоль: {role_display}"
    if lang == "en":
        info_text = f"\n\nModel: {model_display}\nRole: {role_display}"

    await callback.message.edit_text(
        i18n.get("dialog_started", lang) + info_text,
        reply_markup=None
    )

    await callback.message.answer(
        "💬",
        reply_markup=get_finish_dialog_keyboard(lang)
    )

    await state.set_state(TextStates.waiting_for_message)
    await state.update_data(user_id=user.get("id"), lang=lang)
    await callback.answer()


@router.message(TextStates.waiting_for_message)
async def process_dialog_message(message: Message, state: FSMContext):
    if message.text and message.text.startswith("⏹"):
        user = await db.get_user(message.from_user.id)
        lang = user.get("lang", "ru") if user else "ru"

        await db.finish_dialog(user.get("id"))
        await state.clear()

        await message.answer(
            i18n.get("dialog_finished", lang),
            reply_markup=get_text_menu_keyboard(lang)
        )
        return

    data = await state.get_data()
    user_id = data.get("user_id")
    lang = data.get("lang", "ru")

    user = await db.get_user(message.from_user.id)
    model = user.get("text_model", "openai/gpt-5-text")
    role = user.get("text_role")

    # Extract content from different message types
    content = ""

    if message.text:
        content = message.text
    elif message.photo:
        # Handle photo messages
        if message.caption:
            content = f"[Изображение] {message.caption}"
        else:
            content = "[Изображение без подписи]"
    elif message.document:
        # Handle document messages
        if message.caption:
            content = f"[Документ: {message.document.file_name}] {message.caption}"
        else:
            content = f"[Документ: {message.document.file_name}]"
    elif message.sticker:
        content = "[Стикер]"
    elif message.voice:
        content = "[Голосовое сообщение]"
    elif message.video:
        if message.caption:
            content = f"[Видео] {message.caption}"
        else:
            content = "[Видео без подписи]"
    elif message.audio:
        if message.caption:
            content = f"[Аудио: {message.audio.title or 'Без названия'}] {message.caption}"
        else:
            content = f"[Аудио: {message.audio.title or 'Без названия'}]"
    else:
        content = "[Сообщение]"

    # Only save to database if content is not empty
    if content.strip():
        await db.add_dialog_message(user_id, "user", content, model)

        dialog = await db.get_active_dialog(user_id)
        messages = [{"role": msg["role"], "content": msg["content"]} for msg in dialog]

        try:
            thinking_msg = await message.answer("🤔 Думаю...")

            # Check balance before API call
            current_balance = await db.get_balance(message.from_user.id)
            cost = get_model_cost(model)

            if current_balance < cost:
                await thinking_msg.delete()
                await message.answer(
                    f"❌ Недостаточно монет!\n"
                    f"Стоимость: {cost} 💰\n"
                    f"Ваш баланс: {current_balance} 💰\n\n"
                    f"💰 Купить монеты" if lang == "ru" else
                    f"❌ Insufficient coins!\n"
                    f"Cost: {cost} 💰\n"
                    f"Your balance: {current_balance} 💰\n\n"
                    f"💰 Buy Coins",
                    reply_markup=get_finish_dialog_keyboard(lang)
                )
                return

            response = await generate_text(model, messages, role)

            # Deduct cost after successful API response
            success = await db.deduct_balance(message.from_user.id, cost)
            if success:
                await db.add_dialog_message(user_id, "assistant", response, model)

                await thinking_msg.delete()
                new_balance = await db.get_balance(message.from_user.id)
                await message.answer(
                    f"✅ {response}\n\n"
                    f"💰 Списано: {cost} 💰 | Баланс: {new_balance} 💰" if lang == "ru" else
                    f"✅ {response}\n\n"
                    f"💰 Deducted: {cost} 💰 | Balance: {new_balance} 💰",
                    reply_markup=get_finish_dialog_keyboard(lang)
                )
            else:
                await thinking_msg.delete()
                await message.answer(
                    f"❌ Ошибка списания баланса!\n"
                    f"Стоимость: {cost} 💰\n"
                    f"Ваш баланс: {current_balance} 💰\n\n"
                    f"💰 Купить монеты" if lang == "ru" else
                    f"❌ Balance deduction failed!\n"
                    f"Cost: {cost} 💰\n"
                    f"Your balance: {current_balance} 💰\n\n"
                    f"💰 Buy Coins",
                    reply_markup=get_finish_dialog_keyboard(lang)
                )
        except Exception as e:
            print(f"Error generating response: {str(e)}")
            await message.answer(
                i18n.get("error_message", lang),
                reply_markup=get_finish_dialog_keyboard(lang)
            )
    else:
        await message.answer(
            "❌ Не удалось обработать сообщение. Попробуйте отправить текст или изображение с подписью.",
            reply_markup=get_finish_dialog_keyboard(lang)
        )


@router.callback_query(F.data == "finish_dialog")
async def finish_dialog_callback(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = data.get("user_id")
    lang = data.get("lang", "ru")

    user = await db.get_user(callback.from_user.id)
    if user:
        await db.finish_dialog(user.get("id"))
    await state.clear()

    await callback.message.edit_text(
        i18n.get("dialog_finished", lang),
        reply_markup=get_text_menu_keyboard(lang)
    )
    await callback.answer()
