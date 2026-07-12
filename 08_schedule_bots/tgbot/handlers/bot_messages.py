from aiogram import Router, F, Bot
from aiogram.types import Message, URLInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.context import FSMContext
from keyboards import reply, inline
from data.parsingsite import WebsiteParser
from data.database import db, UserTG
from utils.states import checkstats, gpt
import asyncio
import g4f
import re

router = Router()

# @router.message(F.text.lower() == "расписание")
# async def rasp(message: Message): 
#     await message.reply("ok", reply_markup=inline.links)

@router.message(F.text.lower() == "расписание")
async def raspisanie(message: Message):
  user_id = message.from_user.id
  user = UserTG.get_or_none(UserTG.user_id == user_id)  # находим пользователя в базе данных
  if user is not None:
    keyboard = reply.rasp(user.role)  # создаем клавиатуру в зависимости от роли пользователя
  else: keyboard = reply.rasp(None)
  await message.answer("✔ Выберите категорию:", reply_markup=keyboard)
  
  # msg = message.text.lower()
  # if msg == "ссылки":
  #     await message.answer(..)

# @router.message(  )
# async def echo_sticker(message: Message):
#   await message.reply(f"File ID стикера: {message.sticker.file_id}")

@router.message(F.text.lower() == "последняя новость")
async def news(message: Message, bot: Bot):
  try:
    loading = await bot.send_message(message.from_user.id, "⏳ Loading..")
    parser = WebsiteParser(None, 6, None)
    url = await parser.run()
    await bot.edit_message_text(chat_id=message.from_user.id, message_id=loading.message_id, text=(url[0] + url[1]))
  except:
    await bot.edit_message_text(chat_id=message.from_user.id, message_id=loading.message_id, text="Сайт не работает")

@router.message(F.text.lower() == "вопрос - ответ")
async def question_answer(message: Message):
  await message.answer("<u>Вопрос - Ответ:</u>"
  "\n<b>█➤ У вас есть общежитие?</b>"
  "\n Общежитеие не предоставляем"
  "\n\n<b>█➤ Подскажите пожалуйста есть ли проходной балл?</b>"
  "\n Проходной балл формируется после окончания конкурса."
  "\n\n<b>█➤ Подскажите пожалуйста возможен ли перевод?</b>"
  "\nПеревод возможен только после собеседования и предоставления академческой справки.. \nЗапись по телефону  4098791 (учебная часть)"
  "\n\nРасписание занятий находится на нашем сайте: spbtk.ru/raspisanie/"
  "\nТелефон приемной комиссии (812) 409-88-83", disable_web_page_preview=True)

@router.message(F.text.lower() == "расписание звонков")
async def zvon(message: Message):
  await message.answer("📅 Расписание звонков:"
  "\n Разговоры о важном 🕖 8:30 - 9:00 (только понедельник)"
  "\n 1 пара 🕣 09:00-10:30"
  "\n 2 пара 🕙 10:50-12:20"
  "\n 3 пара 🕛 12:40-14:10"
  "\n 4 пара 🕐 14:30-16:00"
  "\n 5 пара 🕓 16:05-17:35"
  "\n 6 пара 🕟 17:40-19:10 ")
  
@router.message(F.text.lower() == "разговоры о важном")
async def pn(message: Message, bot: Bot):
  try:
    message = await bot.send_message(message.from_user.id, "⏳ Loading..")
    parser = WebsiteParser(None, 5, None)
    url = await parser.run()
    # я устал чё я делаю
    if not url:
      await bot.edit_message_text(chat_id=message.chat.id, message_id=message.message_id, text="Изображение отсутствует на сайте")
    else:
      # bytePhoto = await get_data_from_link(link=url)
      # photo = await PhotoMessageUploader(bot.api, generate_attachment_strings=True).upload(bytePhoto)
      # await bot.api.messages.edit(peer_id=message.peer_id, message=f'«Разговоры о важном»:', message_id=loading, attachment=photo)
  
  

      # изменение текстового сообщения на фотографию
      # await bot.edit_message_media(chat_id=message.chat.id,
      #   message_id=message.message_id,
      #   media=URLInputFile(url))
      
      # Отправка файла по ссылке
      image_from_url = URLInputFile(url)
      await message.answer_photo(
          image_from_url,
          caption="«Разговоры о важном»"
      )
      # Удаляем исходное текстовое сообщение
      try:
        await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
      except:
        pass
  except:
    await bot.edit_message_text(chat_id=message.chat.id, message_id=message.message_id, text="Сайт не работает")

@router.message(F.text.lower() =="chatgpt")
async def news(message: Message):
  await message.answer("<b>ChatGPT</b> - это ИИ, который создает текст по вашим сообщениям. Вы можете разговаривать с ним на разных языках и темах ☺.\n⚠️ <b>ChatGPT</b> не запоминает контекст, прошлые сообщения. Это значит, что каждый раз, когда вы начинаете разговор с <b>ChatGPT</b>, он не будет знать, что вы говорили раньше. ⚠️\n\nЧтобы его активировать, введите '? ваш запрос'.\nНапример: '? Предложи идею для оригинального подарка.' \nУдачи 😉")

@router.message(gpt.stop)
async def ignore_gpt(message: Message, bot: Bot):
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
  except:
    pass
  await message.answer("Подождите когда ChatGPT ответит.")

# @router.message(F.text.lower().in_(["? <text>", "?<text>"]))
@router.message(F.text.startswith('?'))
async def chatgpt(message: Message, bot: Bot, state: FSMContext):
  text = message.text[1:].strip()  # Удалить символ "?" и пробелы
  message_id = await bot.send_message(message.chat.id, "ChatGPT думает..")
  await state.set_state(gpt.stop)
  await run_provider(text, message, message_id, bot, state)

@router.message(gpt.stop)
async def run_provider(text, message, message_id, bot, state):
  try:
    response = await g4f.ChatCompletion.create_async(
      model=g4f.models.gpt_35_long,
      messages=[{"role": "user", "content": text}]
    )
    try:
      await bot.edit_message_text(chat_id=message.chat.id, message_id=message_id.message_id, text=f"ChatGPT: {response}", parse_mode=None)
    except Exception:
      try:
        max_length = 4000  # Максимальная длина сообщения в VK
        if len(response) > max_length:
          # текст на части
          parts = [response[i:i+max_length] for i in range(0, len(response), max_length)]
          await bot.edit_message_text(chat_id=message.chat.id, message_id=message_id.message_id, text=f"ChatGPT: {parts[0]}", parse_mode=None)
          for part in parts[1:]:
            await message.answer(part, parse_mode=None)
        else:
          await message.answer("Ошибка, ChatGPT временно или больше не работает.\nПопробуйте повторить запрос позже..")
      except:
        await message.answer("Ошибка, ChatGPT временно или больше не работает.\nПопробуйте повторить запрос позже..")
  except Exception as e:
    await message.answer("Ошибка, ChatGPT временно или больше не работает.\nПопробуйте повторить запрос позже..")
  await state.clear()
    
@router.message(F.text.lower() == 'сайт колледжа')
async def rasp(message: Message):
  await message.answer("Нажмите на кнопку для перехода на сайт колледжа.", reply_markup=inline.links)
  
  
@router.message(F.text.lower() == 'статистика')
async def stats(message: Message):
  await message.answer("Выберите раздел:", reply_markup=inline.stats)
    
@router.callback_query(F.data == 'group_stats')
async def group_stats(call: CallbackQuery, state: FSMContext, bot: Bot):
  await call.answer()
  # await call.message.answer("Введите номер группы")
  bt = await call.message.edit_text("Введите номер группы")
  await state.update_data(removebt=bt)
  await state.set_state(checkstats.Group)
    
@router.message(checkstats.Group)
async def group_stats(message: Message, state: FSMContext, bot: Bot):
  try:
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
  except:
    pass
  data = await state.get_data()
  bt = data['removebt']
  await bot.edit_message_text(chat_id=message.chat.id, message_id=bt.message_id, text="Загрузка..")
  user = UserTG.get_or_none(UserTG.user_id == message.chat.id)  # находим пользователя в базе данных
  if user is None or user.role not in ['admin', 'adminup']:
    await state.clear()
    return await bot.edit_message_text(chat_id=message.chat.id, message_id=bt.message_id, text="У вас нет доступа.")
  if user.role in ['admin', 'adminup']:
    if message.text.isdigit() and len(message.text) >=3 and int(message.text) < 500:
      group = message.text
      await state.clear()
    else:
      await bot.edit_message_text(chat_id=message.chat.id, message_id=bt.message_id, text="Номер группы должен быть трехзначным числом, не превышающим 500. Пожалуйста, убедитесь, что ваш номер группы соответствует этим критериям.\nВведите номер группы заново.")
      return await state.set_state(checkstats.Group)
    
    groups = UserTG.select().where(UserTG.user_group == group)
    resp = ""
    users_str = ""
    for user in groups:
      chat = await bot.get_chat(user.user_id)
      users_str += f"{chat.username}: ({user.user_id}), "
    resp += f"\nПользователи <b><u>{group}</u></b> группы:\n{users_str[:-2]}\n"

    max_length = 4000  # Максимальная длина сообщения в Telegram
    if len(resp) > max_length:
      # текст на части
      parts = [resp[i:i+max_length] for i in range(0, len(resp), max_length)]
      await bot.edit_message_text(chat_id=message.chat.id, message_id=bt.message_id, text=parts[0])
      for part in parts[1:]:
        await bot.send_message(chat_id=message.chat.id, text=part)
        await asyncio.sleep(1)  # задержка в 1 секунду
    else: await bot.edit_message_text(chat_id=message.chat.id, message_id=bt.message_id, text=resp)
    
    
@router.callback_query(F.data == "full_stats")
async def full_stats(call: CallbackQuery, state: FSMContext, bot: Bot):
  # try:
  await call.answer()
  await state.clear()
  await call.message.edit_text("Загрузка..")
  user = UserTG.get_or_none(UserTG.user_id == call.from_user.id)  # находим пользователя в базе данных
  if user is None or user.role not in ['admin', 'adminup']:
    return await call.message.edit_text("У вас нет доступа.")
  if user.role in ['admin', 'adminup']:
  # if message.from_user.id == 767017114:
    groups = UserTG.select(UserTG.user_group).distinct().where(UserTG.user_group != '').order_by(UserTG.user_group)
    resp = ""
    for group in groups:
      users_in_group = UserTG.select().where((UserTG.user_group == group.user_group) & (UserTG.user_group != ' '))
      users_str = ""
      for user in users_in_group:
        chat = await bot.get_chat(user.user_id)
        users_str += f"{chat.username}: ({user.user_id}), "
      resp += f"<b><u>{group.user_group}</u></b>:\n{users_str[:-2]}\n"
      # users_str = ', '.join([f"{user.user_id}" for user in users_in_group])
      # resp += f"{group.user_group}:\n{users_str}\n"
    
    users_with_role = UserTG.select().where(UserTG.role != "", UserTG.role.is_null(False))
    users_str = ""
    for user in users_with_role:
      chat = await bot.get_chat(user.user_id)
      users_str += f"{chat.username}: ({user.user_id}) <b>{user.role}</b>, "
    resp += f"Пользователи с ролью:\n{users_str[:-2]}"
    # users_str = ', '.join([f"{user.user_id} {user.role}" for user in users_with_role])
    # resp += f"Пользователи с ролью:\n{users_str}"
      
    users_in_notifications = UserTG.select().where((UserTG.notifications == True) | (UserTG.notifications_teacher == True))
    users_str = ""
    for user in users_in_notifications:
      chat = await bot.get_chat(user.user_id)
      users_str += f"{chat.username}: ({user.user_id}), "
    resp += f"\nПользователи с вкл. увед.:\n{users_str[:-2]}\n"
    # users_str = ', '.join([f"{user.user_id}" for user in users_in_notifications])
    # resp += f"\nПользователи с вкл. увед.:\n{users_str}\n"
    max_length = 4000  # Максимальная длина сообщения в Telegram
    if len(resp) > max_length:
      # текст на части
      parts = [resp[i:i+max_length] for i in range(0, len(resp), max_length)]
      await call.message.edit_text(parts[0])
      for part in parts[1:]:
        await call.message.answer(part)
        await asyncio.sleep(1)  # задержка в 1 секунду
    else: await call.message.edit_text(resp)
    # await bot.api.messages.send(peer_id=message.peer_id, message=resp, random_id=random.getrandbits(64))
  
@router.message(F.text.lower() == 'админ команды')
async def admin_help(message: Message):
  user = UserTG.get_or_none(UserTG.user_id == message.from_user.id)  # находим пользователя в базе данных
  if user is None or user.role not in ['admin', 'adminup']:
    return await message.answer("У вас нет доступа.")
  if user.role in ['admin', 'adminup']:
    await message.answer("<b>/добавить user_id role</b> - добавить роль пользователю (admin или adminup)\n<b>/удалить user_id</b> - удалить роль у пользователя\n<b>/удалитьбд user_id</b> - удалить пользователя из базы данных")
  
@router.message(F.text)
async def echo(message: Message):
  if re.search(r'\bобщежити[иея]?\b', message.text, re.IGNORECASE):
    return await message.reply("Добрый день, общежитеие не предоставляем")
  if re.search(r'\bпроходн[оы]?[мй]?[у]? бал[л]?(ом|е|а|у)?\b', message.text, re.IGNORECASE):
    return await message.reply("Добрый день, проходной балл формируется после окончания конкурса.")
  if re.search(r'\b(перевод[е]?|перевестись)\b', message.text, re.IGNORECASE):
    return await message.reply("Перевод возможен только после собеседования и предоставления академческой справки.. \nЗапись по телефону 4098791 (учебная часть).")
  if re.search(r'\b(телефон[ае]? при[её]?мн[ао][яй]? комисси[ия]?|при[её]?мн[ао][яй]? комисси[ия]?|телефон[ае]? комисси[ия]?)\b', message.text, re.IGNORECASE):
    return await message.reply("Телефон приемной комиссии (812) 409-88-83")
  await message.reply("Такой команды не существует.\nПожалуйста, введите команду <b>/help</b> или нажмите на кнопку ниже, чтобы увидеть список доступных команд.", reply_markup=inline.helps)