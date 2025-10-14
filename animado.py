from sprite import Sprite
from time import sleep, ticks_ms, ticks_diff

class Animado(Sprite):

    _ultimo = ticks_ms()
    _archivo = None
    _frame_actual = 0
    _frames = 0
    _velocidad = 0

    def __init__(self, archivo, x, y, f, v):
        self._frames = f
        self._velocidad = v
        self._archivo = archivo
        super().__init__(self._archivo + str(self._frame_actual), x, y)

    def draw(self, oled):
        ahora = ticks_ms()
        if ticks_diff(ahora, self._ultimo) >= self._velocidad:
            self._frame_actual += 1
            if self._frame_actual >= self._frames:
                self._frame_actual = 0
            self.load_bytemap(self._archivo + str(self._frame_actual))
            self._ultimo = ahora
        super().draw(oled)





