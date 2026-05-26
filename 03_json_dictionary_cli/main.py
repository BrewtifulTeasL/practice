import requests
data = requests.get("https://api.open-meteo.com/v1/forecast?latitude=59.94&longitude=30.31&current_weather=true")
print(f"СЕЙЧАС {data.json()["current_weather"]["temperature"]}{data.json()["current_weather_units"]["temperature"]}")

import json

with open("data.json", encoding="utf-8") as fa:
    data = json.load(fa)

# for i in range(len(data["products"])):
#9.2
i = int(input("Сколько хотите добавить товаров?\n"))
for j in range(i):
    name = input("Название: ")
    price = int(input("Цена: "))
    available = input("В наличии? True/False: ") == "True"
    weight = int(input("Вес: "))

    new_product = {
        "name": name,
        "price": price,
        "available": available,
        "weight": weight
    }

    data["products"].append(new_product)

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    
    
for product in data["products"]:
    if product["name"]:
        name = product["name"]
    if product["price"]:
        price = product["price"]
    if product["available"] == True or product["available"] == False:
        available = product["available"]
    if product["weight"]:
       weight = product["weight"]
       
    #9.1   
    print(f"Название: {name}\n Цена: {price}\n Вес: {weight}\n{"В наличии" if available == True else "Нет в наличии!"}")
    

    

