with open("en-ru.txt", encoding="utf-8") as f:
    lines = f.readlines()

ru_en = {}

for line in lines:
    line = line.strip()
        
    if " - " in line:
        parts = line.split(" - ")
    else:
        parts = line.split(" – ")
        
    english = parts[0]
    russian = parts[1]
    
    russian = russian.split(", ")
    print(russian)
    # print(english)

    for word in russian:
        if word not in ru_en:
            ru_en[word] = english
        else:
            ru_en[word] = ru_en[word] + ", " + english

sorted_words = sorted(ru_en)
print(ru_en)

with open("ru-en.txt", "w", encoding="utf-8") as fa:
    for word in sorted_words:
        fa.write(f"{word} - {ru_en[word]}\n")
