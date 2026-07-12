from aiogram import Router, F, Bot, types
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import asyncio

from config_reader import config
from utils.states import ConversationData
from data.database import db, UserTG
# from keyboards.builders import savesgroup, savesteacher
# from keyboards.reply import rkey
import string
from keyboards import inline, reply

router = Router()

async def keyboards(user_id):
  user = UserTG.get_or_none(UserTG.user_id == user_id)  # находим пользователя в базе данных
  if user is not None:
    keyboard = reply.rasp(user.role)  # создаем клавиатуру в зависимости от роли пользователя
  else: keyboard = reply.rasp(None)
  return keyboard

@router.callback_query(F.data == 'startconv')
async def start_conversation(call: CallbackQuery, state: FSMContext):
    await call.answer()
    user_id = call.from_user.id
    user = UserTG.get_or_none(UserTG.user_id == user_id)
    if user is None or user.role != "admin" and user.role != "adminup":
        kb = [
            [types.KeyboardButton(text="Ввести ключ доступа")],
            [types.KeyboardButton(text="➤ Отмена")]
        ]
        keyboard = types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True, one_time_keyboard=True, input_field_placeholder="Выберите действие из меню",)
        await state.set_state(ConversationData.Admin)
        return await call.message.answer("У вас нет прав 😔.", reply_markup=keyboard)
    await state.set_state(ConversationData.Setmessage)
    buttons = [
        [
            types.InlineKeyboardButton(text="➤ Отмена", callback_data="cancel"),
            types.InlineKeyboardButton(text="Группа", callback_data="group")
        ],
    ]
    
    if user is not None and user.role == "adminup":
      buttons.append([InlineKeyboardButton(text="Всем", callback_data="all"), InlineKeyboardButton(text="Преподавателям", callback_data="teacher")])
      keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
      return await call.message.edit_text("При выборе опции “Группа”, сообщение будет отправлено всем участникам выбранной группы. Если же вы выберете “Всем”, сообщение будет доставлено всем, кто сохранён в категориях “Учителя” и “Студенты”.\n\nВыберите получателей сообщений 😊", reply_markup=keyboard)
    else:
      keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
      # return call.message.answer("При выборе опции “Группа”, сообщение будет отправлено всем участникам выбранной группы 😊.", reply_markup=keyboard)
      return await call.message.edit_text("При выборе опции “Группа”, сообщение будет отправлено всем участникам выбранной группы 😊.", reply_markup=keyboard)
    

@router.callback_query(lambda c: c.data in ['group', 'all', 'cancel', 'teacher'], ConversationData.Setmessage)
async def option(call: CallbackQuery, state: FSMContext, bot: Bot):
  buttons = [
      [
          types.InlineKeyboardButton(text="➤ Отмена", callback_data="cancel"),
      ],
  ]
  keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
  
  if call.data == "group":
    await state.set_state(ConversationData.Group)
    await call.message.edit_text("Введите номер группы", reply_markup=keyboard)
    # await bot.send_message(call.from_user.id, "Введите номер группы", reply_markup=keyboard)
    
  if call.data == "teacher":
    await state.set_state(ConversationData.MessageText)
    await state.update_data(Group="teacher")
    await call.message.edit_text("Введите сообщение", reply_markup=keyboard)
    
  elif call.data == "all":
    await state.set_state(ConversationData.MessageText)
    await call.message.edit_text("Введите сообщение", reply_markup=keyboard)
  elif "cancel" in call.data:
    await state.clear()
    keyboard = await keyboards(call.from_user.id)
    try:
      await bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
    except:
      pass
    await call.message.answer("Вы отменили отправку", reply_markup=keyboard)
  await call.answer()
    
@router.message(ConversationData.Setmessage)
async def messagecancel(message: Message, state: FSMContext, bot: Bot):
  await state.clear()
  keyboard = await keyboards(message.from_user.id)
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
  except:
    pass
  await message.answer("Нет ничего, кроме разделов <b>“Группа”, “Всем” и “Преподавателям”</b>.\nВы отменили отправку", reply_markup=keyboard)
# @router.message(ConversationData.Group)
# async def process_groupr(message: types.Message, state: FSMContext):
#     # Сохраняем текст сообщения пользователя в state
#     await state.update_data(Group=message.text)
#     await state.set_state(ConversationData.Callback)
    
@router.callback_query(F.data == "cancel", ConversationData.MessageText)
@router.callback_query(F.data == "cancel", ConversationData.Group)
async def message_cancel(call: CallbackQuery, state: FSMContext, bot: Bot):
    await call.answer()
    await state.clear()
    keyboard = await keyboards(call.from_user.id)
    try:
      await bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
      await bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id-1)
    except:
      pass
    return await call.message.answer("Вы отменили отправку", reply_markup=keyboard)
    
@router.message(ConversationData.Group)
async def group_conversation(message: Message, state: FSMContext, bot: Bot):
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
  except:
    pass
  group = message.text
  # if call.data and "cancel" in call.data:
  #   user_id = call.from_user.id
  #   user = UserTG.get_or_none(UserTG.user_id == user_id)  # находим пользователя в базе данных
  #   if user is not None:
  #       keyboard = reply.rasp(user.role)  # создаем клавиатуру в зависимости от роли пользователя
  #   else: keyboard = reply.rasp(None)
  #   await call.message.answer("Вы отменили отправку", reply_markup=keyboard)
  #   await state.clear()
  #   return await call.answer()
  if isinstance(group, str) and group.isdigit() and len(group) >=3 and int(group) < 500:
    await state.update_data(Group=group)
    buttons = [
        [
            types.InlineKeyboardButton(text="➤ Отмена", callback_data="cancel"),
        ],
    ]
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await state.set_state(ConversationData.MessageText)
    await state.update_data(Group=group)
    user_ids = [user.user_id for user in UserTG.select().where(UserTG.user_group == group)]
    check_users=[]
    for user_id in user_ids:
        # await bot.forward_message(message.chat.id, user, message.message_id)
      user = await bot.get_chat(user_id)
      check_users.append(f"{user.username}")
    await message.answer(f"Сообщение будет отправлено следующим пользователям: {', '.join(check_users)}\nВсего: {len(check_users)}")
    await bot.send_message(message.from_user.id, "Введите сообщение", reply_markup=keyboard)
  else:
    await state.set_state(ConversationData.Group)
    buttons = [
        [
            types.InlineKeyboardButton(text="➤ Отмена", callback_data="cancel"),
        ],
    ]
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    return await message.answer("Номер группы должен быть трехзначным числом, не превышающим 500. Пожалуйста, убедитесь, что ваш номер группы соответствует этим критериям.\nВведите номер группы заново.", reply_markup = keyboard)

@router.callback_query(F.data == "cancel", ConversationData.MessageText)
async def message_cancel2(call: CallbackQuery, state: FSMContext, bot: Bot):
  await call.answer()
  await state.clear()
  keyboard = await keyboards(call.from_user.id)
  try:
    await bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
    await bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id-1)
  except:
    pass
  return await call.message.answer("Нет ничего, кроме разделов <b>“Группа”, “Всем” и “Преподавателям”</b>.\nВы отменили отправку", reply_markup=keyboard)

@router.message(ConversationData.MessageText)
async def message_conversation(message: Message, state: FSMContext, bot: Bot):
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
  except:
    pass
  data = await state.get_data()
  if 'Group' in data:
    group = data['Group']
  else: group = None
  keyboard = await keyboards(message.from_user.id)
  active_users = 0
  if group and group != "teacher":
    user_ids = [user.user_id for user in UserTG.select().where(UserTG.user_group == group)]
    # user_ids = [user.user_id for user in users]
    sent_users=[]
    tasks = []
    # user_ids = UserTG.select().where(UserTG.user_group == group)
    for user_id in user_ids:
        # await bot.forward_message(message.chat.id, user, message.message_id)
      # r = tasks.append(asyncio.ensure_future(send_message(bot, message, user_id)))
      r = await send_message(bot, message, user_id)
      if r is not None:
        user = await bot.get_chat(user_id)
        sent_users.append(f"{user.username}")
    await asyncio.gather(*tasks)
        # await bot.send_message(user, f"Сообщение от: {message.from_user.first_name}({message.from_user.username})\n{message.text}")
        # await bot.forward_message(message_chat, user.user_id, message_id)
    await state.clear()
    return await message.answer(f"Сообщение было отправлено и дошло до следующих пользователей: {', '.join(sent_users)}\nВсего: {len(sent_users)}")
    
  elif group and group == "teacher":
    user_ids = [user.user_id for user in UserTG.select().where(UserTG.teacher_group != "")]
    tasks = []
    for user_id in user_ids:
      # r = tasks.append(asyncio.ensure_future(send_message(bot, message, user_id)))
      r = await send_message(bot, message, user_id)
      if r is not None:
        active_users += 1
    await asyncio.gather(*tasks)

  else:
    user_ids = [user.user_id for user in UserTG.select().where((UserTG.user_group != "") | (UserTG.teacher_group != ""))]
    # users = UserTG.select().where((UserTG.user_group != "") | (UserTG.teacher_group != ""))
    # user_ids = [user.user_id for user in users]
    
    tasks = []
    for user_id in user_ids:
      # r = tasks.append(asyncio.ensure_future(send_message(bot, message, user_id)))
      r = await send_message(bot, message, user_id)
      if r is not None:
        active_users += 1
    await asyncio.gather(*tasks)

  await state.clear()
  return await message.answer(f"Сообщение доставлено\nВсего {active_users}", reply_markup=keyboard)
async def send_message(bot, message, user_id):
  try:
    caption = f"Сообщение от: {message.from_user.first_name}({message.from_user.username})"
    if message.caption:
      caption += f"\n{message.caption}"
    if message.photo:
      await bot.send_photo(user_id, message.photo[-1].file_id, caption=caption)
    elif message.document:
      await bot.send_document(user_id, message.document.file_id, caption=caption)
    elif message.video:
      await bot.send_video(user_id, message.video.file_id, caption=caption)
    elif message.sticker:
      await bot.send_sticker(user_id, message.sticker.file_id)
    elif message.audio:
      await bot.send_audio(user_id, message.audio.file_id)
    elif message.animation:
      await bot.send_animation(user_id, message.animation.file_id)
    elif message.voice:
      await bot.send_voice(user_id, message.voice.file_id)
    elif message.contact:
      await bot.send_contact(user_id, message.contact.file_id)
    else:
      await bot.send_message(user_id, f"{caption}\n{message.text}")
    await asyncio.sleep(.05)
    return user_id
  except:
    await message.answer(f"Ошибка при отправке сообщения пользователю {user_id}. Удаление из базы данных. \nПродолжение отправки другим пользователям.")
    UserTG.delete().where(UserTG.user_id == user_id).execute()
    return None
  # await bot.send_message(user_id, f"Сообщение от: {message.from_user.first_name}({message.from_user.username})\n{message.text}")
    
@router.message(ConversationData.Admin)
async def admin_conversation(message: Message, state: FSMContext, bot: Bot):
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
  except:
    pass
  if "Ввести ключ доступа" in message.text:
    await state.set_state(ConversationData.AdminFin)
    return await message.answer("Введите ключ")
  elif "➤ Отмена" in message.text:
    await state.clear()
    keyboard = await keyboards(message.from_user.id)
    try:
      await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
    except:
      pass
    return await message.answer("Вы отказались от прав, всего хорошего 😁.", reply_markup=keyboard)
  else:
    await state.clear()
    keyboard = await keyboards(message.from_user.id)
    try:
      await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
    except:
      pass
    return await message.answer("Вы ввели не правильную команду.", reply_markup=keyboard)

@router.message(ConversationData.AdminFin)
async def admin_final(message: Message, state: FSMContext, bot: Bot):
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
  except:
    pass
  vkp = config.vkp.get_secret_value()
  if message.text == vkp:
    user_id = message.from_user.id
    user, created = UserTG.get_or_create(user_id=user_id, defaults={'role': 'admin'})
    if not created:
      user.role = 'admin'
    user.save()
    buttons = [
        [
            types.InlineKeyboardButton(text="Отправить сообщение", callback_data="startconv"),
            types.InlineKeyboardButton(text="➤ Отмена", callback_data="cancel2"),
        ],
    ]
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons, resize_keyboard=True, one_time_keyboard=True)
    await state.set_state(ConversationData.AdminFin)
    # keyboard = Keyboard(one_time=True)
    # keyboard.add(Text("Отправить сообщение", payload={"cmd": "startconv"}), color = KeyboardButtonColor.POSITIVE)
    # keyboard.row()
    # keyboard.add(Text("➤ Отмена"), color = KeyboardButtonColor.SECONDARY)
    try:
      await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
      await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-3)
    except:
      pass
    return await message.answer("Теперь у вас есть права для отправки сообщений!", reply_markup=keyboard)
  # elif "➤ Отмена" in message.text:
  #   await state.clear()
  #   keyboard = await keyboards(message.from_user.id)
  #   return await message.answer("Вы отказались от прав, всего хорошего 😁.", reply_markup=keyboard)
  else:
    buttons = [
        [
            types.InlineKeyboardButton(text="➤ Отмена", callback_data="cancel"),
        ],
    ]
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons, resize_keyboard=True, one_time_keyboard=True)
    # await state.set_state(ConversationData.AdminFin)
    try:
      await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
      await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-3)
    except:
      pass
    return await message.answer("Неверный ключ 😥.\nВведите ключ заново или нажмите кнопку 'Отмена' снизу", reply_markup=keyboard)
    
@router.callback_query(lambda c: c.data in ['cancel', 'cancel2'], ConversationData.AdminFin)
async def message_cancel(call: CallbackQuery, state: FSMContext, bot: Bot):
  await state.clear()
  await call.answer()
  keyboard = await keyboards(call.from_user.id)
  try:
    await bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
  except:
    pass
  if call.data == "cancel": return await call.message.answer("Вы отказались от прав, всего хорошего 😁.", reply_markup=keyboard)
  elif call.data == "cancel2": return await call.message.answer("Вы отменили отправку.", reply_markup=keyboard)
    