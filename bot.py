import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters import Command

# 1. ВСТАВ СВІЙ ТОКЕН СЮДИ
TOKEN = "8724218470:AAHVsi1RCxZV3Ja7cPcJaxzwvyorQVgCnC0"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# 2. ТВІЙ РОЗКЛАД
# Прізвища викладачів (Резуненко, Вакіров) вказані тільки там, де ти хотів.
SUBJECTS = {
    "math": {
        "name": "Вища математика",
        "lecture": "https://us02web.zoom.us/j/9389833449?pwd=NEIrMlVHWXlTZVBjOThqY3VrbytuZz09",
        "practice": "https://us04web.zoom.us/j/2249797286?pwd=6Wm5PDHTe8UVskv6B9KzUrtkKFRoHJ.1"
    },
    "oopergonomika": {
        "name": "ООП та ергономіка",
        "lecture": "https://us04web.zoom.us/j/9522400936?pwd=TytZbEpTRmI4b2tpcCtaRGV6OElqUT09",
        "practice": "https://us05web.zoom.us/j/2857853059?pwd=SFdwMml5NU9pRUVVa3Rtbk9FUVVCdz09"
    },
    "physics ": {
        "name": "Фізика",
        "lecture": "https://us05web.zoom.us/j/2635000807?pwd=UhDW2PhykD3CLNgA8t10P6Uhcz6cGz.1",
        "practice": "https://us05web.zoom.us/j/2635000807?pwd=UhDW2PhykD3CLNgA8t10P6Uhcz6cGz.1"
    },
    "graphics": {
        "name": "Інженерна та комп'ютерна графіка",
        "practice": "https://us02web.zoom.us/j/4563312987?pwd=TnRHRVFiaElYUDdEK3podXpxeHdJQT09",
    },
    "ukranian":{
        "name": "Українська мова",
        "practice": "https://us04web.zoom.us/j/8106427323?pwd=TVh5VGhTbGJhS1A3VmZZdlRENHc2dz09&omn=78000306074",
    },
    "philosophy": {
        "name": "Філософія",
        "practice": "https://us04web.zoom.us/j/2159929360?pwd=Qm5wR3pja1R2dUd5UnkyeGhUWEZmQT09",
    },
    "pe": {
        "name": " Фізичне виховання",
        "activities": [
            {
                "type": "Практика",
                "teacher": "Єфремова",
                "link": "https://us02web.zoom.us/j/3658027885?pwd=THE2WTZ3Vlh0WEcxMm9OUFZzQU1IQT09",
            },
            {
                "type": "Практика",
                "teacher": "Лучко",
                "link": "https://us02web.zoom.us/j/3671300800?pwd=SWRqclE0c3Ird250Y1FWYWFUVytCQT09",
            },
             {
                "type": "Практика",
                "teacher": "Дорофєєва",
                "link": "https://us05web.zoom.us/j/86159528905?pwd=fulnUEDmwVx8I82nI04uQknf2qKG6Z.1",
            },
             
        ]
    },
   
}

# КОМАНДА /link
@dp.message(Command("link"))
async def show_subjects(message: types.Message):
    builder = InlineKeyboardBuilder()
    for key, data in SUBJECTS.items():
        builder.row(types.InlineKeyboardButton(text=data["name"], callback_data=f"sub_{key}"))
    
    await message.answer("Оберіть предмет:", reply_markup=builder.as_markup())

# ОБРОБКА КНОПОК ПРЕДМЕТІВ
@dp.callback_query(F.data.startswith("sub_"))
async def show_details(callback: types.CallbackQuery):
    key = callback.data.split("_")[1]
    
    if key not in SUBJECTS:
        await callback.answer("Помилка: предмет не знайдено")
        return

    item = SUBJECTS[key]
    builder = InlineKeyboardBuilder()

    # Логіка для фізри (список вчителів)
    if "activities" in item:
        for act in item["activities"]:
            btn_text = f"📝 {act['type']} ({act['teacher']})"
            builder.row(types.InlineKeyboardButton(text=btn_text, url=act['link']))
    
    # Логіка для звичайних предметів (без слова "Викладач", якщо його не вказано)
    else:
        t = item.get("teacher")
        t_suffix = f" ({t})" if t else ""

        if "lecture" in item:
            builder.row(types.InlineKeyboardButton(text=f"👨‍🏫 Лекція{t_suffix}", url=item["lecture"]))
        if "practice" in item:
            builder.row(types.InlineKeyboardButton(text=f"📝 Практика{t_suffix}", url=item["practice"]))

    builder.row(types.InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_list"))
    
    # Редагуємо повідомлення та ОБОВ'ЯЗКОВО відповідаємо на callback, щоб прибрати завантаження
    try:
        await callback.message.edit_text(f"Вибрано: {item['name']}", reply_markup=builder.as_markup())
        await callback.answer()
    except Exception as e:
        logging.error(f"Error editing message: {e}")
        await callback.answer()

# КНОПКА НАЗАД
@dp.callback_query(F.data == "back_to_list")
async def go_back(callback: types.CallbackQuery):
    # Створюємо клавіатуру наново для головного меню
    builder = InlineKeyboardBuilder()
    for key, data in SUBJECTS.items():
        builder.row(types.InlineKeyboardButton(text=data["name"], callback_data=f"sub_{key}"))
    
    await callback.message.edit_text("Оберіть предмет:", reply_markup=builder.as_markup())
    await callback.answer()

# ЗАПУСК
async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass