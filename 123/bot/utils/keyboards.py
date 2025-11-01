from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from bot.utils.localization import i18n


# Model costs in coins
MODEL_COSTS = {
    # Text models
    "openai/gpt-5-text": 1,  # Default text model
    "openai/gpt-5-image-mini": 1,
    "openai/gpt-4.1": 1,
    "openai/o4-mini": 1,
    "qwen/qwen3-vl-30b-a3b-thinking": 1,
    "deepseek/deepseek-v3.2-exp": 1,
    "google/gemini-2.5-flash-preview-09-2025": 1,
    "x-ai/grok-4-fast": 1,
    "anthropic/claude-haiku-4.5": 1,
    "anthropic/claude-sonnet-4.5": 1,
    # Image models
    "flux-1.1-pro": 8,
    "sdxl-turbo": 6,
    "sd-1.5": 4,
    "realvis-xl-4.0": 10,
    "playground-v3": 12,
    "dalle-3": 16,
    "midjourney-v6": 20,
    "photoshop": 12,  # AI Photoshop
    # Video models
    "sora-2-text-to-video": 50,
    "v3-api": 30,
    "kling/v2-1-master-image-to-video": 40,
    "kling/v2-5-turbo-image-to-video-pro": 25,
    "wan/2-2-a14b-text-to-video-turbo": 18,
    "wan/2-5-image-to-video": 20,
    # Music models
    "suno": 50
}

def get_model_cost(model: str) -> int:
    return MODEL_COSTS.get(model, 0)


def get_language_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
        InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")
    )
    return builder.as_markup()


def get_buy_coins_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    packages = [
        ("🔹 100 монет — 65 ₽", "buy_100"),
        ("🔸 500 монет — 325 ₽", "buy_500"),
        ("💎 1 000 монет — 650 ₽", "buy_1000"),
        ("🚀 2 500 монет — 1 625 ₽", "buy_2500"),
        ("👑 5 000 монет — 3 250 ₽", "buy_5000"),
        ("🔥 10 000 монет — 6 500 ₽", "buy_10000")
    ]
    for text, callback_data in packages:
        builder.row(InlineKeyboardButton(text=text, callback_data=callback_data))
    builder.row(InlineKeyboardButton(text="🔙 Назад" if lang == "ru" else "🔙 Back", callback_data="menu_main"))
    return builder.as_markup()


def get_main_menu_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✏️ Тексты" if lang == "ru" else "✏️ Texts", callback_data="menu_text"),
        InlineKeyboardButton(text="🖼️ Картинки" if lang == "ru" else "🖼️ Images", callback_data="menu_image")
    )
    builder.row(
        InlineKeyboardButton(text="🎵 Музыка" if lang == "ru" else "🎵 Music", callback_data="menu_music"),
        InlineKeyboardButton(text="🎬 Видео" if lang == "ru" else "🎬 Video", callback_data="menu_video")
    )
    builder.row(
        InlineKeyboardButton(text="🪄 AI Photoshop", callback_data="menu_photoshop")
    )
    builder.row(
        InlineKeyboardButton(text="💰 Купить монеты" if lang == "ru" else "💰 Buy Coins", callback_data="buy_coins")
    )
    builder.row(
        InlineKeyboardButton(text="👤 Профиль" if lang == "ru" else "👤 Profile", callback_data="menu_profile")
    )
    return builder.as_markup()


def get_text_menu_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_new_dialog", lang), callback_data="text_new_dialog"),
        InlineKeyboardButton(text=i18n.get("btn_settings", lang), callback_data="text_settings")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_main")
    )
    return builder.as_markup()


def get_text_settings_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_choose_model", lang), callback_data="text_choose_model"),
        InlineKeyboardButton(text=i18n.get("btn_choose_role", lang), callback_data="text_choose_role")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_text")
    )
    return builder.as_markup()


def get_text_model_keyboard(lang: str = "ru", selected_model: str = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    models = [
        ("GPT-5", "openai/gpt-5-image-mini"),
        ("GPT-4.1", "openai/gpt-4.1"),
        ("GPT-4o", "openai/o4-mini"),
        ("Qwen-3", "qwen/qwen3-vl-30b-a3b-thinking"),
        ("DeepSeek-3.2", "deepseek/deepseek-v3.2-exp"),
        ("Gemini-2.5", "google/gemini-2.5-flash-preview-09-2025"),
        ("Grok-4", "x-ai/grok-4-fast"),
        ("Claude-Haiku-4.5", "anthropic/claude-haiku-4.5"),
        ("Claude-Sonnet-4.5", "anthropic/claude-sonnet-4.5")
    ]
    for name, callback_data in models:
        prefix = "✅ " if selected_model == callback_data else ""
        cost = get_model_cost(callback_data)
        builder.row(
            InlineKeyboardButton(text=f"{prefix}{name} ({cost} 💰)", callback_data=f"textmodel_{callback_data}")
        )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="text_settings")
    )
    return builder.as_markup()


def get_text_role_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    roles = [
        ("💻 Программист", "programmer"),
        ("🧬 Биолог", "biologist"),
        ("🧠 Психолог", "psychologist"),
        ("🧮 Математик", "mathematician"),
        ("⚕️ Врач", "doctor"),
        ("🌍 География", "geographer"),
        ("🔬 Физик", "physicist"),
        ("📚 Лингвист", "linguist"),
        ("🎨 Художник", "artist"),
        ("💼 Бизнес-аналитик", "business_analyst"),
        ("👨‍🏫 Учитель", "teacher"),
        ("📊 Маркетолог", "marketer"),
        ("🧑‍🔧 Инженер", "engineer"),
        ("🧑‍🎓 Студент", "student"),
        ("👨‍💻 AI-исследователь", "ai_researcher"),
        ("🧑‍🚀 Научфан", "sci_fan")
    ]
    for i in range(0, len(roles), 2):
        if i + 1 < len(roles):
            builder.row(
                InlineKeyboardButton(text=roles[i][0], callback_data=f"textrole_{roles[i][1]}"),
                InlineKeyboardButton(text=roles[i+1][0], callback_data=f"textrole_{roles[i+1][1]}")
            )
        else:
            builder.row(
                InlineKeyboardButton(text=roles[i][0], callback_data=f"textrole_{roles[i][1]}")
            )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="text_settings"),
        InlineKeyboardButton(text=i18n.get("btn_disable_role", lang), callback_data="textrole_none")
    )
    return builder.as_markup()


def get_finish_dialog_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_finish_dialog", lang), callback_data="finish_dialog")
    )
    return builder.as_markup()


def get_image_menu_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_generate", lang), callback_data="image_generate"),
        InlineKeyboardButton(text=i18n.get("btn_settings", lang), callback_data="image_settings")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_main")
    )
    return builder.as_markup()


def get_image_settings_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_choose_model", lang), callback_data="image_choose_model"),
        InlineKeyboardButton(text=i18n.get("btn_style", lang), callback_data="image_choose_style")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_image")
    )
    return builder.as_markup()


def get_image_model_keyboard(lang: str = "ru", selected_model: str = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    models = [
        ("Flux 1.1 Pro", "flux-1.1-pro"),
        ("SDXL Turbo", "sdxl-turbo"),
        ("SD 1.5", "sd-1.5"),
        ("RealVis XL 4.0", "realvis-xl-4.0"),
        ("Playground V3", "playground-v3"),
        ("DALL·E 3", "dalle-3"),
        ("Midjourney V6", "midjourney-v6")
    ]
    for name, callback_data in models:
        prefix = "✅ " if selected_model == callback_data else ""
        cost = get_model_cost(callback_data)
        builder.row(
            InlineKeyboardButton(text=f"{prefix}{name} ({cost} 💰)", callback_data=f"imagemodel_{callback_data}")
        )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="image_settings")
    )
    return builder.as_markup()


def get_image_style_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    styles = [
        ("🧑 Реализм", "realism"),
        ("🌈 Аниме", "anime"),
        ("🎨 Картина", "painting"),
        ("🪩 3D", "3d"),
        ("👾 Cyberpunk", "cyberpunk"),
        ("🧚 Fantasy", "fantasy")
    ]
    for i in range(0, len(styles), 2):
        if i + 1 < len(styles):
            builder.row(
                InlineKeyboardButton(text=styles[i][0], callback_data=f"imagestyle_{styles[i][1]}"),
                InlineKeyboardButton(text=styles[i+1][0], callback_data=f"imagestyle_{styles[i+1][1]}")
            )
        else:
            builder.row(
                InlineKeyboardButton(text=styles[i][0], callback_data=f"imagestyle_{styles[i][1]}")
            )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="image_settings"),
        InlineKeyboardButton(text=i18n.get("btn_no_style", lang), callback_data="imagestyle_none")
    )
    return builder.as_markup()


def get_generation_actions_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="gen_back")
    )
    return builder.as_markup()


def get_video_menu_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_generate", lang), callback_data="video_generate"),
        InlineKeyboardButton(text=i18n.get("btn_settings", lang), callback_data="video_settings")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_main")
    )
    return builder.as_markup()


def get_video_settings_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_choose_model", lang), callback_data="video_choose_model")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_video")
    )
    return builder.as_markup()


def get_video_model_keyboard(lang: str = "ru", selected_model: str = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    # Only include models that are actually supported by the KIE API
    models = [
        ("Wan 2.2 Text-to-Video", "wan/2-2-a14b-text-to-video-turbo"),
        ("Wan 2.5 Image-to-Video", "wan/2-5-image-to-video")
    ]
    for name, callback_data in models:
        prefix = "✅ " if selected_model == callback_data else ""
        cost = get_model_cost(callback_data)
        builder.row(
            InlineKeyboardButton(text=f"{prefix}{name} ({cost} 💰)", callback_data=f"videomodel_{callback_data}")
        )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="video_settings")
    )
    return builder.as_markup()


def get_music_menu_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_generate", lang), callback_data="music_generate"),
        InlineKeyboardButton(text=i18n.get("btn_settings", lang), callback_data="music_settings")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_main")
    )
    return builder.as_markup()


def get_music_settings_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_choose_model", lang), callback_data="music_choose_model"),
        InlineKeyboardButton(text=i18n.get("btn_genre", lang), callback_data="music_choose_genre")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_music")
    )
    return builder.as_markup()


def get_music_model_keyboard(lang: str = "ru", selected_model: str = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    models = [
        ("Suno", "suno")
    ]
    for name, callback_data in models:
        prefix = "✅ " if selected_model == callback_data else ""
        cost = get_model_cost(callback_data)
        builder.row(
            InlineKeyboardButton(text=f"{prefix}{name} ({cost} 💰)", callback_data=f"musicmodel_{callback_data}")
        )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="music_settings")
    )
    return builder.as_markup()


def get_music_genre_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    genres = [
        ("🎤 Поп", "pop"),
        ("🎸 Рок", "rock"),
        ("🎹 Лоуфай", "lofi"),
        ("🎼 Оркестр", "orchestra"),
        ("🎧 Электроника", "electronic"),
        ("🎷 Джаз", "jazz"),
        ("🪩 Рэп", "rap")
    ]
    for i in range(0, len(genres), 2):
        if i + 1 < len(genres):
            builder.row(
                InlineKeyboardButton(text=genres[i][0], callback_data=f"musicgenre_{genres[i][1]}"),
                InlineKeyboardButton(text=genres[i+1][0], callback_data=f"musicgenre_{genres[i+1][1]}")
            )
        else:
            builder.row(
                InlineKeyboardButton(text=genres[i][0], callback_data=f"musicgenre_{genres[i][1]}")
            )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="music_settings"),
        InlineKeyboardButton(text=i18n.get("btn_no_genre", lang), callback_data="musicgenre_none")
    )
    return builder.as_markup()


# Profile and history

def get_profile_keyboard(lang: str):
    buttons = [
        [InlineKeyboardButton(text="📊 История генераций" if lang == "ru" else "📊 Generation history", callback_data="profile_history")],
        [InlineKeyboardButton(text="🌐 Сменить язык" if lang == "ru" else "🌐 Change language", callback_data="profile_change_language")],
        [InlineKeyboardButton(text="🔙 Назад" if lang == "ru" else "🔙 Back", callback_data="menu_main")]
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_history_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_clear_history", lang), callback_data="history_clear")
    )
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="menu_profile")
    )
    return builder.as_markup()


def get_generation_actions_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=i18n.get("btn_back", lang), callback_data="gen_back")
    )
    return builder.as_markup()
