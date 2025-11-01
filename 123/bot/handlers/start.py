from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from bot.database.db import db
from bot.utils.keyboards import (
    get_profile_keyboard,
    get_history_keyboard,
    get_language_keyboard,
    get_main_menu_keyboard,
    get_buy_coins_keyboard
)

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()

    user = await db.get_user(message.from_user.id)
    if not user:
        # Новый пользователь - показываем выбор языка
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")],
            [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")]
        ])

        await message.answer(
            "🌍 Выберите язык / Choose language:",
            reply_markup=keyboard
        )
    else:
        # Существующий пользователь - показываем главное меню
        lang = user.get("lang", "ru")
        balance = user.get("coins", 0)

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✏️ Тексты" if lang == "ru" else "✏️ Texts", callback_data="menu_text")],
            [InlineKeyboardButton(text="🖼️ Картинки" if lang == "ru" else "🖼️ Images", callback_data="menu_image")],
            [InlineKeyboardButton(text="🎵 Музыка" if lang == "ru" else "🎵 Music", callback_data="menu_music")],
            [InlineKeyboardButton(text="🎬 Видео" if lang == "ru" else "🎬 Video", callback_data="menu_video")],
            [InlineKeyboardButton(text="🔧 Фотошоп" if lang == "ru" else "🔧 Photoshop", callback_data="menu_photoshop")],
            [InlineKeyboardButton(text="💰 Купить монеты" if lang == "ru" else "💰 Buy Coins", callback_data="buy_coins")],
            [InlineKeyboardButton(text="👤 Профиль" if lang == "ru" else "👤 Profile", callback_data="menu_profile")]
        ])

        welcome_text = (
            "👋 Привет!\n"
            "Добро пожаловать в AI Media Hub — место, где технологии превращают идеи в шедевры.\n"
            "🎬 Видео, 🖼️ Картинки, ✏️ Тексты и 🎵 Музыка — всё создаётся за секунды.\n"
            "Вдохновляй, удивляй, будь первым, кто делает тренды, а не повторяет их.\n\n"
            f"💰 Ваш баланс: {balance} 💰\n\n"
            "Выбери, что создадим 👇"
            if lang == "ru" else
            "👋 Hello!\n"
            "Welcome to AI Media Hub — where technology turns ideas into masterpieces.\n"
            "🎬 Video, 🖼️ Images, ✏️ Texts and 🎵 Music — all created in seconds.\n"
            "Inspire, amaze, be the first to set trends, not follow them.\n\n"
            f"💰 Your balance: {balance} coins\n\n"
            "Choose what we'll create 👇"
        )

        await message.answer(welcome_text, reply_markup=keyboard)

@router.callback_query(F.data.startswith("lang_"))
async def process_language_selection(callback: CallbackQuery, state: FSMContext):
    lang = callback.data.replace("lang_", "")

    # Создаем или обновляем пользователя
    await db.create_or_update_user(
        callback.from_user.id,
        callback.from_user.username,
        callback.from_user.first_name,
        lang
    )

    await callback.answer()

    # Send new message instead of trying to edit the language selection message
    user = await db.get_user(callback.from_user.id)
    balance = user.get("coins", 0) if user else 0

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Тексты" if lang == "ru" else "✏️ Texts", callback_data="menu_text")],
        [InlineKeyboardButton(text="🖼️ Картинки" if lang == "ru" else "🖼️ Images", callback_data="menu_image")],
        [InlineKeyboardButton(text="🎵 Музыка" if lang == "ru" else "🎵 Music", callback_data="menu_music")],
        [InlineKeyboardButton(text="🎬 Видео" if lang == "ru" else "🎬 Video", callback_data="menu_video")],
        [InlineKeyboardButton(text="🔧 Фотошоп" if lang == "ru" else "🔧 Photoshop", callback_data="menu_photoshop")],
        [InlineKeyboardButton(text="💰 Купить монеты" if lang == "ru" else "💰 Buy Coins", callback_data="buy_coins")],
        [InlineKeyboardButton(text="👤 Профиль" if lang == "ru" else "👤 Profile", callback_data="menu_profile")]
    ])

    welcome_text = (
        "👋 Привет!\n"
        "Добро пожаловать в AI Media Hub — место, где технологии превращают идеи в шедевры.\n"
        "🎬 Видео, 🖼️ Картинки, ✏️ Тексты и 🎵 Музыка — всё создаётся за секунды.\n"
        "Вдохновляй, удивляй, будь первым, кто делает тренды, а не повторяет их.\n\n"
        f"💰 Ваш баланс: {balance} 💰\n\n"
        "Выбери, что создадим 👇"
        if lang == "ru" else
        "👋 Hello!\n"
        "Welcome to AI Media Hub — where technology turns ideas into masterpieces.\n"
        "🎬 Video, 🖼️ Images, ✏️ Texts and 🎵 Music — all created in seconds.\n"
        "Inspire, amaze, be the first to set trends, not follow them.\n\n"
        f"💰 Your balance: {balance} coins\n\n"
        "Choose what we'll create 👇"
    )

    await callback.message.answer(welcome_text, reply_markup=keyboard)

@router.callback_query(F.data == "back_to_main")
async def back_to_main(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    # Send new message instead of trying to edit
    balance = user.get("coins", 0) if user else 0

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Тексты" if lang == "ru" else "✏️ Texts", callback_data="menu_text")],
        [InlineKeyboardButton(text="🖼️ Картинки" if lang == "ru" else "🖼️ Images", callback_data="menu_image")],
        [InlineKeyboardButton(text="🎵 Музыка" if lang == "ru" else "🎵 Music", callback_data="menu_music")],
        [InlineKeyboardButton(text="🎬 Видео" if lang == "ru" else "🎬 Video", callback_data="menu_video")],
        [InlineKeyboardButton(text="🔧 Фотошоп" if lang == "ru" else "🔧 Photoshop", callback_data="menu_photoshop")],
        [InlineKeyboardButton(text="💰 Купить монеты" if lang == "ru" else "💰 Buy Coins", callback_data="buy_coins")],
        [InlineKeyboardButton(text="👤 Профиль" if lang == "ru" else "👤 Profile", callback_data="menu_profile")]
    ])

    welcome_text = (
        "👋 Привет!\n"
        "Добро пожаловать в AI Media Hub — место, где технологии превращают идеи в шедевры.\n"
        "🎬 Видео, 🖼️ Картинки, ✏️ Тексты и 🎵 Музыка — всё создаётся за секунды.\n"
        "Вдохновляй, удивляй, будь первым, кто делает тренды, а не повторяет их.\n\n"
        f"💰 Ваш баланс: {balance} 💰\n\n"
        "Выбери, что создадим 👇"
        if lang == "ru" else
        "👋 Hello!\n"
        "Welcome to AI Media Hub — where technology turns ideas into masterpieces.\n"
        "🎬 Video, 🖼️ Images, ✏️ Texts and 🎵 Music — all created in seconds.\n"
        "Inspire, amaze, be the first to set trends, not follow them.\n\n"
        f"💰 Your balance: {balance} coins\n\n"
        "Choose what we'll create 👇"
    )

    await callback.message.answer(welcome_text, reply_markup=keyboard)
    await callback.answer()

@router.callback_query(F.data.startswith("buy_") & ~F.data.startswith("buy_coins"))
async def handle_coin_purchase(callback: CallbackQuery):
    package = callback.data
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    # Map package to coins
    package_map = {
        "buy_100": 100,
        "buy_500": 500,
        "buy_1000": 1000,
        "buy_2500": 2500,
        "buy_5000": 5000,
        "buy_10000": 10000
    }

    if package in package_map:
        coins = package_map[package]
        try:
            # Simulate purchase success
            await db.add_balance(callback.from_user.id, coins)
            new_balance = await db.get_balance(callback.from_user.id)

            success_text = (
                f"💰 Покупка успешна!\n"
                f"Тебе начислено {coins} монет.\n"
                f"Спасибо за поддержку 💖\n\n"
                f"💰 Твой баланс: {new_balance} монет"
                if lang == "ru" else
                f"💰 Purchase successful!\n"
                f"You have been credited {coins} coins.\n"
                f"Thank you for your support 💖\n\n"
                f"💰 Your balance: {new_balance} coins"
            )

            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="OK", callback_data="menu_main")]
            ])

            await callback.message.edit_text(success_text, reply_markup=keyboard)
        except Exception as e:
            print(f"ERROR: Purchase failed for user {callback.from_user.id}: {str(e)}")
            await callback.message.edit_text("❌ Ошибка при обработке покупки. Попробуйте еще раз." if lang == "ru" else "❌ Error processing purchase. Please try again.")
    else:
        await callback.message.edit_text("❌ Ошибка покупки. Неверный пакет монет." if lang == "ru" else "❌ Purchase error. Invalid coin package.")

@router.callback_query(F.data == "menu_main")
async def back_to_main_menu(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    # Send new message instead of trying to edit
    balance = user.get("coins", 0) if user else 0

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Тексты" if lang == "ru" else "✏️ Texts", callback_data="menu_text")],
        [InlineKeyboardButton(text="🖼️ Картинки" if lang == "ru" else "🖼️ Images", callback_data="menu_image")],
        [InlineKeyboardButton(text="🎵 Музыка" if lang == "ru" else "🎵 Music", callback_data="menu_music")],
        [InlineKeyboardButton(text="🎬 Видео" if lang == "ru" else "🎬 Video", callback_data="menu_video")],
        [InlineKeyboardButton(text="🔧 Фотошоп" if lang == "ru" else "🔧 Photoshop", callback_data="menu_photoshop")],
        [InlineKeyboardButton(text="💰 Купить монеты" if lang == "ru" else "💰 Buy Coins", callback_data="buy_coins")],
        [InlineKeyboardButton(text="👤 Профиль" if lang == "ru" else "👤 Profile", callback_data="menu_profile")]
    ])

    welcome_text = (
        "👋 Привет!\n"
        "Добро пожаловать в AI Media Hub — место, где технологии превращают идеи в шедевры.\n"
        "🎬 Видео, 🖼️ Картинки, ✏️ Тексты и 🎵 Музыка — всё создаётся за секунды.\n"
        "Вдохновляй, удивляй, будь первым, кто делает тренды, а не повторяет их.\n\n"
        f"💰 Ваш баланс: {balance} 💰\n\n"
        "Выбери, что создадим 👇"
        if lang == "ru" else
        "👋 Hello!\n"
        "Welcome to AI Media Hub — where technology turns ideas into masterpieces.\n"
        "🎬 Video, 🖼️ Images, ✏️ Texts and 🎵 Music — all created in seconds.\n"
        "Inspire, amaze, be the first to set trends, not follow them.\n\n"
        f"💰 Your balance: {balance} coins\n\n"
        "Choose what we'll create 👇"
    )

    await callback.message.answer(welcome_text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "buy_coins")
async def show_buy_coins(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    lang = user.get("lang", "ru") if user else "ru"

    buy_text = (
        "💰 Купить монеты\n\n"
        "🛍️ Доступные пакеты:\n\n"
        "🔹 100 монет — 65 ₽\n"
        "🔸 500 монет — 325 ₽\n"
        "💎 1 000 монет — 650 ₽\n"
        "🚀 2 500 монет — 1 625 ₽\n"
        "👑 5 000 монет — 3 250 ₽\n"
        "🔥 10 000 монет — 6 500 ₽"
        if lang == "ru" else
        "💰 Buy Coins\n\n"
        "🛍️ Available packages:\n\n"
        "🔹 100 coins — 65 ₽\n"
        "🔸 500 coins — 325 ₽\n"
        "💎 1 000 coins — 650 ₽\n"
        "🚀 2 500 coins — 1 625 ₽\n"
        "👑 5 000 coins — 3 250 ₽\n"
        "🔥 10 000 coins — 6 500 ₽"
    )

    await callback.message.edit_text(
        buy_text,
        reply_markup=get_buy_coins_keyboard(lang)
    )
    await callback.answer()


