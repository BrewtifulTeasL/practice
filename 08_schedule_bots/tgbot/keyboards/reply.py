from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, KeyboardButtonPollType
from data.database import db, UserTG

start = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Расписание"),
            KeyboardButton(text="Уведомления"),
        ],
        [
            KeyboardButton(text="Последняя новость"),
            KeyboardButton(text="Вопрос - Ответ"),
        ],
        [
            KeyboardButton(text="ChatGPT"),
        ],
        [
            KeyboardButton(text="Сайт колледжа"),
        ]
    ],
    resize_keyboard=True, #изменить размер кнопок в маленькие
    one_time_keyboard=False, #после 1 исп. будет скрываться
    input_field_placeholder="Выберите действие из меню",
    selective=True #в чатах будет активной ток у того кто вызвал её, false - у всех пользователей
)

def rasp(user_role):
    keyboard = [
        [
            KeyboardButton(text="Студент"),
            KeyboardButton(text="Преподаватель")
        ],
        [
            KeyboardButton(text="Расписание звонков"),
            KeyboardButton(text="Разговоры о важном")
        ]]
    if user_role in ['admin', 'adminup']:
        keyboard.append([KeyboardButton(text="Статистика"), KeyboardButton(text="Админ команды")])  # для администраторов
    keyboard.append([KeyboardButton(text="➤ Назад")])  # для администраторов
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, input_field_placeholder="Выберите действие из меню")

rkey= ReplyKeyboardRemove()