from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import base64
from bot.database.db import db
from bot.services.kie_api import generate_image
from bot.services.progressbar import show_progress_bar
from bot.utils.keyboards import (
    get_image_menu_keyboard,
    get_image_settings_keyboard,
    get_image_model_keyboard,
    get_image_style_keyboard,
    get_generation_actions_keyboard,
    get_model_cost
)
from bot.utils.localization import i18n

router = Router()


class ImageStates(StatesGroup):
    waiting_for_prompt = State()
    last_prompt = State()


@router.callback_query(F.data == "menu_image")
async def show_image_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    # Получаем выбранные модель и стиль
    model = user.get("image_model", "-")
    style = user.get("image_style") or "-"
    
    # Map API model to display name
    model_display_map = {
        "flux-1.1-pro": "Flux 1.1 Pro",
        "sdxl-turbo": "SDXL Turbo",
        "sd-1.5": "SD 1.5",
        "realvis-xl-4.0": "RealVis XL 4.0",
        "playground-v3": "Playground V3",
        "dalle-3": "DALL·E 3",
        "midjourney-v6": "Midjourney V6"
    }
    model_display = model_display_map.get(model, model.upper()) if model != "-" else "-"
    style_display = style.title() if style != "-" else "-"

    cost = get_model_cost(model) if model != "-" else 0

    if lang == "ru":
        info_text = f"\n\nМодель: {model_display}\nСтиль: {style_display}\nЦена за генерацию: {cost} 💰"
    else:
        info_text = f"\n\nModel: {model_display}\nStyle: {style_display}\nCost per generation: {cost} 💰"

    await callback.message.edit_text(
        i18n.get("image_section", lang) + info_text,
        reply_markup=get_image_menu_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "image_settings")
async def show_image_settings(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("image_settings", lang),
        reply_markup=get_image_settings_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data == "image_choose_model")
async def show_image_models(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"
    selected_model = user.get("image_model", None)

    await callback.message.edit_text(
        i18n.get("choose_model", lang),
        reply_markup=get_image_model_keyboard(lang, selected_model)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("imagemodel_"))
async def select_image_model(callback: CallbackQuery):
    model = callback.data.replace("imagemodel_", "")
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await db.update_user(callback.from_user.id, {"image_model": model})

    await callback.message.edit_text(
        i18n.get("model_selected", lang).format(model.upper()),
        reply_markup=get_image_model_keyboard(lang, model)
    )
    await callback.answer()


@router.callback_query(F.data == "image_choose_style")
async def show_image_styles(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("choose_style", lang),
        reply_markup=get_image_style_keyboard(lang)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("imagestyle_"))
async def select_image_style(callback: CallbackQuery):
    style = callback.data.replace("imagestyle_", "")
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    if style == "none":
        await db.update_user(callback.from_user.id, {"image_style": None})
        await callback.message.edit_text(
            i18n.get("style_disabled", lang),
            reply_markup=get_image_settings_keyboard(lang)
        )
    else:
        await db.update_user(callback.from_user.id, {"image_style": style})
        await callback.message.edit_text(
            i18n.get("style_selected", lang).format(style.title()),
            reply_markup=get_image_settings_keyboard(lang)
        )
    await callback.answer()


@router.callback_query(F.data == "image_generate")
async def request_image_prompt(callback: CallbackQuery, state: FSMContext):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    await callback.message.edit_text(
        i18n.get("enter_image_prompt", lang),
        reply_markup=None
    )
    await state.set_state(ImageStates.waiting_for_prompt)
    await callback.answer()


@router.message(ImageStates.waiting_for_prompt)
async def generate_image_from_prompt(message: Message, state: FSMContext):
    user = await db.get_user(message.from_user.id)
    if not user:
        user = await db.create_user(
            tg_id=message.from_user.id,
            username=message.from_user.username,
            lang="ru"
        )
    lang = user.get("lang", "ru")
    model = user.get("image_model", "sdxl")
    style = user.get("image_style")

    await state.update_data(last_prompt=message.text)

    # Check balance before generation
    current_balance = await db.get_balance(message.from_user.id)
    cost = get_model_cost(model)

    if current_balance < cost:
        await message.answer(
            f"❌ Недостаточно монет!\n"
            f"Стоимость: {cost} 💰\n"
            f"Ваш баланс: {current_balance} 💰\n\n"
            f"💰 Купить монеты" if lang == "ru" else
            f"❌ Insufficient coins!\n"
            f"Cost: {cost} 💰\n"
            f"Your balance: {current_balance} 💰\n\n"
            f"💰 Buy Coins",
            reply_markup=get_image_menu_keyboard(lang)
        )
        await state.clear()
        return

    try:
        result_url = await show_progress_bar(
            message,
            i18n.get("generating_image", lang),
            generate_image,
            message.text,
            model,
            style
        )

        # Check if result is an error message
        if result_url.startswith("ERROR:"):
            await message.answer(
                f"❌ {result_url}\n\n"
                f"💰 Купить монеты" if lang == "ru" else
                f"❌ {result_url}\n\n"
                f"💰 Buy Coins",
                reply_markup=get_image_menu_keyboard(lang)
            )
            await state.clear()
            return

        # Deduct cost after successful generation
        success = await db.deduct_balance(message.from_user.id, cost)
        if success:
            await db.add_generation(
                user.get("id"),
                "image",
                model,
                message.text,
                result_url,
                {"style": style}
            )

            new_balance = await db.get_balance(message.from_user.id)

            # Send the actual image file
            if result_url.startswith("http"):
                # It's a URL - download and send as photo
                await message.answer_photo(
                    photo=result_url,
                    caption=f"🖼 Изображение создано!\n\n"
                           f"Модель: {model}\n"
                           f"Стиль: {style or 'Не указан'}\n"
                           f"💰 Списано: {cost} 💰 | Баланс: {new_balance} 💰" if lang == "ru" else
                           f"🖼 Image generated!\n\n"
                           f"Model: {model}\n"
                           f"Style: {style or 'Not specified'}\n"
                           f"💰 Deducted: {cost} 💰 | Balance: {new_balance} 💰",
                    reply_markup=get_generation_actions_keyboard(lang)
                )
            else:
                # It's base64 data - decode and send
                try:
                    image_data = base64.b64decode(result_url)
                    await message.answer_photo(
                        photo=image_data,
                        caption=f"🖼 Изображение создано!\n\n"
                               f"Модель: {model}\n"
                               f"Стиль: {style or 'Не указан'}\n"
                               f"💰 Списано: {cost} 💰 | Баланс: {new_balance} 💰" if lang == "ru" else
                               f"🖼 Image generated!\n\n"
                               f"Model: {model}\n"
                               f"Style: {style or 'Not specified'}\n"
                               f"💰 Deducted: {cost} 💰 | Balance: {new_balance} 💰",
                        reply_markup=get_generation_actions_keyboard(lang)
                    )
                except Exception as e:
                    await message.answer(
                        f"❌ Ошибка при обработке изображения!\n"
                        f"Модель: {model}\n"
                        f"Стиль: {style or 'Не указан'}\n"
                        f"💰 Списано: {cost} 💰 | Баланс: {new_balance} 💰\n\n"
                        f"Ошибка: {str(e)}" if lang == "ru" else
                        f"❌ Error processing image!\n"
                        f"Model: {model}\n"
                        f"Style: {style or 'Not specified'}\n"
                        f"💰 Deducted: {cost} 💰 | Balance: {new_balance} 💰\n\n"
                        f"Error: {str(e)}",
                        reply_markup=get_generation_actions_keyboard(lang)
                    )
        else:
            await message.answer(
                f"❌ Ошибка списания баланса!\n"
                f"Стоимость: {cost} 💰\n"
                f"Ваш баланс: {current_balance} 💰\n\n"
                f"💰 Купить монеты" if lang == "ru" else
                f"❌ Balance deduction failed!\n"
                f"Cost: {cost} 💰\n"
                f"Your balance: {current_balance} 💰\n\n"
                f"💰 Buy Coins",
                reply_markup=get_image_menu_keyboard(lang)
            )

        await state.set_state(ImageStates.last_prompt)
    except Exception as e:
        await message.answer(
            f"❌ {i18n.get('error_message', lang)}\n\n"
            f"Детали ошибки: {str(e)}",
            reply_markup=get_image_menu_keyboard(lang)
        )
        await state.clear()


@router.callback_query(F.data == "gen_repeat", ImageStates.last_prompt)
async def repeat_generation(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    prompt = data.get("last_prompt")

    if prompt:
        await state.set_state(ImageStates.waiting_for_prompt)

        # Check balance before repeat generation
        user = await db.get_user(callback.from_user.id)
        lang = user.get("lang", "ru") if user else "ru"
        model = user.get("image_model", "sdxl")
        current_balance = await db.get_balance(callback.from_user.id)
        cost = get_model_cost(model)

        if current_balance < cost:
            await callback.message.answer(
                f"❌ Недостаточно монет для повторной генерации!\n"
                f"Стоимость: {cost} 💰\n"
                f"Ваш баланс: {current_balance} 💰\n\n"
                f"💰 Купить монеты" if lang == "ru" else
                f"❌ Insufficient coins for repeat generation!\n"
                f"Cost: {cost} 💰\n"
                f"Your balance: {current_balance} 💰\n\n"
                f"💰 Buy Coins",
                reply_markup=get_image_menu_keyboard(lang)
            )
            await state.clear()
            await callback.answer()
            return

        fake_message = type('obj', (object,), {
            'from_user': callback.from_user,
            'text': prompt,
            'answer': callback.message.answer
        })()
        await generate_image_from_prompt(fake_message, state)


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery, state: FSMContext):
    try:
        await state.clear()
        user = await db.get_user(callback.from_user.id)
        lang = user.get("lang", "ru") if user else "ru"

        await callback.message.edit_text(
            i18n.get("image_section", lang),
            reply_markup=get_image_menu_keyboard(lang)
        )
    except Exception as e:
        # If message editing fails (e.g., message is too old), send a new one
        if "message is not modified" in str(e).lower() or "query is too old" in str(e).lower():
            user = await db.get_user(callback.from_user.id)
            lang = user.get("lang", "ru") if user else "ru"
            await callback.message.answer(
                i18n.get("image_section", lang),
                reply_markup=get_image_menu_keyboard(lang)
            )
    finally:
        try:
            await callback.answer()
        except:
            # Ignore errors when answering the callback
            pass


@router.callback_query(F.data == "gen_save")
async def save_generation(callback: CallbackQuery):
    await callback.answer("💾 Сохранено в историю!")
