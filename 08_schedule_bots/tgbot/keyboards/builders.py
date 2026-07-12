from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData

# class Pagination(CallbackData, prefix="pag"):
#     action: str
#     page: int

# async def paginator(page: int=0):
#     builder = InlineKeyboardBuilder()
#     smiles = await get_json("smiles.json")
#     if page > 0: builder.add(InlineKeyboardButton(text="◀️", callback_data=Pagination(action="prev", page=page).pack()))
#     if page < len(smiles) - 1: builder.add(InlineKeyboardButton(text="▶️", callback_data=Pagination(action="next", page=page).pack()))
    
#     return builder.as_markup()


# def savesgroup(text: str | list):
#     builder = ReplyKeyboardBuilder()
#     if isinstance(text, str):
#         text = [text]
#     [builder.button(text=txt) for txt in text]
    
#     return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)

# def savesteacher(text: str | list):
#     builder = ReplyKeyboardBuilder()
#     if isinstance(text, str):
#         text = [text]
#     [builder.button(text=txt) for txt in text]
    
#     return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)