import asyncio
from g4f.client import AsyncClient
from tkinter import *
from tkinter import messagebox as mb, Toplevel
import threading
import requests
from io import BytesIO
from PIL import Image, ImageTk


async def main(prompt):
    client = AsyncClient()
    try:
        response = await client.images.generate(
            prompt=prompt,
            model="flux",
            response_format="url"
            # Add any other necessary parameters
        )
        return response.data[0].url
    except Exception as e:
        return f"Возникла ошибка: {e}"

def run_async():
    prompt = text.get("1.0", END).strip()
    if not prompt:
        mb.showwarning("Предупреждение", "Введите текст для генерации!")
        return

    def run_async_():#Запускаем асинхронную функцию в отдельном потоке
        async def obertka():
            result = await main(prompt)
            window.after(0, lambda: show_result(result))

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(obertka())

    threading.Thread(target=run_async_, daemon=True).start()


def show_result(url):
    if url.startswith("Ошибка"):
        mb.showerror("Ошибка", url)
        return

    try: #загрузка изображения по URL
        response = requests.get(url)
        response.raise_for_status()

        #Создание картинки с помощью Pillow из текста
        img_data = BytesIO(response.content)
        img = Image.open(img_data)

        #Создание нового окна для отображения изображения
        img_window = Toplevel(window)
        img_window.title("Сгенерированное изображение")

        #Задаем масштаб для корректного отображения изображения
        max_size = (800, 600)
        if img.width > max_size[0] or img.height > max_size[1]:
            img.thumbnail(max_size, Image.LANCZOS)

        #Конвертируем изображение для Tkinter
        img_tk = ImageTk.PhotoImage(img)

        #Создаем метку для вывода изображения
        label = Label(img_window, image=img_tk)
        label.image = img_tk
        label.pack(padx=10, pady=10)

        #кнопка закрытия
        close_btn = Button(img_window, text="Закрыть", command=img_window.destroy)
        close_btn.pack(pady=5)

    except Exception as e:
        mb.showerror("Ошибка", f"Не получилось загрузить изображение: {str(e)}")



window = Tk()
window.title("Генерация картинок")
window.geometry("400x200")

label = Label(window, text="Введите текст для генерации картинки")
label.pack(pady=5)

text = Text(window, wrap=WORD, height=5)
text.pack(pady=5, padx=10, fill=BOTH, expand=True)

button = Button(window, text="Сгенерировать изображение", command=run_async)
button.pack(pady=5)

window.mainloop()

