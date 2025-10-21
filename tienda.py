from sprite import Sprite

items_def = {    
    "caramelo": {"precio": 2, "img": "item_caramelo", "vendido": False, "categoria": "otro", "apartado": "articulo", "disponible": True},
    "sal": {"precio": 7, "img": "item_sal", "vendido": False, "m1": "Podra servir", "m2": "para jugar?", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "lego": {"precio": 15, "img": "item_lego", "vendido": False, "m1": "Lo montais", "m2": "felises :D", "categoria": "otro", "apartado": "mejora", "disponible": False},
    "nutella": {"precio": 12, "img": "item_nutella", "vendido": False, "m1": "SIIII!!", "m2": "SU FAVORITA!", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "cartas": {"precio": 13, "img": "item_cartas", "vendido": False, "m1": "Que ganas de", "m2": "jugar a algo!", "categoria": "otro", "apartado": "articulo", "disponible": True},
    "pintura": {"precio": 14, "img": "item_pintura", "vendido": False, "m1": "Pintaremos", "m2": "algo lindo!", "categoria": "otro", "apartado": "articulo", "disponible": False},
    "cacerola": {"precio": 15, "img": "item_cacerola", "vendido": False, "m1": "A cocinar", "m2": "almondingas!", "categoria": "otro", "apartado": "articulo", "disponible": False},
    "pastilla": {"precio": 16, "img": "item_pastilla", "vendido": False, "m1": "Vitaminas pa", "m2": "estar sanito", "categoria": "otro", "apartado": "mejora", "disponible": False},
    "vater": {"precio": 12, "img": "item_vater", "vendido": False, "m1": "A ver si asi", "m2": "ensucia menos", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "libro": {"precio": 13, "img": "item_libro", "vendido": False, "m1": "Ahora sera", "m2": "responsable!", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "reloj": {"precio": 11, "img": "item_reloj", "vendido": False, "m1": "Hm? El tiempo", "m2": "se acelera", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "relojtriste": {"precio": 11, "img": "item_relojtriste", "vendido": False, "m1": "Hm? El tiempo", "m2": "se ralentiza", "categoria": "otro", "apartado": "mejora", "disponible": True},
    "gorrito": {"precio": 5, "img": "item_gorrito", "vendido": False, "m1": "Gorrito!", "m2": "De payasin!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "sombrero": {"precio": 7, "img": "item_sombrero", "vendido": False, "m1": "Que elegante", "m2": "bogavante!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "helicopter": {"precio": 6, "img": "item_helicopter", "vendido": False, "m1": "YIPIEEEEEE", "m2": "EEEEEEEEE", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "boina": {"precio": 4, "img": "item_boina", "vendido": False, "m1": "Ulala!!", "m2": "Sofisticado", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "lacito": {"precio": 5, "img": "item_lacito", "vendido": False, "m1": "Jijiji...", "m2": "Superlindo!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "sombreropaja": {"precio": 5, "img": "item_sombreropaja", "vendido": False, "m1": "Granjero", "m2": "busca mimos!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "chef": {"precio": 7, "img": "item_chef", "vendido": False, "m1": "Sabra hacer", "m2": "brounis?", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "pelito": {"precio": 8, "img": "item_pelito", "vendido": False, "m1": "OOOO!!!", "m2": "Parece bebe!", "categoria": "accesorio", "apartado": "ropa", "disponible": True},
    "cacerolaaccesorio": {"precio": 10, "img": "item_cacerolaaccesorio", "vendido": False, "m1": "Cuidado!! Las", "m2": "almondingas!!", "categoria": "accesorio", "apartado": "ropa", "disponible": False},
    "pitupinga": {"precio": 13, "img": "item_pitupinga", "vendido": False, "m1": "Olaaa", "m2": "Pitupinga!", "categoria": "mascota", "apartado": "articulo", "disponible": True},
    "pikmin": {"precio": 15, "img": "item_pikmin", "vendido": False, "m1": "Piiikmin!", "m2": "/Voz de Manu", "categoria": "mascota", "apartado": "articulo", "disponible": False},
    "diamante": {"precio": 20, "img": "item_diamante", "vendido": False, "m1": "Tan caro?!?", "m2": "Pa que sera?", "categoria": "otro", "apartado": "articulo", "disponible": True}
    }

items_posibles = ["caramelo", "sal", "lego", "nutella", "cartas", "pintura", "cacerola", "pastilla", "vater", "libro", "reloj", "relojtriste", "gorrito", "sombrero",
                  "helicopter", "boina", "lacito", "sombreropaja", "chef", "cacerolaaccesorio", "pelito", "pitupinga", "pikmin", "diamante"]

apartados_posibles = ["articulo", "mejora", "ropa"]

logros = {
    "cocina50": (False, 0),
    "cocina70": (False, 0)
    }

# Auxiliar para hacer copias del diccionario lol
def deepcopy_dict(d):
    nd = {}
    for k, v in d.items():
        if isinstance(v, dict):
            nd[k] = deepcopy_dict(v)
        else:
            nd[k] = v
    return nd

class Tienda:
    
    items = None

    dibujo = None
    apartado = "ropa"
    index = 0 

    def __init__(self):
        self.dibujo = Sprite("item_caramelo", 43, 5)
        self.items = deepcopy_dict(items_def)
        
    def inicializar(self):
        self.index = 0
        self.items = deepcopy_dict(items_def)
        for it in self.items:
            self.items[it]["vendido"] = False
        for it in logros:
            logros[it] = (False, 0)
            
    def actualizar_disponibles(self, estatus=None):
        if logros["cocina50"][0]:
            self.items["cacerolaaccesorio"]["disponible"] = True
        if logros["cocina70"][0]:
            self.items["pikmin"]["disponible"] = True
        if estatus:
            if estatus.fase_num > 0:
                self.items["pintura"]["disponible"] = True
                self.items["pastilla"]["disponible"] = True
                self.items["lego"]["disponible"] = True
            if estatus.fase_num > 1:
                self.items["cacerola"]["disponible"] = True
        
    def avanzar_index(self):
        self.index += 1

        if self.index >= len(items_posibles):
            self.index = 0
            
        while not self.items[items_posibles[self.index]]["apartado"] == self.apartado or not self.items[items_posibles[self.index]]["disponible"]:
            self.index += 1
            if self.index >= len(items_posibles):
                self.index = 0
            
        self.dibujo.cambiar_sprite(self.items[items_posibles[self.index]]["img"], 43, 5)

    def draw(self, oled):
        self.dibujo.draw(oled)
        
    def set_apartado(self, i):
        self.apartado = apartados_posibles[i]
        self.index = 0
        
        while not (self.items[items_posibles[self.index]]["apartado"] == self.apartado and self.items[items_posibles[self.index]]["disponible"]):
            self.index += 1
            if self.index >= len(items_posibles):
                self.index = 0
                break

        self.dibujo.cambiar_sprite(self.items[items_posibles[self.index]]["img"], 43, 5)

    def get_item(self):
        return self.items[items_posibles[self.index]]
    
    def get_item_name(self):
        return items_posibles[self.index]
    
    def set_vendido(self, it, b):
        self.items[it]["vendido"] = b

    def ganar_logro(self, l, heredar=False):
        if not heredar:
            logros[l] = (True, 1)
        else:
            logros[l] = (True, 0)
        self.actualizar_disponibles()

    def get_items(self):
        return self.items
    
    def get_logro(self, l):
        return logros[l]
    
    def get_logros(self):
        return logros
    
    def heredar_logros(self, logros_nuevos):
        for name, info in logros_nuevos.items():
            if info[1] == 1:
                logros[name] = (True, 0)
            elif info[1] == 0:
                logros[name] = (False, 0)
                
    
        











