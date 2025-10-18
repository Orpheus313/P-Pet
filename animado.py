from sprite import Sprite
from time import ticks_ms, ticks_diff

class Animado(Sprite):
    def __init__(self, archivo, x, y, f, v, ciclo=False):
        self._archivo = archivo
        self._frames = f
        self._velocidad = v
        self._ciclo = ciclo
        self._frame_actual = 0
        self._ultimo = ticks_ms()
        self._direccion = 1
        super().__init__(self._archivo + str(self._frame_actual), x, y)

    def draw(self, oled):
        ahora = ticks_ms()
        if ticks_diff(ahora, self._ultimo) >= self._velocidad:
            self._frame_actual += self._direccion
            if self._ciclo:
                if self._frame_actual >= self._frames - 1:
                    self._frame_actual = self._frames - 1
                    self._direccion = -1
                elif self._frame_actual <= 0:
                    self._frame_actual = 0
                    self._direccion = 1
            else:
                if self._frame_actual >= self._frames:
                    self._frame_actual = 0
            self.load_bytemap(self._archivo + str(self._frame_actual))
            self._ultimo = ahora
        super().draw(oled)



