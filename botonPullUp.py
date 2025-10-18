from machine import Pin

class Boton():

    presionado = False
    pin = 0
    boton_down = False

    def __init__(self, pin: int):
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)

    @property
    def is_pressed(self)->bool:
        if self.pin.value() == 0 and not self.presionado:
            self.boton_down = True
            self.presionado = True
            return True
        elif self.pin.value() == 1:
            self.boton_down = False
            self.presionado = False
            return False
       
    @property
    def down(self)->bool:
        return not self.pin.value()




            





