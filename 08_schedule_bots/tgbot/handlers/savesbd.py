from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from utils.states import SaveGroup_Teacher
from data.database import db, UserTG
# from keyboards.builders import savesgroup, savesteacher
# from keyboards.reply import rkey
import string
from keyboards import inline

router = Router()

@router.callback_query(F.data == 'group_save')
async def savesgroup(call: CallbackQuery, state: FSMContext):
    await state.set_state(SaveGroup_Teacher.Group)
    # await call.message.answer("Введите номер группы")
    await call.message.edit_text("Введите номер группы")
    await call.answer()
    
@router.callback_query(F.data == 'teacher_save')
async def savesteacher(call: CallbackQuery, state: FSMContext):
    await state.set_state(SaveGroup_Teacher.Teacher)
    await call.message.edit_text("Введите фамилию преподавателя")
    await call.answer()
    
@router.message(SaveGroup_Teacher.Group)
async def group_lvl(message: Message, state: FSMContext):
    # await state.finish()
    
    if isinstance(message.text, str) and message.text.isdigit() and len(message.text) >=3 and int(message.text) < 500:
        # await state.update_data(Group=message.text)
        # data = await state.get_data()
        # await state.clear()
        # await message.answer(f"Группа {data['Group']} сохранена!")
        user_id = str(message.from_user.id)
        user, created = UserTG.get_or_create(user_id=user_id, defaults={'user_group': message.text})
        if not created:
            user.user_group = message.text
        user.save()
        await state.clear()
        await message.answer(f"Группа {user.user_group} сохранена!", reply_markup=await inline.buttongroup(True))
    else:
        await message.answer("Номер группы должен быть трехзначным числом, не превышающим 500. Пожалуйста, убедитесь, что ваш номер группы соответствует этим критериям.\nВведите номер группы заново.")
    # await message.answer(f"Отлично {data['Group']}", reply_markup=rkey) #В конце кнопку начальную вывести с расписанием
    
@router.message(SaveGroup_Teacher.Teacher)
async def teacher_lvl(message: Message, state: FSMContext):
    
    if isinstance(message.text, str) and all(i.isalpha() or i.isspace() or i in string.punctuation for i in message.text) and len(message.text) >=3: 
        user_id = str(message.from_user.id)
        user, created = UserTG.get_or_create(user_id=user_id, defaults={'teacher_group': message.text})
        if not created:
            user.teacher_group = message.text
        user.save()
        await state.clear()
        await message.answer(f"Ваша фамилия {user.teacher_group} сохранена!", reply_markup=await inline.buttonteacher(True))
    else:
        await message.answer("Фамилия может содержать только буквы и быть не короче трех символов.\nВведите фамилию заново.")
    
  