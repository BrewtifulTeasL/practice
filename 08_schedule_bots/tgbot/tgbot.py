from aiogram import Bot, Dispatcher
import asyncio
from handlers import bot_messages, user_commands, savesbd, message_answer
from callbacks import pagination

from requests.exceptions import RequestException
from data.database import db, UserTG
from data.parsingsite import WebsiteParser
from babel.dates import format_date
import datetime
import requests
import pytz

from config_reader import config

async def main():
  bot = Bot(token=config.TG_ACCESS_TOKEN.get_secret_value(), parse_mode="HTML")
  dp = Dispatcher()
  dp.include_routers(user_commands.router, pagination.router, savesbd.router, message_answer.router, bot_messages.router)
  await bot.delete_webhook(drop_pending_updates=True)
  # asyncio.create_task(mains(bot))
  # await dp.start_polling(bot)
  await asyncio.gather(mains(bot), dp.start_polling(bot))
  

  
async def send_rasp(proverka, bot):
  url = await daytime()
  start_time = datetime.time(9, 00)
  end_time = datetime.time(22, 00)
  while True:  # вместо рекурсии
    try:
      response = await asyncio.to_thread(requests.get, url[0])
      response1 = await asyncio.to_thread(requests.get, url[1])
      response2 = await asyncio.to_thread(requests.get, url[9])
      now = datetime.datetime.now().time()
      if start_time <= now <= end_time:
        if response.status_code == 200 and response1.status_code == 200 and response2.status_code == 200 and proverka == 0:
          users_group = UserTG.select().where((UserTG.notifications == True) & (UserTG.user_group != ''))
          teacher_group = UserTG.select().where((UserTG.notifications_teacher == True) & (UserTG.teacher_group != ''))
          tasks = [send_notification(user, "group", bot) for user in users_group]
          tasks += [send_notification(user, "teacher", bot) for user in teacher_group]
          await asyncio.gather(*tasks)
          proverka = 1
          break
        else:
          await asyncio.sleep(300)
      else:
        break
    except RequestException as e:
      await bot.send_message(chat_id=767017114, text=f"Ошибка запроса send_rasp:{e}")
      await asyncio.sleep(1)
      continue
    except Exception as e:
      await bot.send_message(chat_id=767017114, text=f"Лог-ошибка send_rasp:{e}")
      await asyncio.sleep(1)
      continue
    
async def send_notification(user, user_type, bot: Bot):
  try:
    try:
      url = await daytime() #url 4 сегодня 5 завтра 6 пятница 7 суббота 8 воскресенье
    except Exception as e:
      await bot.send_message(chat_id=767017114, text=f"Ошибка запроса daytime:{e}")
      await asyncio.sleep(.05)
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
    else:
      message = f"{format_date(url[5], format='EEEE', locale='ru').capitalize()} {url[5].day}.{url[5].month}\n{result}"
    try:
      await bot.send_message(chat_id=user_id, text=message)
      await asyncio.sleep(.05)
    except Exception as e:
      await bot.send_message(chat_id=767017114, text=f"Ошибка отправки сообщения:{e} {user_id}")
      await asyncio.sleep(.05)
  except RequestException as e:
    await bot.send_message(chat_id=767017114, text=f"Ошибка запроса send_notification:{e}")
    await asyncio.sleep(10)
  except Exception as e:
    await bot.send_message(chat_id=767017114, text=f"Лог-ошибка send_notification:{e}")
    await asyncio.sleep(10)
    
async def mains(bot: Bot):
  check = 0
  while True:
    try:
      now = datetime.datetime.now()
      if check == 0:
        target_time = now.replace(hour=10, minute=0, second=0, microsecond=0)
        check = 1
      if now < target_time:
        delta = target_time - now
        await bot.send_message(chat_id=767017114, text=f"Лог: ждать {delta.total_seconds()}")
        await asyncio.sleep(delta.total_seconds())
        task = asyncio.create_task(send_rasp(0, bot))
        await task
      else:
        target_time += datetime.timedelta(days=1)
    except Exception as e:
      await bot.send_message(chat_id=767017114, text=f"Лог-ошибка main:{e}")
      await asyncio.sleep(20)
      continue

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

# # Задать или изменить user_group и teacher_group
# user = UserTG.get(UserTG.user_id == <user_id>)  # замените <user_id> на ID пользователя
# user.user_group = <user_group>  # замените <user_group> на значение user_group
# user.teacher_group = <teacher_group>  # замените <teacher_group> на значение teacher_group
# user.save()

if __name__ == "__main__":
  asyncio.run(main())
    
# async def on_startup(dp):
#     await bot.send_message(chat_id=YOUR_CHAT_ID, text='Бот запущен')

# async def on_shutdown(dp):
#     await bot.send_message(chat_id=YOUR_CHAT_ID, text='Бот остановлен')
