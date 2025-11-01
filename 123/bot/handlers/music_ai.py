import asyncio
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.database.db import db
from bot.services.kie_api import generate_music
from bot.services.progressbar import show_progress_bar
from bot.utils.keyboards import (
    get_music_menu_keyboard,
    get_music_settings_keyboard,
    get_music_model_keyboard,
    get_music_genre_keyboard,
    get_generation_actions_keyboard
)
from bot.utils.localization import i18n

router = Router()


class MusicStates(StatesGroup):
    waiting_for_prompt = State()
    last_prompt = State()


@router.callback_query(F.data == "menu_music")
async def show_music_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    # Получаем выбранную модель и жанр
    model = user.get("music_model", "musicgen")
    
    # Map API model to display name
    model_display_map = {
        "suno": "Suno",
        "udio": "Udio",
        "musicgen": "MusicGen",
        "riffusion": "Riffusion"
    }
    model_display = model_display_map.get(model, model.upper())
    
    from bot.utils.keyboards import get_model_cost
    cost = get_model_cost(model)
    
    if lang == "en":
        section_text = f"🎵 Music\nGenerate unique music tracks from description.\nModel: {model_display}\nGenre: {genre.title()}\nCost per generation: {cost} 💰"
    else:
        section_text = f"🎵 Музыка\nСгенерируй уникальный трек по описанию.\nМодель: {model_display}\nЖанр: {genre.title()}\nЦена за генерацию: {cost} 💰"

    await callback.message.edit_text(
        section_text,
        reply_markup=get_music_menu_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "music_settings")
async def show_music_settings(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("music_settings", lang),
        reply_markup=get_music_settings_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "music_choose_model")
async def show_music_models(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    selected_model = user.get("music_model", None)

    await callback.message.edit_text(
        i18n.get("choose_model", lang),
        reply_markup=get_music_model_keyboard(lang, selected_model)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("musicmodel_"))
async def select_music_model(callback: CallbackQuery):
    model = callback.data.replace("musicmodel_", "")
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await db.update_user(callback.from_user.id, {"music_model": model})

    await callback.message.edit_text(
        i18n.get("model_selected", lang).format(model.upper()),
        reply_markup=get_music_model_keyboard(lang, model)
    )
    await callback.answer()


@router.callback_query(F.data == "music_choose_genre")
async def show_music_genres(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("choose_genre", lang),
        reply_markup=get_music_genre_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("musicgenre_"))
async def select_music_genre(callback: CallbackQuery):
    genre = callback.data.replace("musicgenre_", "")
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    if genre == "none":
        await db.update_user(callback.from_user.id, {"music_genre": None})
        await callback.message.edit_text(
            i18n.get("genre_disabled", lang),
            reply_markup=get_music_settings_keyboard(lang)
        )
    else:
        await db.update_user(callback.from_user.id, {"music_genre": genre})
        await callback.message.edit_text(
            i18n.get("genre_selected", lang).format(genre.title()),
            reply_markup=get_music_settings_keyboard(lang)
        )
    await callback.answer()


@router.callback_query(F.data == "music_generate")
async def request_music_prompt(callback: CallbackQuery, state: FSMContext):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("enter_music_prompt", lang),
        reply_markup=None
    )
    await state.set_state(MusicStates.waiting_for_prompt)
    await callback.answer()


# Remove handlers for length
# @router.callback_query(F.data == "music_choose_length")
# async def show_music_length(callback: CallbackQuery):
#     user = await db.get_user(callback.from_user.id)
#     lang = user.get("lang", "ru") if user else "ru"

#     await callback.message.edit_text(
#         i18n.get("choose_length", lang),
#         reply_markup=get_music_length_keyboard(lang)
#     )
#     await callback.answer()


# @router.callback_query(F.data.startswith("musiclength_"))
# async def select_music_length(callback: CallbackQuery):
#     length = int(callback.data.replace("musiclength_", ""))
#     user = await db.get_user(callback.from_user.id)
#     lang = user.get("lang", "ru") if user else "ru"

#     await db.update_user(callback.from_user.id, {"music_length": length})

#     await callback.message.edit_text(
#         f"✅ Длина {length} сек выбрана!",
#         reply_markup=get_music_settings_keyboard(lang)
#     )
#     await callback.answer()


@router.callback_query(F.data == "music_generate")
async def request_music_prompt(callback: CallbackQuery, state: FSMContext):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("enter_music_prompt", lang),
        reply_markup=None
    )
    await state.set_state(MusicStates.waiting_for_prompt)
    await callback.answer()


# In generate_music_from_prompt, remove length from user data and generation
@router.message(MusicStates.waiting_for_prompt)
async def generate_music_from_prompt(message: Message, state: FSMContext):
    user = await db.get_user(message.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    model = user.get("music_model", "musicgen")
    genre = user.get("music_genre") or "pop"

    await state.update_data(last_prompt=message.text)

    try:
        # Используем настоящий прогресс бар как в видео секции
        result_url = await show_progress_bar(
            message,
            i18n.get("generating_music", lang),
            generate_music,
            message.text,
            model,
            genre
        )
        
        # Отправляем аудиофайл
        await message.answer_audio(audio=result_url)
        
        # Отправляем информацию о модели и жанре с локализацией
        if lang == "en":
            model_text = f"🎵 Model: {model.upper()}"
            genre_text = f"🎭 Genre: {genre.title()}"
        else:
            model_text = f"🎵 Модель: {model.upper()}"
            genre_text = f"🎭 Жанр: {genre.title()}"
        
        await message.answer(
            f"{model_text}\n{genre_text}",
            reply_markup=get_generation_actions_keyboard(lang)
        )

        await db.add_generation(
            user.get("id"),
            "music",
            model,
            message.text,
            result_url,
            {"genre": genre}
        )

        await state.set_state(MusicStates.last_prompt)
    except Exception as e:
        # Улучшенное сообщение об ошибке с кнопками
        error_text = i18n.get("error_message", lang)
        if lang == "en":
            error_text = "❌ Error generating music. Please try again.\n\nWhat would you like to do?"
        else:
            error_text = "❌ Ошибка при генерации музыки. Попробуйте ещё раз.\n\nЧто хотите сделать?"
            
        await message.answer(
            error_text,
            reply_markup=get_generation_actions_keyboard(lang)
        )
        await state.clear()
