import asyncio
from config import TOKEN
from aiogram import Bot, Dispatcher
from handler import router
from database import db, User, Car

async def on_startup():
    db.connect()
    db.create_tables([User, Car], safe=True)
    db.close()

async def main():
    await on_startup()
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass