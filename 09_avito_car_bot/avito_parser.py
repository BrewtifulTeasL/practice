import requests
import time
import urllib.parse
import json
from DrissionPage import ChromiumPage, ChromiumOptions


class AvitoParser:
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'accept': 'application/json',
            'accept-language': 'ru,en;q=0.9',
            'content-type': 'application/json',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'x-requested-with': 'XMLHttpRequest',
        }
        self.cookies = None

    def get_cookies(self):
        co = ChromiumOptions()
        # co.set_paths(browser_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe") # для моей винды, не трогать
        co.set_paths(browser_path='/Applications/Chromium.app/Contents/MacOS/Chromium') # для мака
        co.headless(True)
        co.set_argument('--headless=new')
        co.set_argument('--blink-settings=imagesEnabled=false')
        co.set_argument('--disable-notifications')

        try:
            page = ChromiumPage(co)
            page.set.timeouts(page_load=2) #max 2 мин на загрузку стр
            try:
                page.get('https://www.avito.ru/', retry=0, show_errmsg=False)
            except:
                pass
            start_time = time.time()
            while time.time() - start_time < 15:
                cookies_list = page.cookies()
                cookies2 = {}
                for c in cookies_list:
                    name = c['name'] # имя кука
                    value = c['value'] # значение кука
                    cookies2[name] = value # доб. в словарь

                if '_avisc' in cookies2 or 'srv_id' in cookies2:
                    page.stop_loading()
                    page.quit()
                    return cookies2
                time.sleep(0.2)
            page.quit()
            return None
        except:
            return None

    def search_locations(self, city_name):
        encoded_city = urllib.parse.quote(city_name)
        url = f'https://www.avito.ru/web/1/slocations?limit=10&q={encoded_city}'
        try:
            resp = self.session.get(url, headers=self.headers)
            data = resp.json()
            locations = data.get('locations', []) or data.get('result', {}).get('locations', [])

            result = []
            for loc in locations:
                name = loc.get('names', {}).get('1', loc.get('name'))
                parent = loc.get('parent', {}).get('name', '')
                if parent: display = f"{name} ({parent})"
                else:
                    display = name

                result.append({'id': loc['id'], 'name': display})
            return result
        except:
            return []

    def get_items(self, location_id, filters, page=1):
        base_url = 'https://www.avito.ru/web/1/js/items'

        params = {
            'categoryId': '9',
            'locationId': location_id,
            'page': str(page),
            'sort': 'default',
            'query': filters.get('query', '')
        }

        if filters.get('condition') == 'new':
            params['params[1283][0]'] = '14756'
        elif filters.get('condition') == 'used':
            params['params[1283][0]'] = '14755'

        trans_map = {'1': '331254', '2': '331255', '3': '331257', '4': '331256'}
        selected_trans = filters.get('transmission', [])
        if selected_trans:
            for i, t_key in enumerate(selected_trans):
                t_id = trans_map.get(t_key)
                if t_id:
                    params[f'params[110008][{i}]'] = t_id

        if filters.get('price_min'):
            params['pmin'] = filters['price_min']
        if filters.get('price_max'):
            params['pmax'] = filters['price_max']
        if filters.get('year_min'):
            params['params[164669][from]'] = filters['year_min']
        if filters.get('year_max'):
            params['params[164669][to]'] = filters['year_max']
        if filters.get('km_min'): params['params[2687][from]'] = filters['km_min']
        if filters.get('km_max'): params['params[2687][to]'] = filters['km_max']

        for attempt in range(2):
            try:
                req_headers = self.headers.copy()
                if self.cookies:
                    req_cookies = self.cookies
                else:
                    req_cookies = None

                response = self.session.get(base_url, params=params, headers=req_headers, cookies=req_cookies)

                if response.status_code == 403:
                    self.cookies = self.get_cookies()
                    if not self.cookies:
                        return None
                    continue

                if response.status_code == 200:
                    return self.parse_response(response.json())
            except:
                return None
        return None

    def parse_response(self, data):
        result = []
        catalog = data.get('catalog', {})
        items = catalog.get('items', [])
        total_count = data.get('count', 0) or data.get('totalCount', 0)

        for item in items:
            if item.get('type') != 'item':
                continue

            price = item.get('priceDetailed', {}).get('string')
            if not price:
                price = f"{item.get('price', 0)} ₽"

            images = item.get('images', [])
            photo_url = None

            if images:
                first_image_dict = images[0]
                if isinstance(first_image_dict, dict):
                    for val in first_image_dict.values():
                        if isinstance(val, str) and val.startswith('http'):
                            photo_url = val
                            break

            link_suffix = item.get('urlPath') or item.get('url')
            if link_suffix:
                link = f"https://www.avito.ru{link_suffix}"
            else:
                link = "https://www.avito.ru"

            result.append({
                'id': item.get('id'),
                'title': item.get('title', 'Без названия'),
                'price': price,
                'image': photo_url,
                'link': link
            })

        return {'items': result, 'total_count': total_count}

avito = AvitoParser()