class Restaurant:
    def __init__(self, restaurant_name, cuisine_type, Rank = 0):
        self.restaurant_name = restaurant_name # название ресторана
        self.cuisine_type = cuisine_type # тип кухни
        self.Rank = Rank
        self.cleaner = cleaner()
    
    def describe_restaurant(self):
        print("Название ресторана: ", self.restaurant_name)
        print("Тип кухни: ", self.cuisine_type)
        print("Рейтинг: ", self.Rank, "\n")
    
    def open_restaurant(self):
        print("Ресторан открыт")
    
    def Ranked_up(self, Ranked):
        if self.Rank != 0:
            print(f"Измение рейтинга с {self.Rank} на {Ranked}")
        else: print(f"Рейтинг установлен - {Ranked}")
        self.Rank = Ranked
        return self.Rank
    
    def start_cleaning(self):
        self.cleaner.clean()

class cleaner:
    def clean(self):
        print("Уборщик убрал")
    
# 10.1
print("\n")
newRestaurant = Restaurant("Вкусный дом", "Русская кухня")
print(newRestaurant.restaurant_name)
print(newRestaurant.cuisine_type)

newRestaurant.describe_restaurant()
newRestaurant.open_restaurant()

print("\n", 6*"-", "\n")
# 10.2
restaurant1 = Restaurant("Суши Бар", "Японская кухня")
restaurant2 = Restaurant("PizzaMAG", "Итальянская кухня")
restaurant3 = Restaurant("Taco", "Мексиканская кухня")

restaurant1.describe_restaurant()
restaurant2.describe_restaurant()
restaurant3.describe_restaurant()

print("\n", 6*"-", "\n")
# 10.3
newRestaurant.Ranked_up(5)
print("Новый рейтинг:", newRestaurant.Rank)
    
print("\n", 6*"-", "\n")
# 10.4
newRestaurant = Restaurant("Вкусный дом", "Русская кухня", 5)
newRestaurant.start_cleaning()