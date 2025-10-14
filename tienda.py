from sprite import Sprite

items = {    
    "caramelo": {"precio": 2, "img": "item_caramelo", "vendido": False, "categoria": "otro", "apartado": "articulo", "disponible": True},
    "sal": {"precio": 9, "img": "item_sal", "vendido": False, "m1": "Podra servir", "m2": "para jugar?", "categoria": "otro", "apartado": "articulo", "disponible": True},
    "lego": {"precio": 15, "img": "item_lego", "vendido": False, "m1": "Lo montais", "m2": "felises :D", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "nutella": {"precio": 14, "img": "item_nutella", "vendido": False, "m1": "SIIII!!", "m2": "SU FAVORITA!", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "cartas": {"precio": 16, "img": "item_cartas", "vendido": False, "m1": "Que ganas de", "m2": "jugar a algo!", "categoria": "otro", "apartado": "articulo", "disponible": True},
    "pintura": {"precio": 15, "img": "item_pintura", "vendido": False, "m1": "Pintaremos", "m2": "algo lindo!", "categoria": "otro", "apartado": "articulo", "disponible": True},
    "cacerola": {"precio": 13, "img": "item_cacerola", "vendido": False, "m1": "A cocinar", "m2": "almondingas!", "categoria": "otro", "apartado": "articulo", "disponible": True},
    "pastilla": {"precio": 17, "img": "item_pastilla", "vendido": False, "m1": "Vitaminas pa", "m2": "estar sanito", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "vater": {"precio": 14, "img": "item_vater", "vendido": False, "m1": "A ver si asi", "m2": "ensucia menos", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "libro": {"precio": 15, "img": "item_libro", "vendido": False, "m1": "Ahora sera", "m2": "responsable!", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "reloj": {"precio": 13, "img": "item_reloj", "vendido": False, "m1": "Hm? El tiempo", "m2": "se acelera", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "relojtriste": {"precio": 13, "img": "item_relojtriste", "vendido": False, "m1": "Hm? El tiempo", "m2": "se ralentiza", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "gorrito": {"precio": 7, "img": "item_gorrito", "vendido": False, "m1": "Gorrito!", "m2": "De payasin!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "sombrero": {"precio": 9, "img": "item_sombrero", "vendido": False, "m1": "Que elegante", "m2": "bogavante!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "helicopter": {"precio": 8, "img": "item_helicopter", "vendido": False, "m1": "YIPIEEEEEE", "m2": "EEEEEEEEE", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "boina": {"precio": 6, "img": "item_boina", "vendido": False, "m1": "Ulala!!", "m2": "Sofisticado", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "lacito": {"precio": 5, "img": "item_lacito", "vendido": False, "m1": "Jijiji...", "m2": "Superlindo!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "sombreropaja": {"precio": 3, "img": "item_sombreropaja", "vendido": False, "m1": "Granjero", "m2": "busca mimos!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "chef": {"precio": 7, "img": "item_chef", "vendido": False, "m1": "Sabra hacer", "m2": "brounis?", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "pelito": {"precio": 9, "img": "item_pelito", "vendido": False, "m1": "OOOO!!!", "m2": "Parece bebe!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "cacerolaaccesorio": {"precio": 12, "img": "item_cacerolaaccesorio", "vendido": False, "m1": "Cuidado!! Las", "m2": "almondingas!!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "pitupinga": {"precio": 17, "img": "item_pitupinga", "vendido": False, "m1": "Buenas", "m2": "Pitupinga!", "categoria": "otro", "apartado": "articulo", "disponible": True},
    "diamante": {"precio": 20, "img": "item_diamante", "vendido": False, "m1": "Tan caro?!?", "m2": "Pa que sera?", "categoria": "otro", "apartado": "articulo", "disponible": True}
    }

items_posibles = ["caramelo", "sal", "lego", "nutella", "cartas", "pintura", "cacerola", "pastilla", "vater", "libro", "reloj", "relojtriste", "gorrito", "sombrero",
                  "helicopter", "boina", "lacito", "sombreropaja", "chef", "pelito", "cacerolaaccesorio", "pitupinga", "diamante"]
apartados_posibles = ["articulo", "mejora", "ropa"]

class Tienda:

    dibujo = None
    apartado = "ropa"
    index = 0 

    def __init__(self):
        self.dibujo = Sprite("item_caramelo", 43, 5)
        
    def inicializar(self):
        index = 0
        for it in items:
            items[it]["vendido"] = False
        
    # TODO Desbloquear objetos segun la fase
    def avanzar_index(self):
        self.index += 1

        if self.index >= len(items_posibles):
            self.index = 0
            
        while not items[items_posibles[self.index]]["apartado"] == self.apartado or not items[items_posibles[self.index]]["disponible"]:
            self.index += 1
            if self.index >= len(items_posibles):
                self.index = 0
            
        self.dibujo.cambiar_sprite(items[items_posibles[self.index]]["img"], 43, 5)

    def draw(self, oled):
        self.dibujo.draw(oled)
        
    def set_apartado(self, i):
        self.apartado = apartados_posibles[i]
        self.index = 0
        
        while not (items[items_posibles[self.index]]["apartado"] == self.apartado and items[items_posibles[self.index]]["disponible"]):
            self.index += 1
            if self.index >= len(items_posibles):
                self.index = 0
                break

        self.dibujo.cambiar_sprite(items[items_posibles[self.index]]["img"], 43, 5)

    def get_item(self):
        return items[items_posibles[self.index]]
    
    def get_item_name(self):
        return items_posibles[self.index]
    
    def set_vendido(self, it, b):
        items[it]["vendido"] = b
        
    def get_items(self):
        return items   







