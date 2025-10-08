import ujson
import os
import re

ARCHIVO_DATA = "savedata.json"

datos_predeterminados = {
    "empezado": False,
    "nombre": "Nene",
    "fase": 0,
    "especie": "bebe",
    "felicidad": 50,
    "llenito": 40,
    "disciplina": 0,
    "energia": 60,
    "mimado": 0,
    "atiborrado": 0,
    "enfermo": False,
    "caca": False,
    "caramelos": 0,
    "dinero": 0,
    "sal": False,
    "lego": False,
    "nutella": False,
    "cartas": False,
    "pintura": False,
    "pastilla": False,
    "vater": False,
    "libro": False,
    "reloj": False,
    "relojtriste": False,
    "gorrito": False,
    "sombrero": False,
    "helicopter": False,
    "boina": False,
    "lacito": False,
    "pelito": False,
    "pitupinga": False,
    "diamante": False,
    "sonidos": True,
    "accesorio": "ninguno",
    "tick_evolucion": 0,
    "nenes_registrados": []
}


class DataManager:
    
    _datos = datos_predeterminados
    
    def __init__(self):
        self._datos = datos_predeterminados.copy()
    
    # Funcion de guardar
    def guardar(self):
        self._datos["empezado"] = True
        with open(ARCHIVO_DATA, "w") as f:
            ujson.dump(self._datos, f)

    # Funcion de cargar
    def cargar(self):
        try:
            with open(ARCHIVO_DATA, "r") as f:
                self._datos = ujson.load(f)
        except OSError:
            self._datos = datos_predeterminados.copy()
            self.guardar()
        
    # Obtener y modificar los datos
    def save_estatus(self, estatus):
        for clave in self._datos:
            attr = "_" + clave
            if hasattr(estatus, attr):
                self._datos[clave] = getattr(estatus, attr)

    def save_nene(self, nene):
        for clave in self._datos:
            attr = "_" + clave
            if hasattr(nene, attr):
                self._datos[clave] = getattr(nene, attr)
        self._datos["accesorio"] = nene.accesorio
        registro_array = [list(x) for x in nene.registro]
        self._datos["nenes_registrados"] = registro_array
        
        
    def save_tienda(self, tienda):
        for nombre, info in tienda.get_items().items():
            if nombre in self._datos:
                self._datos[nombre] = info["vendido"]
                
    def load_estatus(self, estatus):
        for clave, valor in self._datos.items():
            attr = "_" + clave
            if hasattr(estatus, attr):
                setattr(estatus, attr, valor)
                
    def load_tienda(self, tienda, inventario):
        for nombre, info in tienda.get_items().items():
            if nombre in self._datos:
                vendido = self._datos[nombre]
                tienda.set_vendido(nombre, self._datos[nombre])
            if nombre in inventario:
                print(nombre)
                print(vendido)
                inventario[nombre] = vendido
                    
    def load_nene(self, nene):
        for clave, valor in self._datos.items():
            attr = "_" + clave
            if hasattr(nene, attr):
                setattr(nene, attr, valor)        
        nene.evol_especie()
        if "accesorio" in self._datos:
            nene.cargar_accesorio(self._datos["accesorio"])
        registro_tuplas = set(tuple(x) for x in self._datos["nenes_registrados"])
        nene.cargar_registro(registro_tuplas)
            
            

    def set(self, clave, valor):
        self._datos[clave] = valor

    def get(self, clave):
        return self._datos.get(clave)
        
    







