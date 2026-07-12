from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

main = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='Поиск'), KeyboardButton(text='Желаемое')],
        [KeyboardButton(text='Изменить город')]
    ],
    resize_keyboard=True
)

main_search = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='Поиск')],
        [KeyboardButton(text='Изменить город')]
    ],
    resize_keyboard=True
)


def cities_list(locations):
    builder = InlineKeyboardBuilder()
    for loc in locations:
        builder.row(InlineKeyboardButton(text=loc['name'], callback_data=f"city_{loc['id']}_{loc['name'][:15]}"))
    builder.row(InlineKeyboardButton(text="Отмена", callback_data="cancel_city"))
    return builder.as_markup()


def condition_kb():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Любое", callback_data="cond_any"))
    builder.add(InlineKeyboardButton(text="Новые", callback_data="cond_new"))
    builder.add(InlineKeyboardButton(text="С пробегом", callback_data="cond_used"))
    builder.adjust(1)
    return builder.as_markup()


def transmission_kb(selected_list):
    builder = InlineKeyboardBuilder()
    options = {
        '1': 'Механика',
        '2': 'Автомат',
        '3': 'Вариатор',
        '4': 'Робот'
    }
    for key, name in options.items():
        if key in selected_list:
            text = f"✅ {name}"
        else: text = name
        builder.add(InlineKeyboardButton(text=text, callback_data=f"trans_{key}"))
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="Готово / Дальше", callback_data="trans_done"))
    return builder.as_markup()


def skip_kb():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Не важно / Пропустить", callback_data="skip_step"))
    return builder.as_markup()


def car_kb(link, car_id, page, is_last, has_next):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text='Добавить в избранное', callback_data=f'fav_{car_id}'))
    builder.add(InlineKeyboardButton(text='Ссылка', url=link))
    builder.adjust(1)

    if is_last:
        navs = []
        if page > 0:
            navs.append(InlineKeyboardButton(text='⬅️', callback_data=f'page_{page - 1}'))
        if has_next:
            navs.append(InlineKeyboardButton(text='➡️', callback_data=f'page_{page + 1}'))

        # + ряд тол если есть кнопки навигации
        if navs:
            builder.row(*navs)

        builder.row(InlineKeyboardButton(text='Стоп', callback_data='stop_search'))

    return builder.as_markup()


def fav_car_kb(link, db_id, page, is_last, has_next):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text='🗑 Удалить', callback_data=f'delfav_{db_id}_{page}'))
    builder.add(InlineKeyboardButton(text='Ссылка', url=link))
    builder.adjust(1)

    if is_last:
        navs = []
        if page > 0:
            navs.append(InlineKeyboardButton(text='⬅️', callback_data=f'favpage_{page - 1}'))
        if has_next:
            navs.append(InlineKeyboardButton(text='➡️', callback_data=f'favpage_{page + 1}'))

        if navs:
            builder.row(*navs)
    return builder.as_markup()