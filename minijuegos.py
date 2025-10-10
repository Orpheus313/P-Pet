from sprite import Sprite

minijuegos = {    
    "CCM": {"disponible": True, "img": "ccm", "nombre": "C.C.M"},
    "cartas": {"disponible": False, "img": "item_cartas", "nombre": "Cartas"},
    "pintura": {"disponible": True, "img": "item_pintura", "nombre": "Pintar"}
    }

minijuegos_posibles = ["CCM", "cartas", "pintura"]

class Minijuegos:

    dibujo = None
    index = 0   

    def __init__(self):
        self.dibujo = Sprite("ccm", 15, 5)
        
    def inicializar(self):
        self.index = 0
        for it in minijuegos:
            minijuegos[it]["disponible"] = False
        minijuegos["CCM"]["disponible"] = True
        

    def avanzar_index(self):
        self.index += 1
        if self.index >= len(minijuegos_posibles):
            self.index = 0

        while not minijuegos[minijuegos_posibles[self.index]]["disponible"]:
            self.index += 1
            if self.index >= len(minijuegos_posibles):
                self.index = 0

        self.dibujo.cambiar_sprite(minijuegos[minijuegos_posibles[self.index]]["img"], 15, 5)

    def draw(self, oled):
        self.dibujo.draw(oled)

    def get_minijuego(self):
        return minijuegos[minijuegos_posibles[self.index]]
    
    def get_minijuego_name(self):
        return minijuegos[minijuegos_posibles[self.index]]["nombre"]
    
    def set_disponible(self, it, b):
        minijuegos[it]["disponible"] = b
        
    def get_minijuegos(self):
        return minijuegos     








