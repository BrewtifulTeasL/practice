import json
import os
import time
import random

import requests
import tkinter as tk
import threading
from peewee import Model, SqliteDatabase, IntegerField

key = os.getenv("OPENROUTER_API_KEY", "")

headers = {
    "Authorization": f"Bearer {key}",
    "Content-Type": "application/json",
}

db = SqliteDatabase("stats.db")

class Statistika(Model):
    right_count = IntegerField(default=0)
    wrong_count = IntegerField(default=0)

    class Meta:
        database = db

db.connect()
db.create_tables([Statistika])
statistics, created = Statistika.get_or_create(id=1)

def toResponse(payload):
    if not key:
        raise RuntimeError("Установите OPENROUTER_API_KEY для запуска игры.")

    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=60,
    )
    return response

def howWait(response, number_attempt):
    retry_after = response.headers.get("Retry-After")

    if retry_after and retry_after.isdigit():
        wait_seconds = int(retry_after)
    else:
        wait_seconds = number_attempt * 5

    return wait_seconds

def send_chat(payload, attempts=3):
    for number_attempt in range(1, attempts + 1):
        response = toResponse(payload)

        print(f"статус: {response.status_code} (попытка {number_attempt}/{attempts})")
        response_data = response.json()

        if response.ok:
            return response_data

        print(json.dumps(response_data, ensure_ascii=False, indent=2))

        if response.status_code != 429:
            return None

        if number_attempt == attempts:
            return None

        wait_seconds = howWait(response, number_attempt)

        print(f"Лимит запросов.\n{wait_seconds} сек. для повтора..")
        time.sleep(wait_seconds)

    return None

payload = {
    "model": "nvidia/nemotron-3-super-120b-a12b:free",
    "messages": [
        {
          "role": "system",
          "content":"""
"Ты ведущий игры. Генерируй ОДНО утверждение — 
либо реальный малоизвестный факт, либо 
правдоподобную ложь. Не говори что именно. 
Отвечай строго в JSON: 
{statement, is_true, explanation}"
                    """
        },
        {
            "role": "user",
            "content": "Начинай!",
        }
    ],
    "reasoning": {"enabled": False},
}

response_data = send_chat(payload)
if response_data is None:
    raise SystemExit("limit")

# print(json.dumps(response_data, ensure_ascii=False, indent=2))
assistant_message = response_data["choices"][0]["message"]
print(assistant_message["content"])
first_vopros = json.loads(assistant_message["content"])



# главное окно
root = tk.Tk()
root.title("Игрунькать")
root.geometry("600x600")
root.configure(bg = "#2b2b2b")  # bg
gotov_vopros = first_vopros #готовый след вопрос
correct_otvet = None
obyasnenie = ""
time_left = 0
timer_id = None
otvet_dan = False

label = tk.Label(root, text = "Выбери правильный ответ", font=("Arial", 16), bg="#2b2b2b", fg="white")
label.pack(pady=40)

label_stats = tk.Label(root, text = "", font=("Arial", 12), bg="#2b2b2b", fg="white")
label_stats.pack(pady=5)

def refresh_statistics():
    label_stats.config(text=f"Правильно: {statistics.right_count} Ошибки: {statistics.wrong_count}")

def save_result(is_right):
    if is_right:
        statistics.right_count = statistics.right_count + 1
    else:
        statistics.wrong_count = statistics.wrong_count + 1

    statistics.save()
    refresh_statistics()

def stop_timer():
    global timer_id

    if timer_id is not None:
        root.after_cancel(timer_id)
        timer_id = None

def start_bonus():
    global time_left

    time_left = 5
    bonus_timer()

def bonus_timer():
    global time_left, timer_id

    if otvet_dan:
        return

    if time_left <= 0:
        no_time()
        return

    label_bonus.config(text=f"Бонус! Быстро ответь: {time_left}")
    time_left = time_left - 1
    timer_id = root.after(1000, bonus_timer)

def no_time():
    global otvet_dan, timer_id

    if otvet_dan:
        return

    otvet_dan = True
    timer_id = None
    save_result(False)
    label_bonus.config(text="Не успел!")
    label_expl.config(text=f"Неверно!\n{obyasnenie}")
    btn_true.config(state="disabled")
    btn_false.config(state="disabled")
    btn_next.pack(pady=10)

def loading_vopros(): #в фоне грузит вопрос и сохры
    global gotov_vopros

    response_data = send_chat(payload)
    content = response_data["choices"][0]["message"]["content"]
    data = json.loads(content)
    gotov_vopros = data  # сохр

def see_vopros(data):
    global gotov_vopros, correct_otvet, obyasnenie, otvet_dan

    correct_otvet = data["is_true"]
    obyasnenie = data["explanation"]
    label.config(text=data["statement"])
    btn_true.config(state="normal")
    btn_false.config(state="normal")
    gotov_vopros = None
    otvet_dan = False
    label_bonus.config(text="")

    if random.randint(1, 4) == 1:
        start_bonus()

    # сразу грузим след. вопрос в фон
    threading.Thread(target=loading_vopros, daemon=True).start()

def waitQuestion():
    if gotov_vopros is not None:
        see_vopros(gotov_vopros)
    else:
        root.after(200, waitQuestion)  # чек каждые 200мс

def next_question():
    global otvet_dan

    stop_timer()
    otvet_dan = False
    btn_next.pack_forget()
    label_expl.config(text="")
    label_bonus.config(text="")

    if gotov_vopros is not None:
        # если вопрос готов показываем
        see_vopros(gotov_vopros)
    else:
        # пока грузится идет загрузка
        label.config(text="Загрузка...")
        btn_true.config(state="disabled")
        btn_false.config(state="disabled")
        threading.Thread(target=loading_vopros, daemon=True).start()

        root.after(200, waitQuestion)

def check_answer(user_choice):
    global otvet_dan

    if otvet_dan:
        return

    otvet_dan = True
    stop_timer()
    label_bonus.config(text="")

    correct = user_choice == correct_otvet

    if correct:
        result = "Верно!"
    else:
        result = "Неверно!"

    save_result(correct)
    label_expl.config(text=f"{result}\n{obyasnenie}")
    btn_true.config(state="disabled")
    btn_false.config(state="disabled")
    btn_next.pack(pady=10)

def answer_true():
    check_answer(True)

def answer_false():
    check_answer(False)

#вопрос от ии
label = tk.Label(root, text = "Загрузка вопроса...", font=("Arial", 16),
                wraplength=500, justify="center", bg="#2b2b2b", fg="white")
label.pack(pady=40)

label_bonus = tk.Label(root, text = "", font=("Arial", 12), bg="#2b2b2b", fg="white")
label_bonus.pack(pady=5)

#кнопки
btn_frame = tk.Frame(root, bg="#2b2b2b")
btn_frame.pack(pady=20)

btn_true = tk.Button(btn_frame, text = "Правда", font=("Arial", 14), bg="#4caf7d", fg="#0a3320", width=12,
                    highlightbackground="#2b2b2b", command=answer_true)
btn_true.pack(side="left", padx=40, pady=20)

btn_false = tk.Button(btn_frame, text = "Ложь", font=("Arial", 14), bg="#e05c5c", fg="#3a0a0a",
                    width=12, highlightbackground="#2b2b2b", command=answer_false)
btn_false.pack(side="left", padx=40, pady=20)

#обьясн.
label_expl = tk.Label(root, text = "", font=("Arial", 12, "italic"),
                    wraplength=500, justify="center", bg="#2b2b2b", fg="white")
label_expl.pack(pady=10)

btn_next = tk.Button(root, text = "Следующий вопрос", font=("Arial", 12),
                    highlightbackground="#2b2b2b", command=next_question)
#ток после ответа

refresh_statistics()
next_question()
root.mainloop()
