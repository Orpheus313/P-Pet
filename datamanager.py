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
    "tienda_items_vendidos": [],
    "logros_desbloqueados": [],
    "sonidos": True,
    "accesorio": "ninguno",
    "tick_evolucion": 0,
    "tick_carta": 0,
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
        self._datos["tienda_items_vendidos"] = []  
        self._datos["logros_desbloqueados"] = []   
        for nombre, info in tienda.get_items().items():
            if info["vendido"]:
                self._datos["tienda_items_vendidos"].append(nombre)
        for nombre, info in tienda.get_logros().items():
            if info[0]:
                self._datos["logros_desbloqueados"].append((nombre, info[1]))
                
    def load_estatus(self, estatus):
        for clave, valor in self._datos.items():
            attr = "_" + clave
            if hasattr(estatus, attr):
                setattr(estatus, attr, valor)
                
    def load_tienda(self, tienda, inventario, mascotas):
        for nombre, info in tienda.get_items().items():
            if nombre in self._datos["tienda_items_vendidos"]:
                tienda.set_vendido(nombre, True)
                if nombre in inventario:
                    print(nombre)
                    inventario[nombre] = True
                if tienda.get_items()[nombre]["categoria"] == "mascota":
                    mascotas.append(nombre)
        for item in self._datos["logros_desbloqueados"]:
            nombre, her = item
            if her == 1:
                tienda.ganar_logro(nombre)
            else:
                tienda.ganar_logro(nombre, heredar=True)
            
            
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
        
    













