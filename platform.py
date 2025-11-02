from settings import PLATFORM_COLOR

class Platform:
    def __init__(self, canvas, x1, y1, x2, y2):
        self.canvas = canvas
        self.id = self.canvas.create_rectangle(x1, y1, x2, y2, fill=PLATFORM_COLOR)
        self.counted = False
    
    def move(self, dx, dy):
        self.canvas.move(self.id, dx, dy)
    
    def get_coords(self):
        return self.canvas.coords(self.id)
    
    def delete(self):
        self.canvas.delete(self.id)
