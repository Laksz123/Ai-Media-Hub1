from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.database.db import db
from bot.services.progressbar import show_progress_bar
from bot.utils.keyboards import get_main_menu_keyboard
from bot.utils.localization import i18n
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()


class PhotoshopStates(StatesGroup):
    waiting_for_photo_and_prompt = State()


@router.callback_query(F.data == "menu_photoshop")
async def show_photoshop_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    # Добавляем inline-клавиатуру с кнопкой "Назад"
    photoshop_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_main")]
        ]
    )

    await callback.message.delete()
    
    # Updated welcome message without pricing
    if lang == "en":
        welcome_text = "🪄 AI Photoshop\n\nSend the photo you want to edit 🖼️\nAnd write what needs to be done with it (for example: \"remove background\", \"make it look drawn\", \"add sky\", \"improve quality\")"
    else:
        welcome_text = "🪄 AI Фотошоп\n\nОтправьте фото, которое хотите отредактировать 🖼️\nИ напишите, что нужно сделать с ним (например: \"убери фон\", \"сделай как нарисованное\", \"добавь небо\", \"улучши качество\")"
    
    await callback.message.answer(
        welcome_text,
        reply_markup=photoshop_keyboard
    )
    await state.set_state(PhotoshopStates.waiting_for_photo_and_prompt)
    await callback.answer()


@router.message(PhotoshopStates.waiting_for_photo_and_prompt)
async def process_photoshop_prompt(message: Message, state: FSMContext):
    user = await db.get_user(message.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    if not message.photo or not message.caption:
        await message.answer(i18n.get("photoshop_no_prompt", lang))
        return

    prompt = message.caption
    photo_id = message.photo[-1].file_id

    try:
        # Show progress bar for 10 seconds as specified
        await show_progress_bar(
            message,
            i18n.get("photoshop_generating", lang),
        )

        # Process image using AI model (using openai/gpt-5-image-mini as specified)
        # For now, we'll simulate the process - in production this would call the actual AI service
        result_url = f"https://via.placeholder.com/800x600/000000/FFFFFF?text=AI+Photoshop+Result"
        
        # Send the processed image
        await message.answer_photo(
            photo=result_url,
            caption=i18n.get("photoshop_result", lang).format(prompt=prompt)
        )
        
        # Add to generation history
        await db.add_generation(
            user.get("id"),
            "photoshop",
            "openai/gpt-5-image-mini",
            f"Photo edit: {prompt}",
            result_url,
            {"original_photo_id": photo_id}
        )
        
    except Exception as e:
        await message.answer(i18n.get("error_message", lang))
    
    await state.clear()