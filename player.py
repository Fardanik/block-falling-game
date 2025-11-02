from settings import PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_COLOR
from settings import PLAYER_SPEED, GRAVITY, MAX_FALL_SPEED

# player.py

from tkinter import PhotoImage, messagebox

class Player:
    def __init__(self, canvas, x, y):
        self.canvas = canvas

        # Загрузка изображения игрока
        try:
            self.image = PhotoImage(file='player.png')
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить изображение игрока: {e}")
            self.image = None

        if self.image:
            # Отображение игрока как изображения
            self.id = self.canvas.create_image(x, y, anchor='nw', image=self.image)
            self.width = self.image.width()
            self.height = self.image.height()
        else:
            # Если изображение не загружено, создаем прямоугольник по умолчанию
            self.id = self.canvas.create_rectangle(x, y, x + 40, y + 40, fill='blue')
            self.width = 40
            self.height = 40

        self.velocity_x = 0
        self.velocity_y = 0
        self.on_platform = False

    def move_horizontal(self, direction):
        self.velocity_x = direction * PLAYER_SPEED
        self.canvas.move(self.id, self.velocity_x, 0)

    def move_vertical(self):
        self.canvas.move(self.id, 0, self.velocity_y)

    def apply_gravity(self):
        if not self.on_platform:
            self.velocity_y += GRAVITY
            if self.velocity_y > MAX_FALL_SPEED:
                self.velocity_y = MAX_FALL_SPEED
        else:
            self.velocity_y = 0

    def move_with_platform(self, platform_speed):
        self.canvas.move(self.id, 0, -platform_speed)

    def get_coords(self):
        coords = self.canvas.coords(self.id)
        # Для изображений coords возвращает [x, y]
        # Добавляем ширину и высоту, чтобы получить [x1, y1, x2, y2]
        if self.image:
            x1, y1 = coords
            x2 = x1 + self.width
            y2 = y1 + self.height
            return [x1, y1, x2, y2]
        else:
            # Для прямоугольников coords уже возвращает [x1, y1, x2, y2]
            return coords
