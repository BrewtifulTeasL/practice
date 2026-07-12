from vkbottle.bot import Bot, Message
from vkbottle import PhotoMessageUploader, Keyboard, Text, KeyboardButtonColor, Callback, GroupTypes, GroupEventType, CtxStorage, VKAPIError, OpenLink, BaseStateGroup, DocMessagesUploader, VoiceMessageUploader
import asyncio
import pytz
import requests
from requests.exceptions import RequestException
import random
import base64
import io
import datetime
from babel.dates import format_date
import re
import string
from io import BytesIO
from peewee import *
import g4f
import sys
# парсинг
from parsingsite import WebsiteParser
from kand_ai import Text2ImageAPI

import apibota

# подключение к бд SQLite
# db = SqliteDatabase('..\\user_database.db')
db = SqliteDatabase('../user_database.db')
# базовая модель
class BaseModel(Model):
  class Meta:
    database = db

# модель пользователя
class User(BaseModel):
  user_id = IntegerField(unique=True)
  user_group = CharField(default="")
  teacher_group = CharField(default="")
  notifications = CharField(default=False)
  notifications_teacher = CharField(default=False)
  role = CharField(default="")

class Chat(Model):
  chat_id = IntegerField(unique=True)

db.connect()
db.create_tables([User], safe=True)

vk_token = apibota.VK_ACCESS_TOKEN
vkp = apibota.VKPASSGROUPMESSAGE
bot = Bot(vk_token)
photo_uploader = PhotoMessageUploader(bot.api)


@bot.on.message(payload={"cmd": "help"})
@bot.on.message(text=["Начать", "начать", "!команды", "!помощь", "!help", "!хелп"])
async def command(message: Message):
  keyboard = Keyboard(one_time=False)
  keyboard.add(OpenLink("https://spbtk.ru/", "Сайт колледжа"))
  keyboard.row()
  keyboard.add(Text("Расписание", payload={"cmd": "rasp"}), color = KeyboardButtonColor.POSITIVE)
  keyboard.add(Text("Уведомления", payload={"cmd": "notification"}), color=KeyboardButtonColor.POSITIVE)
  keyboard.row()
  keyboard.add(Text("Последняя новость", payload={"cmd": "news"}), color = KeyboardButtonColor.PRIMARY)
  keyboard.add(Text("Вопрос - Ответ", payload={"cmd": "question_answer"}), color = KeyboardButtonColor.PRIMARY)
  keyboard.row()
  keyboard.add(Text("ChatGPT", payload={"cmd": "startgpt"}), color = KeyboardButtonColor.PRIMARY)
  keyboard.add(Text("ImageAI", payload={"cmd": "imageai"}), color = KeyboardButtonColor.PRIMARY)
  # photo = await photo_uploader.upload("logo.png")
  if message == "keyboard":
    return keyboard
  # Отправляем сообщение
  await message.answer("Выберите раздел, нажав на кнопку:"
    "\n Возникли вопросы, нашли баг или ошибку у бота: &#8288;vk.com/fridenlegit\n Бот в телеграмме: &#8288;t.me/spbtk_bot", keyboard=keyboard)

@bot.on.message(payload={"cmd": "startgpt"})
@bot.on.message(text="ChatGPT")
async def news(message: Message):
  await message.answer("ChatGPT - это ИИ, который создает текст по вашим сообщениям. Вы можете разговаривать с ним на разных языках и темах ☺.\n⚠️ ChatGPT не запоминает контекст, прошлые сообщения. Это значит, что каждый раз, когда вы начинаете разговор с ChatGPT, он не будет знать, что вы говорили раньше. ⚠️\n\nЧтобы его активировать, введите '? ваш запрос'.\nНапример: '? Предложи идею для оригинального подарка.' \nУдачи 😉")

@bot.on.message(payload={"cmd": "news"})
@bot.on.message(text="Последняя новость")
async def news(message: Message):
  try:
    loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
    parser = WebsiteParser(None, 6, None)
    url = await parser.run()
    await bot.api.messages.edit(peer_id=message.peer_id, message=(url[0] + url[1]), message_id=loading)
  except:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Сайт не работает", message_id=loading)

@bot.on.message(payload={"cmd": "question_answer"})
@bot.on.message(text="Вопрос - Ответ")
async def question_answer(message: Message):
  await message.answer("Вопрос - Ответ:"
  "\n█➤ У вас есть общежитие?"
  "\n Общежитеие не предоставляем"
  "\n\n█➤ Подскажите пожалуйста есть ли проходной балл?"
  "\n Проходной балл формируется после окончания конкурса."
  "\n\n█➤ Подскажите пожалуйста возможен ли перевод?"
  "\n Перевод возможен только после собеседования и предоставления академческой справки.. \nЗапись по телефону  4098791 (учебная часть)"
  "\n\nРасписание занятий находится на нашем сайте: &#8288;spbtk.ru/raspisanie/"
  "\n Телефон приемной комиссии (812) 409-88-83")

@bot.on.message(payload={"cmd": "notification"})
@bot.on.message(text="Уведомления")
async def notif_select(message: Message):
  keyboard = Keyboard(one_time=False)
  keyboard.add(Text("Студент", payload={"cmd": "notif_group"}), color = KeyboardButtonColor.POSITIVE)
  keyboard.add(Text("Преподаватель", payload={"cmd": "notif_teacher"}), color=KeyboardButtonColor.POSITIVE)
  keyboard.row()
  keyboard.add(Text("➤ Назад", payload={"cmd": "help"}), color=KeyboardButtonColor.PRIMARY)
  if message == "keyboard":
    return keyboard
  await message.answer("Каждый день, как только расписание на следующий день станет доступно, вам будет отправлено уведомление.\n\n✔ Подписаться/Отписаться на уведомления для:", keyboard=keyboard)
  return keyboard

@bot.on.message(payload={"cmd": "notif_teacher"})
async def notif_teacher(message: Message):
  keyboard = Keyboard(inline=True)
  keyboard.add(Text("➤ Выбрать преподавателя", payload={"cmd": "teacher_save"}), color = KeyboardButtonColor.PRIMARY)

  commandkeyboard = await notif_select("keyboard")
  user = User.get_or_none(User.user_id == str(message.peer_id))
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    if user.notifications_teacher == "False":
      user.notifications_teacher = True
      await message.answer("Вы подписались на уведомления", keyboard = commandkeyboard)
    else:
      user.notifications_teacher = False
      await message.answer("Вы отписались от уведомлений", keyboard = commandkeyboard)
    user.save()
  else:
    await message.answer("Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу.", keyboard = keyboard)
    return

@bot.on.message(payload={"cmd": "notif_group"})
async def notif_group(message: Message):
  keyboard = Keyboard(inline=True)
  keyboard.add(Text("➤ Выбрать группу", payload={"cmd": "group_save"}), color = KeyboardButtonColor.PRIMARY)
  
  commandkeyboard = await notif_select("keyboard")
  user = User.get_or_none(User.user_id == str(message.peer_id))
  if user is not None and user.user_group is not None and user.user_group != "":
    if user.notifications == "False":
      user.notifications = True
      await message.answer("Вы подписались на уведомления", keyboard = commandkeyboard)
    else:
      user.notifications = False
      await message.answer("Вы отписались от уведомлений", keyboard = commandkeyboard)
    user.save()
  else:
    await message.answer("Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", keyboard = keyboard)
    return

async def daytime():
  tz = pytz.timezone('Europe/Moscow')
  #текущую дату
  #для расписания
  today = datetime.datetime.now(tz)
  #завтрашнюю дату
  tomorrow = today + datetime.timedelta(days=1)
  tomorrow_link = f"http://rasp.spbtk.ru/m{tomorrow.strftime('%d%m')}.htm"
  tomorrow_link2 = f"http://rasp.spbtk.ru/g{tomorrow.strftime('%d%m')}.htm"
  tomorrow_link3 = f"http://rasp.spbtk.ru/t{tomorrow.strftime('%d%m')}.htm"
  #для расписания
  tomorrowrasp = today + datetime.timedelta(days=1)
  
  #до субботы
  until_saturday = 5 - today.weekday()
  this_saturday = today + datetime.timedelta(days=until_saturday)
  # сколько дней осталось до пятницы этой недели
  until_friday = 4 - today.weekday()
  this_friday = today + datetime.timedelta(days=until_friday)
  # до понедельника
  until_monday = (0 - today.weekday()) % 7
  this_monday = today + datetime.timedelta(days=until_monday)
  url = [tomorrow_link, tomorrow_link2, tomorrow, tz, today, tomorrowrasp, this_friday, this_saturday, this_monday, tomorrow_link3]
  return url
  # url_notification = [tomorrow_link, tomorrow_link2, tomorrow_link3]
  # return url, url_notification
  # url, url_notification = await daytime()
  # _, url_notification = await daytime()
  

# async def send_rasp(proverka):
#   url = await daytime()
#   response = await asyncio.to_thread(requests.get,url[0])
#   response1 = await asyncio.to_thread(requests.get,url[1])
#   start_time = datetime.time(9, 00)
#   end_time = datetime.time(22, 30)
#   while response.status_code != 200 and response1.status_code != 200:
#     now = datetime.datetime.now().time()
#     # проверяем, если текущее время находится в заданном диапазоне
#     if start_time <= now <= end_time:
#       await asyncio.sleep(1200)
#     else:
#       break
#   else:
#     try:
#       if response.status_code == 200 and response1.status_code == 200 and proverka == 0:
#         # пользователи, у которых есть group
#         users_group = User.select().where((User.notifications == True) & (User.user_group != ''))
#         teacher_group = User.select().where((User.notifications_teacher == True) & (User.teacher_group != ''))
#         tasks = [send_notification(user, "group") for user in users_group]
#         tasks += [send_notification(user, "teacher") for user in teacher_group]
        
#         # tasks = [send_notification(user, "group") for user in users_group]
#         # tasks2 = [send_notification(user, "teacher") for user in teacher_group]
#         await asyncio.gather(*tasks)
#         # await asyncio.gather(*tasks2)
#         proverka = 1
#       else:
#         time.sleep(300) # проверяем каждую минуту
#         task = asyncio.create_task(send_rasp(0))
#         await task
#     except Exception as e:
#       print(e)
#       await asyncio.sleep(10)


async def send_rasp(proverka):
  url = await daytime()
  start_time = datetime.time(9, 00)
  end_time = datetime.time(22, 30)
  while True:  # вместо рекурсии
    try:
      response = await asyncio.to_thread(requests.get, url[0])
      response1 = await asyncio.to_thread(requests.get, url[1])
      response2 = await asyncio.to_thread(requests.get, url[9])
      now = datetime.datetime.now().time()
      if start_time <= now <= end_time:
        if response.status_code == 200 and response1.status_code == 200 and response2.status_code == 200 and proverka == 0:
          users_group = User.select().where((User.notifications == True) & (User.user_group != ''))
          teacher_group = User.select().where((User.notifications_teacher == True) & (User.teacher_group != ''))
          tasks = [send_notification(user, "group") for user in users_group]
          tasks += [send_notification(user, "teacher") for user in teacher_group]
          await asyncio.gather(*tasks)
          # await asyncio.sleep(0.1)
          proverka = 1
          break
        else:
          await asyncio.sleep(300)
      else:
        break
    except RequestException as e:
      await bot.api.messages.send(user_id=176398532, message=f"Ошибка запроса send_rasp:{e}", random_id=random.randint(1, sys.maxsize))
      await asyncio.sleep(20)
      continue
    except Exception as e:
      await bot.api.messages.send(user_id=176398532, message=f"Лог-ошибка send_rasp:{e}", random_id=random.randint(1, sys.maxsize))
      await asyncio.sleep(20)
      continue

async def send_notification(user, user_type):
  try:
    try:
      url = await daytime() #url 4 сегодня 5 завтра 6 пятница 7 суббота 8 воскресенье
    except Exception as e:
      await bot.api.messages.send(user_id=176398532, message=f"Ошибка запроса daytime:{e}", random_id=random.randint(1, sys.maxsize))
    user_id = user.user_id
    if user_type == "group":
      user_group = user.user_group
      parser = WebsiteParser(user_group, 1, "m")
    elif user_type == "teacher":
      teacher_group = user.teacher_group
      parser = WebsiteParser(teacher_group, 1, "t")
      
    await parser.fetch_page()
    result = await parser.run()
    if result == "":
      message = "У вас нету уроков сегодня\n Или вы не правильно ввели свою группу, или фамилию."
      #await bot.api.messages.send(peer_id=user_id, message="У вас нету уроков сегодня\n Или вы не правильно ввели свою группу, или фамилию.", random_id=random.getrandbits(64))
    else:
      message = f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}\n{result}"
      #await bot.api.messages.send(peer_id=user_id, message=f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}\n{result}", random_id=random.getrandbits(64))
    try:
      await bot.api.messages.send(peer_id=user_id, message=message, random_id=random.randint(1, sys.maxsize))
      await asyncio.sleep(.03)
    except Exception as e:
      await bot.api.messages.send(user_id=176398532, message=f"Ошибка отправки сообщения:{e} {user_id}", random_id=random.randint(1, sys.maxsize))
      await asyncio.sleep(.02)
      
  except RequestException as e:
    await bot.api.messages.send(user_id=176398532, message=f"Ошибка запроса send_notification:{e}", random_id=random.randint(1, sys.maxsize))
    await asyncio.sleep(10)
  except Exception as e:
    await bot.api.messages.send(user_id=176398532, message=f"Лог-ошибка send_notification:{e}", random_id=random.randint(1, sys.maxsize))
    await asyncio.sleep(10)

# async def send_notification(user, user_type):
#   try:
#     try:
#       url = await daytime() #url 4 сегодня 5 завтра 6 пятница 7 суббота 8 воскресенье
#     except Exception as e:
#       await bot.api.messages.send(user_id=176398532, message=f"Ошибка запроса daytime:{e}", random_id=random.getrandbits(64))
#     if user_type == "group":
#       user_id = user.user_id
#       user_group = user.user_group
#       parser = WebsiteParser(user_group, 1, "m")
#       await parser.fetch_page()
#       result = await parser.run()
#       if result == "":
#         #message = "У вас нету уроков сегодня\n Или вы не правильно ввели свою группу, или фамилию."
#         await bot.api.messages.send(peer_id=user_id, message="У вас нету уроков сегодня\n Или вы не правильно ввели свою группу, или фамилию.", random_id=random.getrandbits(64))
#       else:
#         #message = f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}\n{result}"
#         await bot.api.messages.send(peer_id=user_id, message=f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}\n{result}", random_id=random.getrandbits(64))
#     elif user_type == "teacher":
#       user_id = user.user_id
#       teacher_group = user.teacher_group
#       parser = WebsiteParser(teacher_group, 1, "t")
#       await parser.fetch_page()
#       result = await parser.run()
#       try:
#         if result == "":
#           await bot.api.messages.send(peer_id=user_id, message="У вас нету уроков сегодня\n Или вы не правильно ввели свою группу, или фамилию.", random_id=random.getrandbits(64))
#         else:
#           await bot.api.messages.send(peer_id=user_id, message=f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}\n{result}", random_id=random.getrandbits(64))
#       except Exception as e:
#         await bot.api.messages.send(user_id=176398532, message=f"Ошибка отправки сообщения:{e} {user_id}", random_id=random.getrandbits(64))
#   except RequestException as e:
#     await bot.api.messages.send(user_id=176398532, message=f"Ошибка запроса send_notification:{e}", random_id=random.getrandbits(64))
#     await asyncio.sleep(10)
#   except Exception as e:
#     await bot.api.messages.send(user_id=176398532, message=f"Лог-ошибка send_notification:{e}", random_id=random.getrandbits(64))
#     await asyncio.sleep(10)

async def main():
  check = 0
  while True:
    try:
      now = datetime.datetime.now()
      if check == 0:
        target_time = now.replace(hour=10, minute=0, second=0, microsecond=0)
        check = 1
      if now < target_time:
        delta = target_time - now
        await bot.api.messages.send(user_id=176398532, message=f"Лог: ждать {delta.total_seconds()} секунд", random_id=random.randint(1, sys.maxsize))
        await asyncio.sleep(delta.total_seconds())
        # await send_rasp(0)
        task = asyncio.create_task(send_rasp(0))
        await task
      else:
        target_time += datetime.timedelta(days=1)
    except Exception as e:
      await bot.api.messages.send(user_id=176398532, message=f"Лог-ошибка main:{e}", random_id=random.randint(1, sys.maxsize))
      await asyncio.sleep(20)
      continue


# async def main():
#   check = 0
#   while True:
#     try:
#       now = datetime.datetime.now()
#       if check == 0:
#         target_time = now.replace(hour=10, minute=0, second=0, microsecond=0)
#         check = 1
#       if now >= target_time:
#         # await send_rasp(0)
#         task = asyncio.create_task(send_rasp(0))
#         await task
#         target_time += datetime.timedelta(days=1)
#       else:
#         delta = target_time - now
#         await bot.api.messages.send(user_id=176398532, message=f"Лог: ждать {delta.total_seconds()} секунд", random_id=random.getrandbits(64))
#         await asyncio.sleep(delta.total_seconds())
#     except Exception as e:
#       await bot.api.messages.send(user_id=176398532, message=f"Лог-ошибка:{e}", random_id=random.getrandbits(64))
#       await asyncio.sleep(10)

  # async def main():
#   try:
#     now = datetime.datetime.now()
#     check = 0
#     while True:
#       print("ssss")
#       # Запуск проверки каждый день в определенное время
#       now = datetime.datetime.now()
#       if check == 0:
#         target_time = now.replace(hour=10, minute=0, second=0, microsecond=0)
#         check = 1
#       if now < target_time:
#         # ждём до установленного времени
#         delta = target_time - now
#         print(delta.total_seconds())
#         await asyncio.sleep(delta.total_seconds())
#         task = asyncio.create_task(send_rasp(0))
#         await task
#       else:
#         target_time += datetime.timedelta(days=1)
#   except Exception as e:
#     print(e)
    
@bot.on.message(payload={"cmd": "pn"})
@bot.on.message(text="!пн")
async def pn(message: Message):
  try:
    message_id = await bot.api.messages.send(peer_id=str(message.peer_id), message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
    parser = WebsiteParser(None, 5, None)
    url = await parser.run()
    # я устал чё я делаю
    if url:
      bytePhoto = await get_data_from_link(link=url)
      photo = await PhotoMessageUploader(bot.api, generate_attachment_strings=True).upload(bytePhoto)
      await bot.api.messages.edit(peer_id=str(message.peer_id), message=f'«Разговоры о важном»:', message_id=message_id, attachment=photo)
    else: await bot.api.messages.edit(peer_id=str(message.peer_id), message=f'Изображение отсутствует на сайте', message_id=message_id)
  except:
    await bot.api.messages.edit(peer_id=str(message.peer_id), message="Сайт не работает", message_id=message_id)
async def get_data_from_link(link: str) -> BytesIO:
  return BytesIO(await bot.api.http_client.request_content(link, "GET"))

@bot.on.message(payload={"cmd": "zvon"})
@bot.on.message(text="!звонки")
async def zvon(message: Message):
  await message.answer("📅 Расписание звонков:"
  "\n Разговоры о важном 🕖 8:30 - 9:00 (только понедельник)"
  "\n 1 пара 🕣 09:00-10:30"
  "\n 2 пара 🕙 10:50-12:20"
  "\n 3 пара 🕛 12:40-14:10"
  "\n 4 пара 🕐 14:30-16:00"
  "\n 5 пара 🕓 16:05-17:35"
  "\n 6 пара 🕟 17:40-19:10 ")

class kand(BaseStateGroup):
  xtxt = 0
  stop = 1
  
@bot.on.message(payload={"cmd": "imageai"})
@bot.on.message(lev='ImageAI')
async def imageai(message: Message):
  state = await bot.state_dispenser.get(message.peer_id)
  if state is not None:
    return await message.answer("Подождите идёт генерация..")
  keykand = Keyboard(inline=True)
  keykand.add(Text("➤ Отмена", payload={"cmd": "helpimage"}), color=KeyboardButtonColor.POSITIVE)
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="Введите запрос..\n\nГенерация изображений с помощью нейросети.", keyboard=keykand, random_id=random.randint(1, sys.maxsize))
  await bot.state_dispenser.set(message.peer_id, kand.xtxt, loading=loading)
  return loading
    
@bot.on.message(payload={"cmd": "helpimage"})
async def imageai(message: Message):
  loading = message.state_peer.payload.get("loading")
  state = await bot.state_dispenser.get(message.peer_id)
  if state is not None:
    try:
      await bot.api.messages.delete(peer_id=message.peer_id, message_ids=loading, delete_for_all=True)
      # await bot.api.messages.delete(message_ids=[message.id])
      commandkeyboard = await command("keyboard")
    except:
      pass
    await bot.state_dispenser.delete(message.peer_id)
    return await message.answer("Выберите раздел, нажав на кнопку:"
    "\n Возникли вопросы, нашли баг или ошибку у бота: &#8288;vk.com/fridenlegit\n Бот в телеграмме: &#8288;t.me/spbtk_bot", keyboard=commandkeyboard)  
    
@bot.on.message(state=kand.xtxt)
async def imagetext(message: Message):
  await bot.state_dispenser.set(message.peer_id, kand.stop)
  try:
    loading = message.state_peer.payload.get("loading")
    await bot.api.messages.delete(peer_id=message.peer_id, message_ids=loading, delete_for_all=True)
    # await bot.api.messages.edit(peer_id=message.peer_id, message="Запрос выполняется..", message_id=loading)
  except:
    pass
  await message.reply("Подготавливаем изображение, это не займёт много времени.")
  api = Text2ImageAPI('https://api-key.fusionbrain.ai/',apibota.apikand1, apibota.apikand2)
  model_id = await api.get_model()
  uuid = await api.generate(message.text, model_id)
  images = await api.check_generation(uuid)
  commandkeyboard = await command("keyboard")
  if images is not None and 'images' in images and len(images['images']) > 0:
    if images['images'][0] is not None:
      if images['censored'] == True:
        await message.reply("Запрос не соответствует правилам работы с инструментом.", keyboard=commandkeyboard)
        return await bot.state_dispenser.delete(message.peer_id)
      image_data = base64.b64decode(images['images'][0])
      image_io = io.BytesIO(image_data)
      photo = await photo_uploader.upload(image_io)
      
      # await bot.send_message(peer_id=message.peer_id, message="Ваше изображение:", attachment=photo)
      await message.reply(message="Ваше изображение:", attachment=photo)
      # await message.reply_document(
      #   document=BufferedInputFile(
      #     file=image_io.getvalue(),
      #     filename="image.png"
      #   ), reply_markup=reply.start
      # )
    else:
      await message.reply("Произошла ошибка при генерации..", keyboard=commandkeyboard)
  return await bot.state_dispenser.delete(message.peer_id)
  
@bot.on.message(state=kand.stop)
async def imagestop(message: Message):
  await bot.api.messages.send(peer_id=message.peer_id, message="Подождите идёт генерация..", random_id=random.randint(1, sys.maxsize))
  
class gpt3_5(BaseStateGroup):
  stop = 0
  
@bot.on.message(text=["? <text>", "?<text>"])
async def chatgpt(message: Message, text: str):
  state = await bot.state_dispenser.get(message.peer_id)
  if state is not None:
    return await message.answer("Подождите когда ChatGPT ответит.")
  message_id = await bot.api.messages.send(peer_id=str(message.peer_id), message="ChatGPT думает..", random_id=random.randint(1, sys.maxsize))
  await bot.state_dispenser.set(message.peer_id, gpt3_5.stop)
  await run_provider(text, message, message_id)

async def run_provider(text, message, message_id):
# max_attempts = 4
# for attempt in range(max_attempts):
  try:
    response = await g4f.ChatCompletion.create_async(
      model=g4f.models.gpt_35_long,
      messages=[{"role": "user", "content": text}]
    )
    try:
      await bot.api.messages.edit(peer_id=str(message.peer_id), message=f"ChatGPT: {response}", message_id=message_id)
    except Exception:
      max_length = 4000  # Максимальная длина сообщения в VK
      if len(response) > max_length:
        # текст на части
        parts = [response[i:i+max_length] for i in range(0, len(response), max_length)]
        await bot.api.messages.edit(peer_id=str(message.peer_id), message=f"ChatGPT: {parts[0]}", message_id=message_id)
        for part in parts[1:]:
          await message.answer(part)
    # if response:
    #   max_length = 4000  # Максимальная длина сообщения в VK
    #   if len(response) > max_length:
    #     # текст на части
    #     parts = [response[i:i+max_length] for i in range(0, len(response), max_length)]
    #     await bot.api.messages.edit(peer_id=str(message.peer_id), message=f"ChatGPT: {parts[0]}", message_id=message_id)
    #     for part in parts[1:]:
    #       await message.answer(part)
    #   else:
    #     await bot.api.messages.edit(peer_id=str(message.peer_id), message=f"ChatGPT: {response}", message_id=message_id)
    #   break
    # else:
    #   if attempt == max_attempts - 1:
    #     await message.answer("Ответ не получен. Попробуйте позже..")
  except Exception as e:
    await message.answer("Ошибка, ChatGPT временно или больше не работает.\nПопробуйте повторить запрос позже..")
  await bot.state_dispenser.delete(message.peer_id)

@bot.on.message(payload={"cmd": "rasp"})
@bot.on.message(text=["!р", "!расп", "!расписание"])
async def raspisanie(message: Message):
  keyboard = Keyboard(one_time=False)
  keyboard.add(Text("Студент", payload={"cmd": "nextrasp_group"}), color = KeyboardButtonColor.POSITIVE)
  keyboard.add(Text("Преподаватель", payload={"cmd": "nextrasp_teacher"}), color=KeyboardButtonColor.POSITIVE)
  keyboard.row()
  keyboard.add(Text("Расписание звонков", payload={"cmd": "zvon"}), color = KeyboardButtonColor.PRIMARY)
  keyboard.add(Text("«Разговоры о важном»", payload={"cmd": "pn"}), color = KeyboardButtonColor.PRIMARY)
  keyboard.row()
  keyboard.add(Text("➤ Назад", payload={"cmd": "help"}), color=KeyboardButtonColor.PRIMARY)
  if message == "keyboard":
    return keyboard
  await message.answer("✔ Выберите категорию:", keyboard=keyboard)
  
@bot.on.message(payload={"cmd": "nextrasp_group"})
async def nextrasp_group(message: Message):
  keyboard = await buttongroup(True)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  # if user is not None and user.user_group is not None:
  #   group = user.user_group
  # photo = await photo_uploader.upload("logo.png")
  await message.answer(f'📅 Выберите день расписания 📅\n{f"Выбрана {user.user_group} группа" if user is not None and user.user_group is not None else ""}', keyboard=keyboard)
  
@bot.on.message(payload={"cmd": "nextrasp_teacher"})
async def nextrasp_teacher(message: Message):
  keyboard = await buttonteacher(True)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  # photo = await photo_uploader.upload("logo.png")
  await message.answer(f'📅 Выберите день расписания 📅\n{f"Выбрана фамилия: {user.teacher_group}" if user is not None and user.teacher_group is not None else ""}', keyboard=keyboard)

async def buttongroup(see):
  url = await daytime() #url 4 сегодня 5 завтра 6 пятница 7 суббота 8 воскресенье
  keyboard = Keyboard(inline=True)
  day_of_week = url[4].weekday()
  # проверка дня недели
  if see:
    match day_of_week:
      case 4: #пятницу и субботу
        parser = WebsiteParser(0, 7, "m")
        result = await parser.fetch_page()
        if result:
          keyboard.add(Text(f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", payload={"cmd": "rasp_s"}), color = KeyboardButtonColor.POSITIVE)
          keyboard.add(Text(f"{format_date(url[7], format='EEEE', locale='ru').capitalize()} {url[7].day}.{url[7].month}", payload={"cmd": "rasp_z"}), color = KeyboardButtonColor.POSITIVE)
        else:
          keyboard.add(Text(f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", payload={"cmd": "rasp_s"}), color = KeyboardButtonColor.POSITIVE)
          keyboard.add(Text(f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", payload={"cmd": "rasp_monday"}), color = KeyboardButtonColor.POSITIVE)
      case 5:
        parser = WebsiteParser(0, 7, "m")
        result = await parser.fetch_page()
        if result:
          keyboard.add(Text(f"{format_date(url[7], format='EEEE', locale='ru').capitalize()} {url[7].day}.{url[7].month}", payload={"cmd": "rasp_s"}), color = KeyboardButtonColor.POSITIVE)
          keyboard.add(Text(f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", payload={"cmd": "rasp_monday"}), color = KeyboardButtonColor.POSITIVE)
        else:
          keyboard.add(Text(f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", payload={"cmd": "rasp_friday"}), color = KeyboardButtonColor.POSITIVE)
          keyboard.add(Text(f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", payload={"cmd": "rasp_monday"}), color = KeyboardButtonColor.POSITIVE)
      case 6: keyboard.add(Text(f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", payload={"cmd": "rasp_monday"}), color = KeyboardButtonColor.POSITIVE)
      case _:
        keyboard.add(Text(f"{format_date(url[4], format='EEEE', locale='ru').capitalize()} {url[4].day}.{url[4].month}", payload={"cmd": "rasp_s"}), color = KeyboardButtonColor.POSITIVE)
        keyboard.add(Text(f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}", payload={"cmd": "rasp_z"}), color = KeyboardButtonColor.POSITIVE)
  else: keyboard.add(Text(f"🗓️ Выбрать другой день", payload={"cmd": "nextrasp_group"}), color = KeyboardButtonColor.POSITIVE)
  keyboard.row()
  keyboard.add(Text("➤ Выбрать группу", payload={"cmd": "group_save"}), color = KeyboardButtonColor.PRIMARY)
  return keyboard

async def buttonteacher(see):
  url = await daytime()
  keyboard = Keyboard(inline=True)
  day_of_week = url[4].weekday()
  if see:
    # проверка дня недели
    match day_of_week:
      case 4: #пятницу и субботу
        parser = WebsiteParser(0, 7, "t")
        result = await parser.fetch_page()
        if result:
          keyboard.add(Text(f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", payload={"cmd": "rasp_s_p"}), color = KeyboardButtonColor.POSITIVE)
          keyboard.add(Text(f"{format_date(url[7], format='EEEE', locale='ru').capitalize()} {url[7].day}.{url[7].month}", payload={"cmd": "rasp_z_p"}), color = KeyboardButtonColor.POSITIVE)
        else:
          keyboard.add(Text(f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", payload={"cmd": "rasp_s_p"}), color = KeyboardButtonColor.POSITIVE)
          keyboard.add(Text(f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", payload={"cmd": "rasp_monday_p"}), color = KeyboardButtonColor.POSITIVE)
      case 5:
        parser = WebsiteParser(0, 7, "t")
        result = await parser.fetch_page()
        if result:
          keyboard.add(Text(f"{format_date(url[7], format='EEEE', locale='ru').capitalize()} {url[7].day}.{url[7].month}", payload={"cmd": "rasp_s_p"}), color = KeyboardButtonColor.POSITIVE)
          keyboard.add(Text(f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", payload={"cmd": "rasp_monday_p"}), color = KeyboardButtonColor.POSITIVE)
        else:
          keyboard.add(Text(f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", payload={"cmd": "rasp_friday_p"}), color = KeyboardButtonColor.POSITIVE)
          keyboard.add(Text(f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", payload={"cmd": "rasp_monday_p"}), color = KeyboardButtonColor.POSITIVE)
      case 6: keyboard.add(Text(f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", payload={"cmd": "rasp_monday_p"}), color = KeyboardButtonColor.POSITIVE)
      case _:
        keyboard.add(Text(f"{format_date(url[4], format='EEEE', locale='ru').capitalize()} {url[4].day}.{url[4].month}", payload={"cmd": "rasp_s_p"}), color = KeyboardButtonColor.POSITIVE)
        keyboard.add(Text(f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}", payload={"cmd": "rasp_z_p"}), color = KeyboardButtonColor.POSITIVE)
  else: keyboard.add(Text(f"🗓️ Выбрать другой день", payload={"cmd": "nextrasp_teacher"}), color = KeyboardButtonColor.POSITIVE)
  keyboard.row()
  keyboard.add(Text("Отправить сообщение", payload={"cmd": "startconv"}), color = KeyboardButtonColor.NEGATIVE)
  keyboard.row()
  keyboard.add(Text("➤ Выбрать преподавателя", payload={"cmd": "teacher_save"}), color = KeyboardButtonColor.PRIMARY)
  return keyboard
  
@bot.on.message(payload={"cmd": "rasp_friday"})
async def rasp_friday(message: Message):
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
  keyboard = await buttongroup(False)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  if user is not None and user.user_group is not None and user.user_group != "":
    group = user.user_group
    parser = WebsiteParser(group, 2, "m")
    await parser.fetch_page()
    result = await parser.run()
    # user.delete_instance()
    await bot.api.messages.edit(peer_id=message.peer_id, message=result, message_id=loading, keyboard=keyboard)
  else:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", message_id=loading, keyboard=keyboard)
    return

@bot.on.message(payload={"cmd": "rasp_friday_p"})
async def rasp_friday_p(message: Message):
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
  keyboard = await buttonteacher(False)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    group = user.teacher_group
    parser = WebsiteParser(group, 2, "t")
    await parser.fetch_page()
    result = await parser.run()
    await bot.api.messages.edit(peer_id=message.peer_id, message=result, message_id=loading, keyboard=keyboard)
  else:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу.", message_id=loading, keyboard=keyboard)
    return

@bot.on.message(payload={"cmd": "rasp_monday"})
async def rasp_monday(message: Message):
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
  keyboard = await buttongroup(False)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  if user is not None and user.user_group is not None and user.user_group != "":
    group = user.user_group
    parser = WebsiteParser(group, 4, "m")
    await parser.fetch_page()
    result = await parser.run()
    # user.delete_instance()
    await bot.api.messages.edit(peer_id=message.peer_id, message=result, message_id=loading, keyboard=keyboard)
  else:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", message_id=loading, keyboard=keyboard)
    return

@bot.on.message(payload={"cmd": "rasp_monday_p"})
async def rasp_monday_p(message: Message):
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
  keyboard = await buttonteacher(False)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    group = user.teacher_group
    parser = WebsiteParser(group, 4, "t")
    await parser.fetch_page()
    result = await parser.run()
    await bot.api.messages.edit(peer_id=message.peer_id, message=result, message_id=loading, keyboard=keyboard)
  else:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу.", message_id=loading, keyboard=keyboard)
    return
  
@bot.on.message(payload={"cmd": "rasp_s"})
@bot.on.message(text=["!с", "!c"])
async def c(message: Message):
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
  keyboard = await buttongroup(False)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  if user is not None and user.user_group is not None and user.user_group != "":
    group = user.user_group
    parser = WebsiteParser(group, 0, "m")
    await parser.fetch_page()
    result = await parser.run()
    # user.delete_instance()
    await bot.api.messages.edit(peer_id=message.peer_id, message=result, message_id=loading, keyboard=keyboard)
  else:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", message_id=loading, keyboard=keyboard)
    return

@bot.on.message(payload={"cmd": "rasp_s_p"})
@bot.on.message(text=["!с_п", "!c_p"])
async def c_p(message: Message):
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
  keyboard = await buttonteacher(False)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    group = user.teacher_group
    parser = WebsiteParser(group, 0, "t")
    await parser.fetch_page()
    result = await parser.run()
    await bot.api.messages.edit(peer_id=message.peer_id, message=result, message_id=loading, keyboard=keyboard)
  else:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу.", message_id=loading, keyboard=keyboard)
    return

@bot.on.message(payload={"cmd": "rasp_z"})
@bot.on.message(text=["!з", "!z"])
async def z(message: Message):
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
  keyboard = await buttongroup(False)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  if user is not None and user.user_group is not None and user.user_group != "":
    group = user.user_group
    parser = WebsiteParser(group, 1, "m")
    await parser.fetch_page()
    result = await parser.run()
    await bot.api.messages.edit(peer_id=message.peer_id, message=result, message_id=loading, keyboard=keyboard)
  else:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Группа не выбрана!\nПожалуйста, выберите группу нажав на кнопку снизу.", message_id=loading, keyboard=keyboard)
    return

@bot.on.message(payload={"cmd": "rasp_z_p"})
@bot.on.message(text=["!з_п", "!z_p"])
async def z_p(message: Message):
  loading = await bot.api.messages.send(peer_id=message.peer_id, message="⏳ Loading..", random_id=random.randint(1, sys.maxsize))
  keyboard = await buttonteacher(False)
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  if user is not None and user.teacher_group is not None and user.teacher_group != "":
    group = user.teacher_group
    parser = WebsiteParser(group, 1, "t")
    await parser.fetch_page()
    result = await parser.run()
    await bot.api.messages.edit(peer_id=message.peer_id, message=result, message_id=loading, keyboard=keyboard)
  else:
    await bot.api.messages.edit(peer_id=message.peer_id, message="Пожалуйста, введите фамилию преподавателя нажав на кнопку снизу.", message_id=loading, keyboard=keyboard)
    return
  
class save_group_and_teacher(BaseStateGroup):
  Group = 0
  Teacher = 1

@bot.on.message(payload={"cmd": "group_save"})
@bot.on.message(lev="Выбрать группу")
async def group_save2(message: Message):
  await bot.state_dispenser.set(message.peer_id, save_group_and_teacher.Group)
  return await message.answer("Введите номер группы")
  
@bot.on.message(payload={"cmd": "teacher_save"})
@bot.on.message(lev="Выбрать преподавателя")
async def teacher_save2(message: Message):
  await bot.state_dispenser.set(message.peer_id, save_group_and_teacher.Teacher)
  return await message.answer("Введите фамилию преподавателя")

@bot.on.message(state=save_group_and_teacher.Group)
async def group_lvl(message: Message):
  if message.text.isdigit() and len(message.text) >=3 and int(message.text) < 500:
    user_id = str(message.peer_id)
    user, created = User.get_or_create(user_id=user_id, defaults={'user_group': message.text})
    if not created:
      user.user_group = message.text
      user.save()
    await bot.state_dispenser.delete(message.peer_id)
    await message.answer(f"Группа {message.text} сохранена!")
    return await nextrasp_group(message)
  else:
    return await message.answer("Номер группы должен быть трехзначным числом, не превышающим 500. Пожалуйста, убедитесь, что ваш номер группы соответствует этим критериям.\nВведите номер группы заново.")

@bot.on.message(state=save_group_and_teacher.Teacher)
async def teacher_lvl(message: Message):
  if all(i.isalpha() or i.isspace() or i in string.punctuation for i in message.text) and len(message.text) >=3:
    user_id = str(message.peer_id)
    user, created = User.get_or_create(user_id=user_id, defaults={'teacher_group': message.text})
    if not created:
      user.teacher_group = message.text
      user.save()
    await bot.state_dispenser.delete(message.peer_id)
    await message.answer(f"Ваша фамилия {message.text} сохранена!")
    return await nextrasp_teacher(message)
  else:
    return await message.answer("Фамилия может содержать только буквы и быть не короче трех символов.\nВведите фамилию заново.")

# @bot.on.message(text=["!group <group>", "!группа <group>"])
# async def group_save(message: Message, group: str):
#   if group.isdigit():
#     user_id = str(message.peer_id)
#     user, created = User.get_or_create(user_id=user_id, defaults={'user_group': group})
#     if not created:
#       user.user_group = group
#       user.save()
#     await message.answer(f"Группа {group} сохранена!")
#   else:
#     return await message.answer("Номер группы может содержать только цифры!")
  
# @bot.on.message(text=["!teacher <teacher>", "!учитель <teacher>"])
# async def teacher_save(message: Message, teacher: str):
#   if teacher.isalpha():
#     user_id = str(message.peer_id)
#     user, created = User.get_or_create(user_id=user_id, defaults={'teacher_group': teacher})
#     if not created:
#       user.teacher_group = teacher
#       user.save()
#     await message.answer(f"Ваша фамилия {teacher} сохранена!")
#   else:
#     return await message.answer("Фамилия может содержать только буквы!")

class ConversationData(BaseStateGroup):
  Group = 0
  MessageText = 1
  Setmessage = 2
  Admin = 3
  AdminFin = 4
@bot.on.message(payload={"cmd": "startconv"})
@bot.on.message(lev="!отправить")
async def start_conversation(message: Message):
  user_id = str(message.peer_id)
  user = User.get_or_none(User.user_id == user_id)
  # user.delete_instance()
  if user is None or user.role != "admin" and user.role != "adminup":
    keyboard = Keyboard(one_time=True)
    keyboard.add(Text("Ввести ключ доступа"), color = KeyboardButtonColor.PRIMARY)
    keyboard.add(Text("➤ Отмена"), color=KeyboardButtonColor.POSITIVE)
    await bot.state_dispenser.set(message.peer_id, ConversationData.Admin)
    return await bot.api.messages.send(
      peer_id=user_id,
      message="У вас нет прав 😔.",
      keyboard=keyboard,
      random_id=random.randint(1, sys.maxsize)
    )
  await bot.state_dispenser.set(message.peer_id, ConversationData.Setmessage)
  keyboard = Keyboard(inline=True)
  keyboard.add(Text("➤ Отмена"), color=KeyboardButtonColor.PRIMARY)
  keyboard.add(Text("Группа"), color=KeyboardButtonColor.PRIMARY)
  if user is not None and user.role == "adminup":
    keyboard.add(Text("Всем"), color=KeyboardButtonColor.PRIMARY)
    return await message.answer("При выборе опции “Группа”, сообщение будет отправлено всем участникам выбранной группы. Если же вы выберете “Всем”, сообщение будет доставлено всем, кто сохранён в категориях “Учителя” и “Студенты”.\n\nВыберите получателей сообщений 😊", keyboard=keyboard)
  else: return await message.answer("При выборе опции “Группа”, сообщение будет отправлено всем участникам выбранной группы 😊.", keyboard=keyboard)

@bot.on.message(state=ConversationData.Setmessage)
async def option(message: Message):
  if message.text == "Группа":
    await bot.state_dispenser.set(message.peer_id, ConversationData.Group)
    return await message.answer("Введите номер группы", keyboard = Keyboard(inline = True).add(Text("➤ Отмена"), color = KeyboardButtonColor.PRIMARY))
  elif message.text == "Всем":
    await bot.state_dispenser.set(message.peer_id, ConversationData.MessageText)
    return await message.answer("Введите сообщение", keyboard = Keyboard(inline = True).add(Text("➤ Отмена"), color = KeyboardButtonColor.PRIMARY))
  elif "➤ Отмена" in message.text:
    await bot.state_dispenser.delete(message.peer_id)
    keyboard = await raspisanie("keyboard")
    return await message.answer("Вы отменили отправку", keyboard=keyboard)
  else:
    await bot.state_dispenser.delete(message.peer_id)
    keyboard = await raspisanie("keyboard")
    return await message.answer("Нет ничего, кроме разделов “Группа” и “Всем”.\nВы отменили отправку", keyboard=keyboard)

@bot.on.message(state=ConversationData.Group)
async def group_conversation(message: Message):
  group = message.text
  if "➤ Отмена" in group:
    await bot.state_dispenser.delete(message.peer_id)
    keyboard = await raspisanie("keyboard")
    return await message.answer("Вы отменили отправку", keyboard=keyboard)
  if group.isdigit():
    await bot.state_dispenser.set(message.peer_id, ConversationData.MessageText, group=group)
    return await message.answer("Введите сообщение", keyboard = Keyboard(inline = True).add(Text("➤ Отмена"), color = KeyboardButtonColor.PRIMARY))
  else:
    await bot.state_dispenser.set(message.peer_id, ConversationData.Group)
    return await message.answer("Номер группы может содержать только цифры\nВведите номер группы", keyboard = Keyboard(inline = True).add(Text("➤ Отмена"), color = KeyboardButtonColor.PRIMARY))

@bot.on.message(state=ConversationData.MessageText)
async def message_conversation(message: Message):
  if "➤ Отмена" in message.text:
    await bot.state_dispenser.delete(message.peer_id)
    keyboard = await raspisanie("keyboard")
    return await message.answer("Вы отменили отправку", keyboard=keyboard)
  group = message.state_peer.payload.get("group")
  if group:
    users = User.select().where(User.user_group == group)
    # user_ids = [user.user_id for user in users]
    # user_ids = User.select().where(User.user_group == group)
    # for user in user_ids:
    #   await bot.api.messages.send(peer_id=user.user_id, forward_messages=message.id, random_id=random.getrandbits(64))
  else:
    users = User.select().where((User.user_group != "") | (User.teacher_group != ""))
  user_ids = [user.user_id for user in users]
    # tasks = []
    
    # for user_id in user_ids:
    #   tasks.append(asyncio.ensure_future(send_message(bot.api, user_id, message.id)))
    # await asyncio.gather(*tasks)
  # try: 
  #   code = """
  #   var user_ids = %s;
  #   var message_id = %s;
  #   var i = 0;
  #   while (i < user_ids.length) {
  #     var user_id = user_ids[i];
  #     API.messages.send({"peer_id": user_id, "forward_messages": message_id, "random_id": random.randint(1, sys.maxsize)});
  #     i = i + 1;
  #     await asyncio.sleep(.05);
  #   }
  #   return i;
  #   """ % (user_ids, message.id)
  #   response = await bot.api.request("execute", {"code": code})
  for user_id in user_ids:
    try: 
      code = """
      var user_id = %s;
      var message_id = %s;
      API.messages.send({"peer_id": user_id, "forward_messages": message_id, "random_id": 0});
      return;
      """ % (user_id, message.id)
      response = await bot.api.request("execute", {"code": code})
      await asyncio.sleep(.02)  # задержка после каждого пользователя
    except:
      await message.answer(f"Ошибка при отправке сообщения пользователю {user_id}\nПродолжение отправки другим пользователям.")
    
  await bot.state_dispenser.delete(message.peer_id)
  keyboard = await raspisanie("keyboard")
  return await message.answer("Сообщение доставлено", keyboard=keyboard)
async def send_message(api, user_id, message_id):
  await api.messages.send(peer_id=user_id, random_id=random.randint(1, sys.maxsize), forward_messages=message_id)

  
@bot.on.message(state=ConversationData.Admin)
async def admin_conversation(message: Message):
  if "Ввести ключ доступа" in message.text:
    await bot.state_dispenser.set(message.peer_id, ConversationData.AdminFin)
    return "Введите ключ"
  elif "➤ Отмена" in message.text:
    await bot.state_dispenser.delete(message.peer_id)
    keyboard = await raspisanie("keyboard")
    return await bot.api.messages.send(
      peer_id=message.peer_id,
      message="Вы отказались от прав, всего хорошего 😁.",
      random_id=random.randint(1, sys.maxsize), keyboard=keyboard
    )
  else:
    await bot.state_dispenser.delete(message.peer_id)
    keyboard = await raspisanie("keyboard")
    return await message.answer("Вы ввели не правильную команду.", keyboard=keyboard)

@bot.on.message(state=ConversationData.AdminFin)
async def admin_final(message: Message):
  if message.text == vkp:
    user_id = message.peer_id
    user, created = User.get_or_create(user_id=user_id, defaults={'role': 'admin'})
    if not created:
      user.role = 'admin'
      user.save()
    await bot.state_dispenser.delete(message.peer_id)
    keyboard = Keyboard(one_time=True)
    keyboard.add(Text("Отправить сообщение", payload={"cmd": "startconv"}), color = KeyboardButtonColor.POSITIVE)
    keyboard.row()
    keyboard.add(Text("➤ Отмена"), color = KeyboardButtonColor.SECONDARY)
    return await bot.api.messages.send(
    peer_id=user_id,
    message="Теперь у вас есть права для отправки сообщений!",
    random_id=random.randint(1, sys.maxsize),
    keyboard=keyboard)
  elif "➤ Отмена" in message.text:
    await bot.state_dispenser.delete(message.peer_id)
    keyboard = await raspisanie("keyboard")
    return await bot.api.messages.send(
      peer_id=message.peer_id,
      message="Вы отказались от прав, всего хорошего 😁.",
      random_id=random.randint(1, sys.maxsize), keyboard=keyboard
    )
  else:
    keyboard = Keyboard(one_time=True)
    keyboard.add(Text("➤ Отмена"), color = KeyboardButtonColor.SECONDARY)
    return await message.answer("Неверный ключ 😥.\nВведите ключ заново или нажмите кнопку 'Отмена' снизу", keyboard=keyboard)
  
@bot.on.message(text="!удалить <user_id>")
async def delete_admin(message: Message, user_id):
  if message.from_id == 176398532:
    try:
      user = User.get_or_none(User.user_id == user_id)
      if user is not None and user.role == 'admin' or user.role == 'adminup':
        user.role = ""
        user.save()
        await message.answer(f"Пользователь с ID {user_id} удален из администраторов.\n{message.peer_id}")
      else:
        await message.answer(f"Пользователь с ID {user_id} не является администратором.\n{message.peer_id}")
    except:
      await message.answer("Ошибка")
      
@bot.on.message(text="!удалитьбд <user_id>")
async def delete_admin(message: Message, user_id):
  if message.from_id == 176398532:
    try:
      user = User.get_or_none(User.user_id == user_id)
      if user is not None:
        user.delete_instance()
        user.save()
        await message.answer(f"Пользователь с ID {user_id} удален из бд.\n{message.peer_id}")
      else:
        await message.answer(f"Пользователь с ID {user_id} нету в бд.\n{message.peer_id}")
    except:
      await message.answer("Ошибка")
      
@bot.on.message(text="!добавить <user_id> <roles>")
async def give_admin(message: Message, user_id, roles: str):
  if message.from_id == 176398532:
    try:
      user = User.get_or_none(User.user_id == user_id)
      if user is None:
        user = User.create(user_id = user_id)
      if user.role != 'admin' and user.role != 'adminup':
        user.role = roles
        user.save()
        await message.answer(f"Пользователь с ID {user_id} добавлен в {roles}.\n{message.peer_id}")
      else:
        await message.answer(f"Пользователь с ID {user_id} имеет роль {user.role}.\n{message.peer_id}")
    except:
      await message.answer("Ошибка")
  
@bot.on.message(text="!статистика")
async def stats(message: Message):
  if message.from_id == 176398532:
    #groups = User.select(User.user_group).distinct().order_by(User.user_group)
    groups = User.select(User.user_group).distinct().where(User.user_group != '').order_by(User.user_group)
    resp = ""
    for group in groups:
      # # получение всех пользователей в группе
      # users_in_group = User.select().where(User.user_group == group.user_group)
      # # формирование строки с id пользователей и их именами
      # users_str = ', '.join([f"{user.user_id} {vk_user[0].first_name} {vk_user[0].last_name}" 
      #   for user in users_in_group 
      #   if (vk_user := await bot.api.users.get(user_ids=[user.user_id]))])
      # resp += f"{group.user_group}:\n{users_str}\n"
      # # await message.answer(f"{group.user_group}:\n{users_str}")
      users_in_group = User.select().where((User.user_group == group.user_group) & (User.user_group != ' '))
      user_ids = [user.user_id for user in users_in_group]
      vk_users = await bot.api.users.get(user_ids=user_ids)
      users_str = ', '.join([f"{vk_user.id} {vk_user.first_name} {vk_user.last_name}" for vk_user, user in zip(vk_users, users_in_group)])
      resp += f"{group.user_group}:\n{users_str}\n"
      
    # # получение всех пользователей с ролью
    # users_with_role = User.select().where(User.role != "", User.role.is_null(False))
    # # формирование строки с id пользователей и их именами
    # users_str = ', '.join([f"{user.user_id} {vk_user[0].first_name} {vk_user[0].last_name}  {user.role}" 
    #   for user in users_with_role 
    #   if (vk_user := await bot.api.users.get(user_ids=[user.user_id]))])
    # resp += f"Пользователи с ролью:\n{users_str}"
    # # await message.answer(resp)
    # await bot.api.messages.send(peer_id=message.peer_id, message=resp, random_id=random.getrandbits(64))
    # # await message.answer(f"Пользователи с ролью:\n{users_str}")
  
    users_with_role = User.select().where(User.role != "", User.role.is_null(False))
    user_ids = [user.user_id for user in users_with_role]
    vk_users = await bot.api.users.get(user_ids=user_ids)
    users_str = ', '.join([f"{vk_user.id} {vk_user.first_name} {vk_user.last_name} {user.role}" for vk_user, user in zip(vk_users, users_with_role)])
    resp += f"Пользователи с ролью:\n{users_str}"
      
      
    users_in_notifications = User.select().where((User.notifications == True) | (User.notifications_teacher == True))
    user_ids = [user.user_id for user in users_in_notifications]
    vk_users = await bot.api.users.get(user_ids=user_ids)
    users_str = ', '.join([f"{vk_user.id} {vk_user.first_name} {vk_user.last_name}" for vk_user, user in zip(vk_users, users_in_notifications)])
    resp += f"\nПользователи с вкл. увед.:\n{users_str}\n"
    
    max_length = 4000  # Максимальная длина сообщения в VK
    if len(resp) > max_length:
      # текст на части
      parts = [resp[i:i+max_length] for i in range(0, len(resp), max_length)]
      await bot.api.messages.send(peer_id=str(message.peer_id), message=parts[0], random_id=random.randint(1, sys.maxsize))
      for part in parts[1:]:
        await message.answer(part)
    
    # await bot.api.messages.send(peer_id=message.peer_id, message=resp, random_id=random.getrandbits(64))
  
@bot.on.raw_event(GroupEventType.GROUP_JOIN, dataclass=GroupTypes.GroupJoin)
async def group_join(event: GroupTypes.GroupJoin):
  try:
    keyboard = Keyboard(one_time=True)
    keyboard.add(OpenLink("https://spbtk.ru/", "Сайт колледжа"))
    keyboard.add(Text("Доступные команды", payload={"cmd": "help"}), color = KeyboardButtonColor.POSITIVE)
    # photo = await photo_uploader.upload("logo.png")
    await bot.api.messages.send(
        peer_id=event.object.user_id,
        message="Спасибо за подписку!\n Сайт колледжа: https://spbtk.ru/",
        keyboard=keyboard,
        random_id=random.randint(1, sys.maxsize)
    )
  except VKAPIError[901]:
    pass
  
@bot.on.raw_event(GroupEventType.GROUP_LEAVE, dataclass=GroupTypes.GroupLeave)
async def group_leave(event: GroupTypes.GroupLeave):
  try:
    keyboard = Keyboard(one_time=True)
    keyboard.add(OpenLink("https://spbtk.ru/", "Сайт колледжа"))
    # photo = await photo_uploader.upload("logo.png")
    await bot.api.messages.send(
        peer_id=event.object.user_id,
        message="Спасибо, что были с нами! Надеемся увидеть вас снова.",
        keyboard=keyboard,
        random_id=random.randint(1, sys.maxsize)
    )
  except VKAPIError[901]:
    pass

@bot.on.message(text=["!", "!<text>", "! <text>"])
async def notcommands(message: Message, text: str = ""):
  keyboard = Keyboard(inline=True)
  keyboard.add(Text("Команды", payload={"cmd": "help"}), color = KeyboardButtonColor.POSITIVE)
  await message.answer(f"Команды {text} не существует, посмотри список команд:\n !команды / !помощь / !help / !хелп", keyboard=keyboard)

@bot.on.message()
async def question_answer_keywords(message: Message):
  if re.search(r'\bобщежити[иея]?\b', message.text, re.IGNORECASE):
    await message.answer("Добрый день, общежитеие не предоставляем")
  if re.search(r'\bпроходн[оы]?[мй]?[у]? бал[л]?(ом|е|а|у)?\b', message.text, re.IGNORECASE):
    await message.answer("Добрый день, проходной балл формируется после окончания конкурса.")
  if re.search(r'\b(перевод[е]?|перевестись)\b', message.text, re.IGNORECASE):
    await message.answer("Перевод возможен только после собеседования и предоставления академческой справки.. \nЗапись по телефону 4098791 (учебная часть).")
  if re.search(r'\b(телефон[ае]? при[её]?мн[ао][яй]? комисси[ия]?|при[её]?мн[ао][яй]? комисси[ия]?|телефон[ае]? комисси[ия]?)\b', message.text, re.IGNORECASE):
    await message.answer("Телефон приемной комиссии (812) 409-88-83")

bot.loop.create_task(main())
bot.run_forever()