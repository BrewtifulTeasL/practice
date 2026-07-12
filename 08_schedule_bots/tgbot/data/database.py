from peewee import *

# подключение к бд SQLite
db = SqliteDatabase('../user_database.db')
# db = SqliteDatabase('..\\user_database.db')

# базовая модель
class BaseModel(Model):
  class Meta:
    database = db
  
# модель пользователя
class UserTG(BaseModel):
  user_id = IntegerField(unique=True)
  user_group = CharField(null=True)
  teacher_group = CharField(null=True)
  notifications = CharField(default=False)
  notifications_teacher = CharField(default=False)
  role = CharField(null=True)

# подключение к базе данных и создание таблицы
db.connect()
db.create_tables([UserTG], safe=True)