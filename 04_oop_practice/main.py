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
# print("\n")
# newRestaurant = Restaurant("Вкусный дом", "Русская кухня")
# print(newRestaurant.restaurant_name)
# print(newRestaurant.cuisine_type)

# newRestaurant.describe_restaurant()
# newRestaurant.open_restaurant()

# print("\n", 6*"-", "\n")
# # 10.2
# restaurant1 = Restaurant("Суши Бар", "Японская кухня")
# restaurant2 = Restaurant("PizzaMAG", "Итальянская кухня")
# restaurant3 = Restaurant("Taco", "Мексиканская кухня")

# restaurant1.describe_restaurant()
# restaurant2.describe_restaurant()
# restaurant3.describe_restaurant()

# print("\n", 6*"-", "\n")
# # 10.3
# newRestaurant.Ranked_up(5)
# print("Новый рейтинг:", newRestaurant.Rank)
    
# print("\n", 6*"-", "\n")
# # 10.4
# newRestaurant = Restaurant("Вкусный дом", "Русская кухня", 5)
# newRestaurant.start_cleaning()


class IceCreamStand(Restaurant):
    def __init__(self, restaurant_name, cuisine_type, flavors, location, work_hours, Rank=0):
        super().__init__(restaurant_name, cuisine_type, Rank)
        self.flavors = flavors
        self.location = location
        self.work_hours = work_hours
        self.stick_ice = []
        self.cone_ice = []

    def show_flavors(self):
        print("Сорта мороженого: ", end="")
        print(*self.flavors, sep=", ")


    def add_flavor(self, flavor):
        self.flavors.append(flavor)

    def remove_flavor(self, flavor):
        if flavor in self.flavors:
            self.flavors.remove(flavor)

    def check_flavor(self, flavor):
        if flavor in self.flavors:
            print(f"{flavor} есть в наличии")
        else:
            print(f"{flavor} нет в наличии")

    def add_stick_ice(self, flavor):
        self.stick_ice.append(flavor)

    def show_stick_ice(self):
        print("Мороженое на палочке: ", end="")
        print(*self.stick_ice, sep=", ")

    def add_cone_ice(self, flavor):
        self.cone_ice.append(flavor)

    def show_cone_ice(self):
        print("В рожке: ", end="")
        print(*self.cone_ice, sep=", ")
        
# print("\n", 6*"-", "\n")
# 11.1 и 11.2
ice_cafe = IceCreamStand(
    "КОТОМОРОЖЕННОЕ",
    "Десерты",
    ["ванильное", "шоколадное", "клубничное"],
    "Большая морская, 18",
    "10:00 - 20:00"
)

ice_cafe.show_flavors()

print("Локация:", ice_cafe.location)
print("Время работы:", ice_cafe.work_hours)

ice_cafe.add_flavor("фисташковое")
ice_cafe.remove_flavor("ванильное")
ice_cafe.show_flavors()

ice_cafe.check_flavor("шоколадное")
ice_cafe.check_flavor("банановое")

ice_cafe.add_stick_ice("фруктовый лед")
ice_cafe.add_cone_ice("карамельное")
ice_cafe.add_cone_ice("банановое")

ice_cafe.show_stick_ice()
ice_cafe.show_cone_ice()

