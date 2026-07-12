from aiogram.fsm.state import StatesGroup, State

class SaveGroup_Teacher(StatesGroup):
    Group = State()
    Teacher = State()
    
class ConversationData(StatesGroup):
    Group = State()
    Callback = State()
    MessageText = State()
    Setmessage = State()
    Admin = State()
    AdminFin = State()
    
class checkstats(StatesGroup):
    Group = State()
    removebt = State
    
class gpt(StatesGroup):
    stop = State()