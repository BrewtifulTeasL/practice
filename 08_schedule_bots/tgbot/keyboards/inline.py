from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import pytz
import datetime
from babel.dates import format_date
from data.parsingsite import WebsiteParser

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

links = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Сайт колледжа", url="spbtk.ru")
        ]
    ],
    resize_keyboard=True,
)

helps = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Команды", callback_data="command")
        ]
    ],
    resize_keyboard=True, input_field_placeholder="Нажмите на кнопку",
)

notification = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Студент", callback_data="notif_group"),
            InlineKeyboardButton(text="Преподаватель", callback_data="notif_teacher")
        ],
        [
            InlineKeyboardButton(text="➤ Назад", callback_data="command")
        ]
    ],
    resize_keyboard=True, input_field_placeholder="Нажмите на кнопку в меню",
)

stats = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Общая статистика", callback_data="full_stats"),
            InlineKeyboardButton(text="Статистика одной группы", callback_data="group_stats")
        ],
        [
            InlineKeyboardButton(text="➤ Назад", callback_data="command")
        ]
    ],
    resize_keyboard=True, input_field_placeholder="Нажмите на кнопку в меню",
)

async def notifget(see):
  keyboard = []
  if see == "group":
    keyboard.append([InlineKeyboardButton(text=f"➤ Выбрать группу", callback_data="group_save")])
  elif see == "teacher":
    keyboard.append([InlineKeyboardButton(text=f"➤ Выбрать преподавателя", callback_data="teacher_save")])
  return InlineKeyboardMarkup(inline_keyboard=keyboard)

async def buttongroup(see):
  url = await daytime() #url 4 сегодня 5 завтра 6 пятницу 7 субботу 8 воскресенье
  keyboard = []
  day_of_week = url[4].weekday()
  # проверка дня недели
  if see:
    match day_of_week:
      case 4: #пятницу и субботу
        parser = WebsiteParser(0, 7, "m")
        result = await parser.fetch_page()
        if result:
          keyboard.append([InlineKeyboardButton(text=f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", callback_data="rasp_s"),
          InlineKeyboardButton(text=f"{format_date(url[7], format='EEEE', locale='ru').capitalize()} {url[7].day}.{url[7].month}", callback_data="rasp_z")])
        else:
          keyboard.append([InlineKeyboardButton(text=f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", callback_data="rasp_s"),
          InlineKeyboardButton(text=f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", callback_data="rasp_monday")])
      case 5:
        parser = WebsiteParser(0, 7, "m")
        result = await parser.fetch_page()
        if result:
          keyboard.append([InlineKeyboardButton(text=f"{format_date(url[7], format='EEEE', locale='ru').capitalize()} {url[7].day}.{url[7].month}", callback_data="rasp_s"),
          InlineKeyboardButton(text=f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", callback_data="rasp_monday")])
        else:
          keyboard.append([InlineKeyboardButton(text=f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", callback_data="rasp_friday"),
          InlineKeyboardButton(text=f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", callback_data="rasp_monday")])
      case 6: keyboard.append([InlineKeyboardButton(text=f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", callback_data="rasp_monday")])
      case _:
        keyboard.append([InlineKeyboardButton(text=f"{format_date(url[4], format='EEEE', locale='ru').capitalize()} {url[4].day}.{url[4].month}", callback_data="rasp_s"),
        InlineKeyboardButton(text=f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}", callback_data="rasp_z")])
  else: keyboard.append([InlineKeyboardButton(text=f"🗓️ Выбрать другой день", callback_data="nextrasp_group")])
  keyboard.append([InlineKeyboardButton(text="➤ Выбрать группу", callback_data="group_save")])
  return InlineKeyboardMarkup(inline_keyboard=keyboard)

async def buttonteacher(see):
  url = await daytime()
  keyboard = []
  day_of_week = url[4].weekday()
  if see:
    # проверка дня недели
    match day_of_week:
      case 4: #пятницу и субботу
        parser = WebsiteParser(0, 7, "t")
        result = await parser.fetch_page()
        if result:
          keyboard.append([InlineKeyboardButton(text=f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", callback_data="rasp_s_p"),
          InlineKeyboardButton(text=f"{format_date(url[7], format='EEEE', locale='ru').capitalize()} {url[7].day}.{url[7].month}",callback_data="rasp_z_p")])
        else:
          keyboard.append([InlineKeyboardButton(text=f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", callback_data="rasp_s_p"),
          InlineKeyboardButton(text=f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", callback_data="rasp_monday_p")])
      case 5:
        parser = WebsiteParser(0, 7, "t")
        result = await parser.fetch_page()
        if result:
          keyboard.append([InlineKeyboardButton(text=f"{format_date(url[7], format='EEEE', locale='ru').capitalize()} {url[7].day}.{url[7].month}", callback_data="rasp_s_p"),
          InlineKeyboardButton(text=f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", callback_data= "rasp_monday_p")])
        else:
          keyboard.append([InlineKeyboardButton(text=f"{format_date(url[6], format='EEEE', locale='ru').capitalize()} {url[6].day}.{url[6].month}", callback_data="rasp_friday_p"),
          InlineKeyboardButton(text=f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", callback_data="rasp_monday_p")])
      case 6: keyboard.append([InlineKeyboardButton(text=f"{format_date(url[8], format='EEEE', locale='ru').capitalize()} {url[8].day}.{url[8].month}", callback_data="rasp_monday_p")])
      case _:
        keyboard.append([InlineKeyboardButton(text=f"{format_date(url[4], format='EEEE', locale='ru').capitalize()} {url[4].day}.{url[4].month}", callback_data="rasp_s_p"),
        InlineKeyboardButton(text=f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}", callback_data="rasp_z_p")])
  else: keyboard.append([InlineKeyboardButton(text=f"🗓️ Выбрать другой день", callback_data="nextrasp_teacher")])
  keyboard.append([InlineKeyboardButton(text="Отправить сообщение", callback_data="startconv")])
  keyboard.append([InlineKeyboardButton(text="➤ Выбрать преподавателя", callback_data="teacher_save")])
  return InlineKeyboardMarkup(inline_keyboard=keyboard)

# button = types.InlineKeyboardButton("Расписание", callback_data="rasp")
# keyboard = types.InlineKeyboardMarkup().add(button)