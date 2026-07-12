from bs4 import BeautifulSoup
import datetime
import pytz
import asyncio
import aiohttp
import socket
import re
import chardet

class WebsiteParser:
  def __init__(self, group=None, link_index=None, simvol=None):
    self.url = None
    self.group = group
    self.link_index = link_index
    #m;g;t
    self.simvol = simvol

  async def fetch_page(self):
    tz = pytz.timezone('Europe/Moscow') 
    today = datetime.datetime.now(tz)
    match self.link_index:
      case 0: self.url = f"http://rasp.spbtk.ru/{self.simvol}{today.strftime('%d%m')}.htm"
      case 1:
        tomorrow = today + datetime.timedelta(days=1)
        self.url = f"http://rasp.spbtk.ru/{self.simvol}{tomorrow.strftime('%d%m')}.htm"
        # self.url = f"http://rasp.spbtk.ru/t1312.htm"
        # self.url = f"http://rasp.spbtk.ru/t2411.htm"
      case 6:
        self.url = "https://spbtk.ru/category/новости/"
      case 3 | 7:
        until_saturday = (5 - today.weekday() + 7) % 7
        # until_saturday = 4 - today.weekday()
        this_saturday = today + datetime.timedelta(days=until_saturday)
        self.url = f"http://rasp.spbtk.ru/{self.simvol}{this_saturday.strftime('%d%m')}.htm"
        # print(f"{until_saturday}\n{this_saturday}\n{self.url}")
      case 2:
        until_friday = 4 - today.weekday()
        this_friday = today + datetime.timedelta(days=until_friday)
        self.url = f"http://rasp.spbtk.ru/{self.simvol}{this_friday.strftime('%d%m')}.htm"
      case 4:
        until_monday = (0 - today.weekday()) % 7
        this_monday = today + datetime.timedelta(days=until_monday)
        self.url = f"http://rasp.spbtk.ru/{self.simvol}{this_monday.strftime('%d%m')}.htm"
      case 5: self.url = "http://spbtk.ru/raspisanie/"
    headers = {
      'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
      'Accept-Language': 'ru,en;q=0.9,en-GB;q=0.8,en-US;q=0.7',
      'Cache-Control': 'max-age=0',
      'Connection': 'keep-alive',
      'Upgrade-Insecure-Requests': '1',
      'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0',
    }
    
    conn = aiohttp.TCPConnector(
      family=socket.AF_INET,
      ssl=False,
    )
    
    async with aiohttp.ClientSession(connector=conn) as session:
      async with session.get(self.url, headers=headers) as response:
        if response.status == 200:
          if self.link_index == 7:
            return True
          # raw_response = await response.read()
          # encoding = chardet.detect(raw_response)['encoding']
          # print(encoding)
          # response = raw_response.decode(encoding)
          
          # response = await response.text(encoding='windows-1251')
          response = await response.read()
          soup = BeautifulSoup(response, 'lxml')
          return soup
        else:
          if self.link_index == 7:
            #3333333333333333333333333333333333333333333333333333333333333333333333333333333333333333
            return False
          return None

  async def parse_data(self, soup):
    # soup = BeautifulSoup(html, 'lxml')

    target_group = self.group
    # table = soup.find('table', {'border': '1', 'cellpadding': '0', 'cellspacing': '0'})
    # tr_tags = table.find_all('tr', class_='capt')
    tr_tags = soup.find_all('tr', class_='capt')
    
    # pattern = re.compile(r'^\d+')
    results = {}
    for tr in tr_tags:
      td = tr.find('td', class_='capt')
      if td:
        text = td.text.strip()
        # if pattern.match(text) and text.startswith(target_group):
        # if pattern.match(text) and target_group in text:
        if text.startswith(target_group):
          start_text = text  # сохр. начальное значение text
          td_tags = tr.find_all('td')
          for i, td in enumerate(td_tags):
            inner_table = td.find('table')
            if inner_table:
              body_tds = inner_table.find_all('td', class_='body')
              if all(not body_td.text.strip() for body_td in body_tds):
                result = "нет"
              else:
                # информацию отдельно для каждого 'td' тега
                # info = [body_td.text.strip() for body_td in body_tds if body_td.text.strip()]
                info = list(filter(None, (body_td.text.strip() for body_td in body_tds)))
                # Проверяем, является ли 3 элемент пустым
                if len(info) > 3:
                  # если второй элемент не пуст, объединяем первые три элемента
                  result = ' - '.join(info[:3])
                else:
                  # если второй элемент пуст, объединяем только первые два элемента
                  result = ' - '.join(info[:2])
                if len(info) > 2:
                  result += ' - '.join(info[3:])
              if i not in results:
                results[i] = result
              else:
                if result != results[i] and result != "нет":
                  # разбиваем существующую и новую строки на части
                  existing_parts = results[i].split(' - ')
                  new_parts = result.split(' - ')
                  if len(info) < 4:
                    # сравнивание части и объединяе только уникальных
                    merged_parts = [existing_parts[j] if existing_parts[j] == new_parts[j] else existing_parts[j] + ' ⇄  ' + new_parts[j] for j in range(len(existing_parts))]
                    results[i] = '\n👩‍🏫 '.join(merged_parts)
                  elif len(info) < 5:
                    # сравнивание части и объединяе только уникальных
                    merged_parts = [existing_parts[j] if existing_parts[j] == new_parts[j] else existing_parts[j] + ' ⇄  ' + new_parts[j] for j in range(len(existing_parts))]
                    results[i] = ' '.join(merged_parts)
    if not results:
      if self.simvol == "m":
        self.simvol = "g"
        return await self.run()
      elif self.simvol == "g":
        return f"В этот день у вас нет занятий. Возможно, вы ввели название своей группы некорректно. Пожалуйста, проверьте это и попробуйте снова.\n\n У вас выбрана '{self.group}' группа, чтобы сменить нажмите на кнопку 'Выбрать группу'"
      # elif self.simvol == "t":
      #   return f"В этот день у вас нет занятий. Возможно, вы ввели свю фамилию некорректно. Пожалуйста, проверьте это и попробуйте снова.\n\n У вас выбран '{self.group}' преподаватель, чтобы сменить нажмите на кнопку 'Выбрать преподавателя'"
    while results and "нет" in results[next(reversed(results))]:
      results.pop(next(reversed(results)))

    lessons = list(results.values())
    pairs = [lessons[i:i+2] for i in range(0, len(lessons), 2)]
    output = [start_text]
    for i, pair in enumerate(pairs, start=1):
      # clean_pair = re.sub(r'подгр\.: \d+/\d+', '', pair[0])
      # if len(pair) == 2 and pair[1] != 'нет' or pair[0] == 'нет' and pair[1] == 'нет' or pair[0] == 'нет' and pair[1] != 'нет':
      #   output.append(f"{i}. Пара ➦  {clean_pair}")
      # else:
      #   output.append(f"{i}. Пол-пары ➦  {clean_pair}")
      clean_pair1 = re.sub(r'подгр\.: \d+/\d+', '', pair[0])
      if len(pair) > 1:
        clean_pair2 = re.sub(r'подгр\.: \d+/\d+', '', pair[1])
      if len(pair) == 2 and pair[0] == "нет" and pair[1] != "нет":
        output.append(f"{i}. Пол-пары(вторая половина) ➦  {clean_pair2}")
      elif len(pair) == 2 and pair[0] != "нет" and pair[1] == "нет":
        output.append(f"{i}. Пол-пары(первая половина) ➦  {clean_pair1}")
      elif len(pair) == 2 and pair[0] == "нет" and pair[1] == "нет":
        output.append(f"{i}. Пара ➦  {clean_pair1}")
      # elif len(pair) == 2 and pair[0].startswith(pair[1]):
      elif len(pair) == 2 and pair[0].split()[0] != pair[1].split()[0]:
        output.append(f"{i}. Пол-пары ➦  {clean_pair1}\nи Пол-пары ➦  {clean_pair2}")
      elif len(pair) == 2 and pair[0].split()[0] == pair[1].split()[0]:
        output.append(f"{i}. Пара ➦  {clean_pair1}")
      elif len(pair) == 1:
        output.append(f"{i}. Пол-пары(первая половина) ➦  {clean_pair1}")
      else:
        output.append(f"{i}. Пол-пары ➦  {clean_pair1}")
    return "\n".join(output)

  async def parse_teacher(self, soup):
    target_group = self.group
    tr_tags = soup.find_all('tr', class_='capt')
    results = {}
    for tr in tr_tags:
      td = tr.find('td', class_='capt')
      if td:
        text = td.text.strip()
        # if text.startswith(target_group):
        if re.search(r'\b' + target_group + r'(\.| |$)', text):
          start_text = text  # сохр. начальное значение text
          td_tags = tr.find_all('td')
          for i, td in enumerate(td_tags):
            inner_table = td.find('table')
            if inner_table:
              body_tds = inner_table.find_all('td', class_='body')
              if all(not body_td.text.strip() for body_td in body_tds):
                result = "нет"
              else:
                # информацию отдельно для каждого 'td' тега
                # info = [body_td.text.strip() for body_td in body_tds if body_td.text.strip()]
                info = list(filter(None, (body_td.text.strip() for body_td in body_tds)))
                # является ли 3 элемент пустым
                if len(info) >= 3:
                  # если второй элемент не пуст, объединяем первые три элемента
                  result = ' - '.join(info[:4])
                else:
                  # если второй элемент пуст, объединяем только первые два элемента
                  result = ' - '.join(info[:3])
                if len(info) > 2:
                  result += ' - '.join(info[4:])
              if i not in results:
                results[i] = result
          break
    if not results and self.simvol == "t":
      return f"В этот день у вас нет занятий. Возможно, вы ввели свою фамилию некорректно. Пожалуйста, проверьте это и попробуйте снова.\n\n У вас выбран '{self.group}' преподаватель, чтобы сменить нажмите на кнопку 'Выбрать преподавателя'"
    while results and "нет" in results[next(reversed(results))]:
      results.pop(next(reversed(results)))

    lessons = list(results.values())
    pairs = [lessons[i:i+2] for i in range(0, len(lessons), 2)]
    output = [start_text]
    for i, pair in enumerate(pairs, start=1):
      # clean_pair = re.sub(r'подгр\.: \d+/\d+', '', pair[0])
      # if len(pair) == 2 and pair[1] != 'нет' or pair[0] == 'нет' and pair[1] == 'нет' or pair[0] == 'нет' and pair[1] != 'нет':
      #   output.append(f"{i}. Пара ➦  {clean_pair}")
      # else:
      #   output.append(f"{i}. Пол-пары ➦  {clean_pair}")
      
      #//////////////////////
      # clean_pair1 = re.sub(r'подгр\.: \d+/\d+', '', pair[0])
      # if len(pair) == 2 and pair[1] != 'нет':
      #   clean_pair2 = re.sub(r'подгр\.: \d+/\d+', '', pair[1])
      #   output.append(f"{i}. Пол-пары ➦  {clean_pair1} и Пол-пары ➦ {clean_pair2}")
      # elif pair[0] == 'нет':
      #   output.append(f"{i}. Пара ➦  нет")
      # else:
      #   output.append(f"{i}. Пара ➦  {clean_pair1}")
      #//////////////////////
      # clean_pair1 = re.sub(r'подгр\.: \d+/\d+', '', pair[0])
      # clean_pair2 = re.sub(r'подгр\.: \d+/\d+', '', pair[1]) if len(pair) == 2 and pair[1] != 'нет' else None
      # if pair[0] == 'нет' and clean_pair2:
      #   output.append(f"{i}. Пол-пары ➦  {clean_pair2}")
      # elif clean_pair2:
      #   output.append(f"{i}. Пол-пары ➦  {clean_pair1} и Пол-пары ➦ {clean_pair2}")
      # else:
      #   output.append(f"{i}. Пара ➦  {clean_pair1}")
      #//////////////////////
      clean_pair1 = re.sub(r'подгр\.: \d+/\d+', '', pair[0])
      if len(pair) > 1:
        clean_pair2 = re.sub(r'подгр\.: \d+/\d+', '', pair[1])
      if len(pair) == 2 and pair[0] == "нет" and pair[1] != "нет":
        output.append(f"{i}. Пол-пары(вторая половина) ➦  {clean_pair2}")
      elif len(pair) == 2 and pair[0] != "нет" and pair[1] == "нет":
        output.append(f"{i}. Пол-пары(первая половина) ➦  {clean_pair1}")
      elif len(pair) == 2 and pair[0] == "нет" and pair[1] == "нет":
        output.append(f"{i}. Пара ➦  {clean_pair1}")
      # elif len(pair) == 2 and pair[0].startswith(pair[1]):
      elif len(pair) == 2 and pair[0].split()[0] != pair[1].split()[0]:
        output.append(f"{i}. Пол-пары ➦  {clean_pair1}\nи Пол-пары ➦  {clean_pair2}")
      elif len(pair) == 2 and pair[0].split()[0] == pair[1].split()[0]:
        output.append(f"{i}. Пара ➦  {clean_pair1}")
      elif len(pair) == 1:
        output.append(f"{i}. Пол-пары(первая половина) ➦  {clean_pair1}")
      else:
        output.append(f"{i}. Пол-пары ➦  {clean_pair1}")
    return "\n".join(output)
    
  async def raspimg(self, soup):
    image = soup.select_one('#post-316 > div > p > a > img') #post-316 > div > p:nth-child(22) > a > img
    return image['src'] if image and image.has_attr('src') else None

  async def news(self, soup):
    news1 = soup.find('a', attrs={'rel': 'bookmark'})
    if news1: text1 = news1.get_text()
    else: None
    news2 = soup.find('div', class_='entry')
    if news2: text2 = news2.get_text()
    else: None
    return text1, text2
  
  async def run(self):
    html = await self.fetch_page()
    if html:
      match self.link_index:
        case 5:
          result = await self.raspimg(html)
        case 6:
          result = await self.news(html)
        case _:
          match self.simvol:
            case "t":
              result = await self.parse_teacher(html)
            case _:
              result = await self.parse_data(html)
    else:
      match self.link_index:
        case 5:
          result = "Сайт не работает"
        case _:
          match self.simvol:
            case "t":
              result = f"📌 Расписание еще не появилось на сайте, или это выходные.\nУ Вас выбрана фамилия: '{self.group}'"
            case _:
              result = f"📌 Расписание еще не появилось на сайте, или это выходные.\nУ вас выбрана '{self.group}' группа"
    return result
      # else:
      #   result = "📌 Расписание еще не появилось на сайте, или это выходные."
      # return result

# async def main():
#   parser = WebsiteParser(None, 6, None)
#   url = await parser.run()
# asyncio.run(main())
  
# async def main():
#   import time
  
#   start_time = time.time()
#   parser = WebsiteParser(".", 1, "t")
#   await parser.fetch_page()
#   pars = await parser.run()
#   print(pars)
  
#   end_time = time.time()
#   execution_time = end_time - start_time
#   print(f"выполнилось за: {execution_time} секунд")

# asyncio.run(main())

# async def main():
#   import time
  
#   start_time = time.time()
#   parser = WebsiteParser(None, 6, None)
#   url = await parser.run()
#   print(url[0] + url[1])
#   end_time = time.time()
#   execution_time = end_time - start_time
#   print(f"выполнилось за: {execution_time} секунд")

# asyncio.run(main())