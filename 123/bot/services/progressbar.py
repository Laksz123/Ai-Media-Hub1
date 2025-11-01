import asyncio
import random
from typing import Callable, Any
from aiogram.types import Message


async def show_progress_bar(message: Message, task_text: str, ai_task: Callable, *args, **kwargs) -> Any:
    # Steps per spec: 4, 9, 12, 18, 24, 33, 48, 61, 72, 83, 91, 96, 100
    progress_points = [4, 9, 12, 18, 24, 33, 48, 61, 72, 83, 91, 96, 100]
    total_blocks = 9

    def create_bar(percent: int) -> str:
        # Realistic and canonical filling: each segment ≈ 11%
        filled = round(percent / 11)
        return '▰' * filled + '▱' * (total_blocks - filled)

    bar_msg = await message.answer(f"⏳ {task_text}...\n" + create_bar(0) + " 0%")

    ai_done = asyncio.Event()
    result_data = None
    error_occurred = None

    async def generate():
        nonlocal result_data, error_occurred
        try:
            result_data = await ai_task(*args, **kwargs)
        except Exception as e:
            error_occurred = e
        finally:
            ai_done.set()

    asyncio.create_task(generate())

    for i, percent in enumerate(progress_points):
        if ai_done.is_set():
            break
        bar_display = create_bar(percent)
        try:
            await bar_msg.edit_text(f"⏳ {task_text}...\n{bar_display} {percent}%")
        except Exception:
            pass
        await asyncio.sleep(random.uniform(1.0, 2.0))

    # Ensure jump to 100% if finished early
    await ai_done.wait()

    if not error_occurred:
        try:
            bar_display = create_bar(100)
            await bar_msg.edit_text(f"⏳ {task_text}...\n{bar_display} 100%")
        except Exception:
            pass

    if error_occurred:
        try:
            await bar_msg.edit_text(f"❌ Ошибка: {str(error_occurred)}")
        except Exception:
            pass
        raise error_occurred

    try:
        await bar_msg.edit_text("✅ Готово! Результат ниже 👇")
    except Exception:
        pass

    return result_data
