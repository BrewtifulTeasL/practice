from aiogram import Router, types, Bot, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandObject, CommandStart
from keyboards import reply
from data.database import db, UserTG

import random

router = Router()

@router.message(F.text == "➤ Назад")
@router.message(Command(commands=["start","help","начать", "Начать", "помощь", "хелп", "команды"]))
async def command(message: Message, bot: Bot):
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
  except:
    pass
  await bot.send_message(message.chat.id,"Выберите раздел, нажав на кнопку:"
  "\n Возникли <b>вопросы</b>, нашли <b>баг</b> или <b>ошибку</b> у бота: t.me/itbfs\nvk.com/fridenlegit", reply_markup=reply.start, disable_web_page_preview=True)

@router.callback_query(F.data == 'command')
async def command1(call: CallbackQuery, bot: Bot):
  if isinstance(call, CallbackQuery):
    await call.answer()
    try:
      await bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
    except:
      pass
  await bot.send_message(call.message.chat.id,"Выберите раздел, нажав на кнопку:"
  "\n Возникли <b>вопросы</b>, нашли <b>баг</b> или <b>ошибку</b> у бота: t.me/itbfs\nvk.com/fridenlegit", reply_markup=reply.start, disable_web_page_preview=True)

@router.message(Command(commands=["rn","random"]))
async def get_random(message: Message, command: CommandObject):
  a, b = [int(n) for n in command.args.split("-")]
  rnum = random.randint(a,b)
  await message.answer(f"Random: {rnum}")
  
@router.message(Command("удалить"))
async def delete_admin(message: Message): 
  user = UserTG.get_or_none(UserTG.user_id == message.from_user.id)  # находим пользователя в базе данных
  if user is None or user.role not in ['adminup']:
    if message.from_user.id == 767017114:
      pass
    else: return await message.answer("У вас нет доступа.")
  try:
    user_id = message.text.split()[1]  # получаем ID пользователя из сообщения
  except:
    return await message.answer(f"Вы не ввели id пользователя\n Ваш id {message.from_user.id}")
  if user.role in ['adminup'] or message.from_user.id == 767017114:
    try:
      user = UserTG.get_or_none(UserTG.user_id == user_id)
      if user is not None and user.role == 'admin' or user.role == 'adminup':
        user.role = ""
        user.save()
        await message.answer(f"Пользователь с ID {user_id} удален из администраторов.\n{message.from_user.id}")
      else:
        await message.answer(f"Пользователь с ID {user_id} не является администратором.\n{message.from_user.id}")
    except:
      await message.answer("Ошибка")

@router.message(Command("удалитьбд"))
async def delete_admin(message: Message):
  user = UserTG.get_or_none(UserTG.user_id == message.from_user.id)  # находим пользователя в базе данных
  if user is None or user.role not in ['adminup']:
    if message.from_user.id == 767017114:
      pass
    else: return await message.answer("У вас нет доступа.")
  try:
    user_id = message.text.split()[1]
  except:
    return await message.answer(f"Вы не ввели id пользователя\n Ваш id {message.from_user.id}")
  if user.role in ['adminup'] or message.from_user.id == 767017114:
    try:
      user = UserTG.get_or_none(UserTG.user_id == user_id)
      if user is not None:
        user.delete_instance()
        user.save()
        await message.answer(f"Пользователь с ID {user_id} удален из бд.\n{message.from_user.id}")
      else:
        await message.answer(f"Пользователь с ID {user_id} нету в бд.\n{message.from_user.id}")
    except:
      await message.answer("Ошибка")
      
@router.message(Command("добавить"))
async def give_admin(message: Message):
  user = UserTG.get_or_none(UserTG.user_id == message.from_user.id)  # находим пользователя в базе данных
  if user is None or user.role not in ['adminup']:
    if message.from_user.id == 767017114:
      pass
    else: return await message.answer("У вас нет доступа.")
  try:
    user_id, roles = message.text.split()[1:]
  except:
    return await message.answer(f"Вы не ввели id или role пользователя\n Ваш id {message.from_user.id}")
  if roles not in ['admin', 'adminup']:
    return await message.answer("Ошибка. Список существующих ролей: admin, adminup.")
  if user.role in ['adminup'] or message.from_user.id == 767017114:
    try:
      user = UserTG.get_or_none(UserTG.user_id == user_id)
      if user is None:
        user = UserTG.create(user_id = user_id)
      if user.role != 'admin' and user.role != 'adminup':
        user.role = roles
        user.save()
        await message.answer(f"Пользователь с ID {user_id} добавлен в {user.role}.\n{message.from_user.id}")
      else:
        await message.answer(f"Пользователь с ID {user_id} имеет роль {user.role}.\n{message.from_user.id}")
    except:
      await message.answer("Ошибка")