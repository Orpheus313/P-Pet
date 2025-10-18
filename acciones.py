from sprite import Sprite

acciones = ["accion_comer", "accion_limpiar","accion_medicina", "accion_mimos", "accion_jugar",
           "accion_tienda","accion_caramelo","accion_estatus", "accion_guardar"]

class Acciones:

    icono = None
    index = 0   

    def __init__(self):
        self.icono = Sprite("accion_comer", 1, 1)

    def avanzar_index(self):
        self.index += 1

        if self.index >= len(acciones):
            self.index = 0

        self.icono = None
        self.icono = Sprite(acciones[self.index], 1, 1)

    def draw(self, oled):
        self.icono.draw(oled)

    def get_accion(self):
        return acciones[self.index]









