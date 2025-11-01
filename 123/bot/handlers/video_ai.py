import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.database.db import db
from bot.services.kie_api import generate_video
from bot.services.progressbar import show_progress_bar

# Configure logger
logger = logging.getLogger(__name__)
from bot.utils.keyboards import (
    get_video_menu_keyboard,
    get_video_settings_keyboard,
    get_video_model_keyboard,
    get_generation_actions_keyboard
)
from bot.utils.localization import i18n

router = Router()


class VideoStates(StatesGroup):
    waiting_for_prompt = State()
    last_prompt = State()


@router.callback_query(F.data == "menu_video")
async def show_video_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    
    # Получаем выбранную модель
    model = user.get("video_model", "-")
    
    # Map API model to display name
    model_display_map = {
        "sora-2-text-to-video": "Sora 2",
        "v3-api": "Google Veo 3",
        "kling/v2-1-master-image-to-video": "Kling 2.1",
        "kling/v2-5-turbo-image-to-video-pro": "Kling 2.5",
        "wan/2-2-a14b-text-to-video-turbo": "Wan 2.2",
        "wan/2-5-image-to-video": "Wan 2.5"
    }
    model_display = model_display_map.get(model, model.upper()) if model != "-" else "-"
    
    from bot.utils.keyboards import get_model_cost
    cost = get_model_cost(model) if model != "-" else 0
    
    if lang == "ru":
        updated_text = f"🎬 Раздел: Генерация видео\nСоздай короткое видео по описанию.\nМодель: {model_display}\nЦена за генерацию: {cost} 💰"
    else:
        updated_text = f"🎬 Video Section\nCreate a short video from description.\nModel: {model_display}\nCost per generation: {cost} 💰"
    
    await callback.message.edit_text(
        updated_text,
        reply_markup=get_video_menu_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "video_generate")
async def start_video_generation(callback: CallbackQuery, state: FSMContext):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    
    await callback.message.edit_text(
        i18n.get("enter_video_prompt", lang),
        reply_markup=None  # Remove keyboard to avoid same content error
    )
    await state.set_state(VideoStates.waiting_for_prompt)
    await callback.answer()


@router.callback_query(F.data == "video_settings")
async def show_video_settings(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("video_settings", lang),
        reply_markup=get_video_settings_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "video_choose_model")
async def show_video_models(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    selected_model = user.get("video_model", None)

    await callback.message.edit_text(
        i18n.get("choose_model", lang),
        reply_markup=get_video_model_keyboard(lang, selected_model)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("videomodel_"))
async def select_video_model(callback: CallbackQuery):
    model = callback.data.replace("videomodel_", "")
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await db.update_user(callback.from_user.id, {"video_model": model})

    await callback.message.edit_text(
        i18n.get("model_selected", lang).format(model.upper()),
        reply_markup=get_video_model_keyboard(lang, model)
    )
    await callback.answer()


# Remove handlers for length and quality
# @router.callback_query(F.data == "video_choose_length")
# async def show_video_length(callback: CallbackQuery):
#     ...
#
# @router.callback_query(F.data.startswith("videolength_"))
# async def select_video_length(callback: CallbackQuery):
#     ...
#
# @router.callback_query(F.data == "video_choose_quality")
# async def show_video_quality(callback: CallbackQuery):
#     ...
#
# @router.callback_query(F.data.startswith("videoquality_"))
# async def select_video_quality(callback: CallbackQuery):
#     ...

# In generate_video_from_prompt, remove length and quality from user data and generation
@router.message(VideoStates.waiting_for_prompt)
async def generate_video_from_prompt(message: Message, state: FSMContext):
    user = await db.get_user(message.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    model = user.get("video_model", "wan/2-2-a14b-text-to-video-turbo")

    await state.update_data(last_prompt=message.text)

    try:
        # Show initial progress message
        progress_message = await message.answer(i18n.get("generating_video", lang))
        
        # Generate the video with default parameters
        result_url = await generate_video(
            prompt=message.text,
            model=model
        )

        # Check if generation was successful
        if result_url.startswith("ERROR:"):
            await progress_message.edit_text(
                f"❌ {result_url}",
                reply_markup=get_video_menu_keyboard(lang)
            )
            return

        # Save generation to database
        await db.add_generation(
            user.get("id"),
            "video",
            model,
            message.text,
            result_url,
            {"aspect_ratio": "16:9", "quality": "hd"}
        )

        # Send success message with video
        await progress_message.delete()
        
        # Map model ID to display name
        model_display = {
            "wan/2-2-a14b-text-to-video-turbo": "Wan 2.2",
            "wan/2-5-image-to-video": "Wan 2.5"
        }.get(model, model)
        
        if lang == "ru":
            success_text = (
                f"🎬 Видео успешно создано!\n\n"
                f"Модель: {model_display}\n"
                f"Запрос: {message.text[:100]}{'...' if len(message.text) > 100 else ''}"
            )
        else:
            success_text = (
                f"🎬 Video generated successfully!\n\n"
                f"Model: {model_display}\n"
                f"Prompt: {message.text[:100]}{'...' if len(message.text) > 100 else ''}"
            )
        
        # Send the video with caption
        await message.answer_video(
            video=result_url,
            caption=success_text,
            reply_markup=get_generation_actions_keyboard(lang)
        )

        await state.set_state(VideoStates.last_prompt)
        
    except Exception as e:
        logger.error(f"Error in video generation: {str(e)}", exc_info=True)
        error_msg = (
            i18n.get("error_message", lang) + f"\n\n{str(e)}"
            if lang == "ru" else 
            f"An error occurred while generating the video. Please try again later.\n\nError: {str(e)}"
        )
        await message.answer(
            error_msg,
            reply_markup=get_video_menu_keyboard(lang)
        )
        await state.clear()
