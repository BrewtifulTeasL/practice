from peewee import *

db = SqliteDatabase('base.db')

class BaseModel(Model):
    class Meta:
        database = db

class User(BaseModel):
    tg_id = IntegerField(unique=True)
    city_name = CharField(null=True)
    location_id = CharField(null=True)

class Car(BaseModel):
    user_id = IntegerField()
    avito_id = CharField()
    name = CharField()
    price = CharField()
    image = CharField()
    link = CharField()