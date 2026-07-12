from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from keyboards import builders, inline
from contextlib import suppress
from data.database import db, UserTG
from data.parsingsite import WebsiteParser

router = Router()
    
#####
@router.message(F.text.lower() == "студент")
async def nextrasp_group(message: Message, bot: Bot):
  user_id = str(message.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
  except:
    pass
  await bot.send_message(message.from_user.id, f'📅 Выберите день расписания 📅\n{f"Выбрана {user.user_group} группа" if user is not None and user.user_group is not None else ""}', reply_markup=await inline.buttongroup(True))
    
@router.callback_query(F.data == 'nextrasp_group')
async def nextrasp_group(call: CallbackQuery):
  await call.answer()
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  await call.message.edit_text(f'📅 Выберите день расписания 📅\n{f"Выбрана {user.user_group} группа" if user is not None and user.user_group is not None else ""}', reply_markup=await inline.buttongroup(True))
#####
#####
@router.message(F.text.lower() == "преподаватель")
async def nextrasp_teacher(message: Message, bot: Bot):
  user_id = str(message.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
  except:
    pass
  await bot.send_message(message.from_user.id, f'📅 Выберите день расписания 📅\n{f"Выбрана фамилия: {user.teacher_group}" if user is not None and user.teacher_group is not None else ""}', reply_markup=await inline.buttonteacher(True))
  
@router.callback_query(F.data == 'nextrasp_teacher')
async def nextrasp_teacher(call: CallbackQuery):
  await call.answer()
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  await call.message.edit_text(f'📅 Выберите день расписания 📅\n{f"Выбрана фамилия: {user.teacher_group}" if user is not None and user.teacher_group is not None else ""}', reply_markup=await inline.buttonteacher(True))
#####

#отправка расписания
@router.callback_query(F.data == 'rasp_friday')
async def rasp_friday(call: CallbackQuery, bot: Bot):
  await call.message.edit_text("⏳ Loading..")
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  if user is not None and user.user_group is not None and user.user_group != "":
    group = user.user_group
    parser = WebsiteParser(group, 2, "m")
    await parser.fetch_page()
    result = await parser.run()
    # user.delete_instance()
    await call.message.edit_text(text=result, reply_markup=await inline.buttongroup(False))
    await call.answer()
  else:
    await call.message.edit_text(text="Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", reply_markup=await inline.buttongroup(False))
    return

@router.callback_query(F.data == 'rasp_friday_p')
async def rasp_friday_p(call: CallbackQuery, bot: Bot):
  await call.message.edit_text("⏳ Loading..")
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    group = user.teacher_group
    parser = WebsiteParser(group, 2, "t")
    await parser.fetch_page()
    result = await parser.run()
    await call.message.edit_text(text=result, reply_markup=await inline.buttonteacher(False))
    await call.answer()
  else:
    await call.message.edit_text(text="Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу." , reply_markup=await inline.buttonteacher(False))
    return

@router.callback_query(F.data == 'rasp_monday')
async def rasp_monday(call: CallbackQuery, bot: Bot):
  await call.message.edit_text("⏳ Loading..")
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  if user is not None and user.user_group is not None and user.user_group != "":
    group = user.user_group
    parser = WebsiteParser(group, 4, "m")
    await parser.fetch_page()
    result = await parser.run()
    # user.delete_instance()
    await call.message.edit_text(text=result, reply_markup=await inline.buttongroup(False))
    await call.answer()
  else:
    await call.message.edit_text(text="Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", reply_markup=await inline.buttongroup(False))
    return

@router.callback_query(F.data == 'rasp_monday_p')
async def rasp_monday_p(call: CallbackQuery, bot: Bot):
  await call.message.edit_text("⏳ Loading..")
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    group = user.teacher_group
    parser = WebsiteParser(group, 4, "t")
    await parser.fetch_page()
    result = await parser.run()
    await call.message.edit_text(text=result, reply_markup=await inline.buttonteacher(False))
    await call.answer()
  else:
    await call.message.edit_text(text="Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу." , reply_markup=await inline.buttonteacher(False))
    return
  
@router.callback_query(F.data == 'rasp_s')
async def c(call: CallbackQuery, bot: Bot):
  await call.message.edit_text("⏳ Loading..")
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  if user is not None and user.user_group is not None and user.user_group != "":
    group = user.user_group
    parser = WebsiteParser(group, 0, "m")
    await parser.fetch_page()
    result = await parser.run()
    # user.delete_instance()
    await call.message.edit_text(text=result, reply_markup=await inline.buttongroup(False))
    await call.answer()
  else:
    # await bot.answer_callback_query(call.id, text='your text', show_alert=True)
    await call.message.edit_text(text="Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", reply_markup=await inline.buttongroup(False))
    return

@router.callback_query(F.data == 'rasp_s_p')
async def c_p(call: CallbackQuery, bot: Bot):
  await call.message.edit_text("⏳ Loading..")
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    group = user.teacher_group
    parser = WebsiteParser(group, 0, "t")
    await parser.fetch_page()
    result = await parser.run()
    await call.message.edit_text(text=result, reply_markup=await inline.buttonteacher(False))
    await call.answer()
  else:
    await call.message.edit_text(text="Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу." , reply_markup=await inline.buttonteacher(False))
    return

@router.callback_query(F.data == 'rasp_z')
async def z(call: CallbackQuery, bot: Bot):
  await call.message.edit_text("⏳ Loading..")
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  if user is not None and user.user_group is not None and user.user_group != "":
    group = user.user_group
    parser = WebsiteParser(group, 1, "m")
    await parser.fetch_page()
    result = await parser.run()
    await call.message.edit_text(text=result, reply_markup=await inline.buttongroup(False))
    await call.answer()
  else:
    await call.message.edit_text(text="Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", reply_markup=await inline.buttongroup(False))
    return

@router.callback_query(F.data == 'rasp_z_p')
async def z_p(call: CallbackQuery, bot: Bot):
  await call.message.edit_text("⏳ Loading..")
  user_id = str(call.from_user.id)
  user = UserTG.get_or_none(UserTG.user_id == user_id)
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    group = user.teacher_group
    parser = WebsiteParser(group, 1, "t")
    await parser.fetch_page()
    result = await parser.run()
    await call.message.edit_text(text=result, reply_markup=await inline.buttonteacher(False))
    await call.answer()
  else:
    await call.message.edit_text(text="Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу." , reply_markup=await inline.buttonteacher(False))
    return
  
@router.message(F.text.lower() == "уведомления")
@router.callback_query(F.data == 'notification')
async def notif_select(message: Message):
  await message.answer("Каждый день, как только расписание на следующий день станет доступно, вам будет отправлено уведомление.\n\n✔ Подписаться/Отписаться на уведомления для:", reply_markup=inline.notification)

@router.callback_query(F.data == 'notif_teacher')
async def notif_teacher(call: CallbackQuery):
  user = UserTG.get_or_none(UserTG.user_id == str(call.from_user.id))
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    if user.notifications_teacher == "False":
      user.notifications_teacher = True
      await call.answer("Вы подписались на уведомления",show_alert=True, reply_markup=inline.notification)
    else:
      user.notifications_teacher = False
      await call.answer("Вы отписались от уведомлений",show_alert=True, reply_markup=inline.notification)
    user.save()
  else:
    await call.message.answer("Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу.", reply_markup = await inline.notifget("teacher"))
    return

@router.callback_query(F.data == 'notif_group')
async def notif_group(call: CallbackQuery):
  user = UserTG.get_or_none(UserTG.user_id == str(call.from_user.id))
  if user is not None and user.user_group is not None and user.user_group != "":
    if user.notifications == "False":
      user.notifications = True
      await call.answer("Вы подписались на уведомления",show_alert=True, reply_markup=inline.notification)
    else:
      user.notifications = False
      await call.answer("Вы отписались от уведомлений",show_alert=True, reply_markup=inline.notification)
    user.save()
  else:
    await call.message.answer("Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", reply_markup = await inline.notifget("group"))
    return