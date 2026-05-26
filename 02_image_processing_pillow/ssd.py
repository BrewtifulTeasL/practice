from PIL import Image, ImageFilter, ImageDraw
from pathlib import Path
import os

path = "image.png"
img = Image.open(path)
# img.save("image.png")

# 1 задание
img.show()
print("Размер изображения:", img.size, "\nФормат изображения:", img.format, "\nЦветовая модель:", img.mode)

# 2 задание
resize_img = img.resize((img.size[0]//3, img.size[1]//3))
resize_img_goriz = resize_img.transpose(Image.FLIP_LEFT_RIGHT)
resize_img_goriz.save(f"resize_img_goriz.{img.format}")
resize_img_vert = resize_img.transpose(Image.FLIP_TOP_BOTTOM)
resize_img_vert.save(f"resize_img_vertic.{img.format}")

# 3 задание
for i in range(1, 6):
    for j in ["png", "jpg"]:
        path2 = f"{i}.{j}"
        if os.path.exists(path2):
            imga = Image.open(path2)
            new_img_name = Path(path2).stem + "_filter" + Path(path2).suffix
            img2 = imga.filter(ImageFilter.MinFilter(size=5))
            img2 = img2.filter(ImageFilter.MedianFilter(size=5))
            # img2 = img2.filter(ImageFilter.CONTOUR)
            os.makedirs("pack_filter", exist_ok=True)\
            # создаем папку, exist_ok=True - если папка уже есть, пропустить
            img2.save(f"pack_filter/{new_img_name}")
    # print(i)

# 4 задание
img = Image.open(path).convert("RGBA")

txt_layer = Image.new("RGBA", img.size, (255, 255, 255, 0)) # фон, холст

draw = ImageDraw.Draw(txt_layer) # инструмент для рисования

for x in range(5, img.size[0], 25):
    for y in range(2, img.size[1], 15):
        box = draw.textbbox((x, y), "IDK") # 0 - left, 1 - top, 2 - right, 3 - bottom
        if box[2] <= img.size[0] and box[3] <= img.size[1]:
            draw.text((x, y), "IDK", fill=(0, 0, 10, 40))

result = Image.alpha_composite(img, txt_layer)
result.save("water.png")