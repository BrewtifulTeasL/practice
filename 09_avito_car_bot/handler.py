from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest
import keyboards as kb
from database import User, Car
from avito_parser import avito

router = Router()

class Form(StatesGroup):
    city_search = State()
    city_select = State()
    condition = State()
    transmission = State()
    brand = State()
    year = State()
    mileage = State()
    price = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user = User.get_or_none(User.tg_id == message.from_user.id)
    if not user or not user.location_id:
        await message.answer('Добро пожаловать. Введите ваш город для поиска:')
        await state.set_state(Form.city_search)
    else:
        await message.answer(f'Ваш город: {user.city_name}', reply_markup=kb.main)

@router.message(F.text == 'Изменить город')
async def change_city_start(message: Message, state: FSMContext):
    await message.answer('Введите название нового города:')
    await state.set_state(Form.city_search)

@router.message(Form.city_search)
async def search_city_step(message: Message, state: FSMContext):
    msg = await message.answer("Ищу города...")
    locations = avito.search_locations(message.text)

    if not locations:
        await msg.edit_text("Город не найден. Попробуйте другое название.")
        return

    await msg.edit_text("Выберите подходящий город:", reply_markup=kb.cities_list(locations))
    await state.set_state(Form.city_select)

@router.callback_query(Form.city_select, F.data.startswith('city_'))
async def select_city_step(callback: CallbackQuery, state: FSMContext):
    ignore, loc_id, loc_name = callback.data.split('_', 2)

    user, create = User.get_or_create(tg_id=callback.from_user.id)
    user.location_id = loc_id
    user.city_name = loc_name
    user.save()

    try:
        await callback.message.edit_text(f"Город {loc_name} сохранен!")
    except TelegramBadRequest:
        await callback.message.answer(f"Город {loc_name} сохранен!")

    await callback.message.answer("Теперь можно искать машины.", reply_markup=kb.main)
    await state.clear()

@router.callback_query(Form.city_select, F.data == "cancel_city")
async def cancel_city(callback: CallbackQuery, state: FSMContext):
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("Ввод города отменен.", reply_markup=kb.main)
    await state.clear()

@router.message(F.text == 'Поиск')
async def start_search_filters(message: Message, state: FSMContext):
    user = User.get_or_none(User.tg_id == message.from_user.id)
    if not user or not user.location_id:
        await message.answer("Сначала выберите город!", reply_markup=kb.main)
        return

    await message.answer("Выберите состояние автомобиля:", reply_markup=kb.condition_kb())
    await state.set_state(Form.condition)


@router.callback_query(Form.condition, F.data.startswith('cond_'))
async def set_condition(callback: CallbackQuery, state: FSMContext):
    cond = callback.data.split('_')[1]
    await state.update_data(condition=cond)

    await state.update_data(transmission=[])
    try:
        await callback.message.edit_text("Выберите коробку передач (можно несколько):",
                                         reply_markup=kb.transmission_kb([]))
    except TelegramBadRequest:
        await callback.message.answer("Выберите коробку передач (можно несколько):",
                                      reply_markup=kb.transmission_kb([]))

    await state.set_state(Form.transmission)

@router.callback_query(Form.transmission, F.data.startswith('trans_'))
async def set_transmission(callback: CallbackQuery, state: FSMContext):
    action = callback.data.split('_')[1]
    data = await state.get_data()
    selected = data.get('transmission', [])

    if action == 'done':
        try:
            await callback.message.delete()
        except Exception:
            pass

        await callback.message.answer("Введите Марку/Модель (или нажмите пропустить):", reply_markup=kb.skip_kb())
        await state.set_state(Form.brand)
        return

    if action in selected:
        selected.remove(action)
    else:
        selected.append(action)

    await state.update_data(transmission=selected)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb.transmission_kb(selected))
    except Exception:
        pass

@router.message(Form.brand)
async def set_brand(message: Message, state: FSMContext):
    await state.update_data(query=message.text)
    await message.answer("Введите Год выпуска (например: 2010-2015 или просто 2015):", reply_markup=kb.skip_kb())
    await state.set_state(Form.year)

@router.callback_query(Form.brand, F.data == 'skip_step')
async def skip_brand(callback: CallbackQuery, state: FSMContext):
    await state.update_data(query="")
    await callback.message.answer("Введите Год выпуска (например: 2010-2015):", reply_markup=kb.skip_kb())
    await state.set_state(Form.year)
    await callback.answer()

@router.message(Form.year)
async def set_year(message: Message, state: FSMContext):
    txt = message.text.strip()
    y_min, y_max = None, None
    if '-' in txt:
        parts = txt.split('-')
        if parts[0].isdigit():
            y_min = parts[0]
        if parts[1].isdigit():
            y_max = parts[1]
    elif txt.isdigit():
        y_min = txt

    await state.update_data(year_min=y_min, year_max=y_max)
    await message.answer("Введите Пробег (например: 0-100000):", reply_markup=kb.skip_kb())
    await state.set_state(Form.mileage)

@router.callback_query(Form.year, F.data == 'skip_step')
async def skip_year(callback: CallbackQuery, state: FSMContext):
    await state.update_data(year_min=None, year_max=None)
    await callback.message.answer("Введите Пробег (например: 0-100000):", reply_markup=kb.skip_kb())
    await state.set_state(Form.mileage)
    await callback.answer()

@router.message(Form.mileage)
async def set_mileage(message: Message, state: FSMContext):
    txt = message.text.strip()
    m_min, m_max = None, None
    if '-' in txt:
        parts = txt.split('-')
        if parts[0].isdigit():
            m_min = parts[0]
        if parts[1].isdigit():
            m_max = parts[1]
    elif txt.isdigit():
        m_max = txt

    await state.update_data(km_min=m_min, km_max=m_max)
    await message.answer("Введите Цену (например: 500000-1500000):", reply_markup=kb.skip_kb())
    await state.set_state(Form.price)

@router.callback_query(Form.mileage, F.data == 'skip_step')
async def skip_mileage(callback: CallbackQuery, state: FSMContext):
    await state.update_data(km_min=None, km_max=None)
    await callback.message.answer("Введите Цену (например: 500000-1500000):", reply_markup=kb.skip_kb())
    await state.set_state(Form.price)
    await callback.answer()

@router.message(Form.price)
async def set_price(message: Message, state: FSMContext):
    txt = message.text.strip()
    p_min, p_max = None, None
    if '-' in txt:
        parts = txt.split('-')
        if parts[0].isdigit():
            p_min = parts[0]
        if parts[1].isdigit():
            p_max = parts[1]
    elif txt.isdigit():
        p_max = txt

    await state.update_data(price_min=p_min, price_max=p_max)

    await message.answer("🔎 Начинаю поиск...", reply_markup=kb.main_search)
    await execute_search(message, state, page=0, is_new=True)

@router.callback_query(Form.price, F.data == 'skip_step')
async def skip_price(callback: CallbackQuery, state: FSMContext):
    await state.update_data(price_min=None, price_max=None)

    await callback.message.answer("🔎 Начинаю поиск...", reply_markup=kb.main_search)
    await execute_search(callback, state, page=0, is_new=True)

async def execute_search(message_obj, state: FSMContext, page=0, is_new=False):
    data = await state.get_data()
    user = User.get(User.tg_id == message_obj.from_user.id)

    avito_page = (page // 10) + 1

    cached_items = data.get('cached_items', [])
    cached_page = data.get('cached_avito_page', 0)
    total_avtio = 0

    if is_new or avito_page != cached_page or not cached_items:
        if isinstance(message_obj, Message):
            status = await message_obj.answer("⏳ Ищу варианты...")
        else:
            status = None
            await message_obj.answer("⏳ Загрузка...")

        filters = {
            'query': data.get('query'),
            'condition': data.get('condition'),
            'transmission': data.get('transmission'),
            'price_min': data.get('price_min'),
            'price_max': data.get('price_max'),
            'year_min': data.get('year_min'),
            'year_max': data.get('year_max'),
            'km_min': data.get('km_min'),
            'km_max': data.get('km_max'),
        }

        res = avito.get_items(user.location_id, filters, page=avito_page)

        if status:
            try:
                await status.delete()
            except:
                pass

        if not res or not res['items']:
            txt = "Ничего не найдено."
            if isinstance(message_obj, CallbackQuery):
                await message_obj.message.answer(txt, reply_markup=kb.main)
            else:
                await message_obj.answer(txt, reply_markup=kb.main)
            return

        cached_items = res['items']
        total_avtio = res['total_count']

        await state.update_data(cached_items=cached_items, cached_avito_page=avito_page, total_avito_count=total_avtio)
    else:
        total_avtio = data.get('total_avito_count', 0)

    limit = 5
    start = (page % 10) * limit
    end = start + limit
    batch = cached_items[start:end]

    if not batch:
        if isinstance(message_obj, CallbackQuery): await message_obj.answer("Конец списка")
        return

    old_ids = data.get('msg_ids', [])
    bot = message_obj.bot
    if isinstance(message_obj, CallbackQuery):
        chat_id = message_obj.message.chat.id
    else:
        chat_id = message_obj.chat.id

    for mid in old_ids:
        try:
            await bot.delete_message(chat_id, mid)
        except:
            pass

    new_ids = []

    bot_pages = (total_avtio + limit - 1) // limit
    has_next = page < bot_pages - 1

    for i, car in enumerate(batch):
        is_last = (i == len(batch) - 1)
        markup = kb.car_kb(car['link'], car['id'], page, is_last, has_next)

        try:
            if car['image']:
                msg = await bot.send_photo(
                    chat_id=chat_id,
                    photo=car['image'],
                    caption=f"🚘 {car['title']}\n💰 {car['price']}",
                    reply_markup=markup
                )
            else:
                msg = await bot.send_message(
                    chat_id=chat_id,
                    text=f"🚘 {car['title']}\n💰 {car['price']}\n(Нет фото)",
                    reply_markup=markup
                )
            new_ids.append(msg.message_id)
        except Exception as e:
            print(f"Ошибка отправки: {e}")

    await state.update_data(msg_ids=new_ids)


@router.callback_query(F.data == 'stop_search')
async def stop_search_handler(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    old_ids = data.get('msg_ids', [])

    for mid in old_ids:
        try:
            await callback.bot.delete_message(callback.message.chat.id, mid)
        except:
            pass

    await state.clear()

    await callback.message.answer("Поиск остановлен.", reply_markup=kb.main)
    await callback.answer()

@router.callback_query(F.data.startswith('page_'))
async def pagination_handler(callback: CallbackQuery, state: FSMContext):
    p = int(callback.data.split('_')[1])
    await execute_search(callback, state, page=p)
    try:
        await callback.answer()
    except:
        pass

@router.callback_query(F.data.startswith('fav_'))
async def fav_handler(callback: CallbackQuery, state: FSMContext):
    cid = callback.data.split('_')[1]
    data = await state.get_data()
    items = data.get('cached_items', [])

    item = next((x for x in items if str(x['id']) == str(cid)), None)
    if item:
        uid = callback.from_user.id
        if not Car.select().where((Car.user_id == uid) & (Car.avito_id == str(cid))).exists():
            Car.create(
                user_id=uid,
                avito_id=str(cid),
                name=item['title'],
                price=item['price'],
                image=item['image'] if item['image'] else "",
                link=item['link']
            )
            await callback.answer("✅ Сохранено")
        else:
            await callback.answer("⚠️ Уже в избранном")
    else:
        await callback.answer("Ошибка данных")

@router.message(F.text == 'Желаемое')
async def show_favs(message: Message, state: FSMContext):
    await favorites(message, state, page=0)

async def favorites(message_obj, state: FSMContext, page=0):
    uid = message_obj.from_user.id
    cars = list(Car.select().where(Car.user_id == uid).order_by(Car.id.desc()))

    bot = message_obj.bot
    if isinstance(message_obj, CallbackQuery):
        chat_id = message_obj.message.chat.id
    else:
        chat_id = message_obj.chat.id

    if not cars:
        if isinstance(message_obj, CallbackQuery):
            await message_obj.answer("Список желаемого пуст", show_alert=True)
            data = await state.get_data()
            old_ids = data.get('fav_msg_ids', [])
            for mid in old_ids:
                try:
                    await bot.delete_message(chat_id, mid)
                except:
                    pass
            try:
                await message_obj.message.answer("Тут пока ничего нет", reply_markup=kb.main)
            except:
                await bot.send_message(chat_id, "Тут пока ничего нет", reply_markup=kb.main)
        else:
            await message_obj.answer("Тут пока ничего нет")
        return

    limit = 5
    start = page * limit
    end = start + limit
    batch = cars[start:end]

    if not batch:
        if page > 0:
            await favorites(message_obj, state, page - 1)
        return

    data = await state.get_data()
    old_ids = data.get('fav_msg_ids', [])

    for mid in old_ids:
        try:
            await bot.delete_message(chat_id, mid)
        except:
            pass

    new_ids = []
    total_pages = (len(cars) + limit - 1) // limit
    has_next = page < total_pages - 1

    for i, c in enumerate(batch):
        is_last = (i == len(batch) - 1)
        markup = kb.fav_car_kb(c.link, c.id, page, is_last, has_next)

        try:
            if c.image:
                msg = await bot.send_photo(chat_id=chat_id, photo=c.image, caption=f"{c.name}\n{c.price}",
                                           reply_markup=markup)
            else:
                msg = await bot.send_message(chat_id=chat_id, text=f"{c.name}\n{c.price}\n(Нет фото)",
                                             reply_markup=markup)
            new_ids.append(msg.message_id)
        except Exception as e:
            print(f"Ошибка вывода избранного: {e}")

    await state.update_data(fav_msg_ids=new_ids)

@router.callback_query(F.data.startswith('favpage_'))
async def on_fav_pagination(callback: CallbackQuery, state: FSMContext):
    p = int(callback.data.split('_')[1])
    await favorites(callback, state, page=p)
    try:
        await callback.answer()
    except:
        pass

@router.callback_query(F.data.startswith('delfav_'))
async def on_delete_fav(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split('_')
    db_id = parts[1]
    page = int(parts[2])

    try:
        Car.delete().where(Car.id == db_id).execute()
        await callback.answer("Удалено")
        await favorites(callback, state, page=page)
    except Exception as e:
        await callback.answer("Ошибка удаления")