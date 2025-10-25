from sprite import Sprite
from animado import Animado
from sonido import Sonido
from time import sleep, ticks_ms
from estatus import Estatus
import urandom
import re

urandom.seed(ticks_ms() ^ urandom.getrandbits(16))

class Nene(Sprite):

    _nombre = None
    _archivo = None
    _accesorio = None
    _sonido = None
    _registro_nenes = None
    _especie = "bebe"
    
    _vater = False
    _reloj_ac = False
    _relojtriste_ac = False
    _diamante = False
    
    _comportamiento = {
        
        "ev_llenito": {"min": 120000, "max": 190000},
        "ev_felicidad": {"min": 190000, "max": 280000},
        "ev_energia": {"min": 150000, "max": 190000},
        "ev_caca": {"min": 400000, "max": 600000},
        "ev_atencion": {"min": 800000, "max": 900000},
        "ev_mimos": {"min": 600000, "max": 900000},
        "ev_carta": {"min": 2250000, "max": 3875000},
        "ev_evolucion": {"min": 48000000, "max": 54000000}
        
        }

    def __init__(self, archivo, x, y, sonido):
        super().__init__(archivo + str(0), x, y)
        self.escoger_nombre()
        self._archivo = archivo
        self._registro_nenes = set()
        self._sonido = sonido
        
    def inicializar(self):
        self.escoger_nombre()
        self.evol_bebe()
        self._vater = False
        self._reloj_ac = False
        self._relojtriste_ac = False
        self._diamante = False
        self._accesorio = None

    def escoger_nombre(self):
        nombres_posibles = ["Patata", "Ciruela", "Manu", "Nerea", "Sergio", "Pichulin", "Lechuga", "Tommi",
                            "Bola", "Vega", "Caca", "Tomate", "Bebito", "Nene", "Nanana", "Sombra", "Rosa",
                            "Yukari", "Kuromi", "Siderea", "Nada", "Esnupi", "Ma!", "Aga!", "Dolores", "Mondongo",
                            "Sara", "Cosita", "Tomoko", "Pipa", "Koro", "Mona", "Hitler", "Pedo", "Fresa", "Pis",
                            "Laura", "Pedo", "Chowder", "Teamo", "Pingu", "Pinga", "Borbasor", "Flor", "Nube",
                            "Chispas", "XD", "Miau", "Papoi", "Pepote", "Crimi", "Luz", "Angel", "Curell",
                            "Lolo", "Pinche", "Chuche", "Yotoko", "Escalope", "Poio", "Elena", "Emi", "Ari", "Lana",
                            "Fares", "Chorra", "FAL", "Lucas", "Luigi","Bayoneta", "Tetita", "Chuche", "Totoro",
                            "Regaliz", "Pipo", "Bongo", "Binga"]
        if self._registro_nenes is None:
            self._registro_nenes = set()
        disponibles = [n for n in nombres_posibles if all(n != usado[0] for usado in self._registro_nenes)]
        if not disponibles:
            self._nombre = nombres_posibles[urandom.randint(0, len(nombres_posibles) - 1)]
            
        self._nombre = disponibles[urandom.randint(0, len(disponibles)-1)]
        
    def registrar_nene(self, abandono=False):
        if not abandono:
            self._registro_nenes.add((self._nombre, self._especie, self.accesorio))
        else:
            self._registro_nenes.add((self._nombre, self._especie, "abandono"))
            
    def hay_registrados(self):
        if not self._registro_nenes:
            return False
        else:
            return any(t[2] != "abandono" for t in self._registro_nenes)
    
    # Funciones de Sprite
    def draw(self, oled):
        super().draw(oled)
        if not self._accesorio == None:
            self._accesorio.draw(oled)
        
    def mover_x(self, px):
        if not self._accesorio == None:
            self._accesorio.mover_x(px)
        super().mover_x(px)
    
    def mover_y(self, px):
        if not self._accesorio == None:
            self._accesorio.mover_y(px)
        super().mover_y(px)
    
    # Animaciones
    def feliz(self):
        self.load_bytemap(self._archivo + str(1))
        
    def serio(self):
        self.load_bytemap(self._archivo + str(0))
    
    def animacion_feliz(self, oled):
        self._sonido.play_feliz()
        self.load_bytemap(self._archivo + str(1))
        self.draw(oled)
        oled.show()
        sleep(0.3)
        self.load_bytemap(self._archivo + str(0))
        self.draw(oled)
        oled.show()
        sleep(0.3)
        self.load_bytemap(self._archivo + str(1))
        self.draw(oled)
        oled.show()
        sleep(0.3)
        self.load_bytemap(self._archivo + str(0))
        sleep(0.3)
        
    def animacion_corazoncitos(self, oled):
        sprt_corazoncitos = Sprite("corazoncitos", self.posX + self.ancho, self.posY - 14)
        self._sonido.play_feliz()
        self.load_bytemap(self._archivo + str(1))
        sprt_corazoncitos.draw(oled)
        self.draw(oled)
        oled.show()
        sleep(0.3)
        self.load_bytemap(self._archivo + str(0))
        self.draw(oled)
        oled.fill_rect(self.posX + self.ancho, self.posY - 14, 14, 14, 0)
        oled.show()
        sleep(0.3)
        self.load_bytemap(self._archivo + str(1))
        sprt_corazoncitos.draw(oled)
        self.draw(oled)
        oled.show()
        sleep(0.3)
        oled.fill_rect(self.posX + self.ancho, self.posY - 14, 14, 14, 0)
        self.load_bytemap(self._archivo + str(0))
        sleep(0.3)

    def animacion_triste(self, oled):
        self._sonido.play_triste()
        self.load_bytemap(self._archivo + str(2))
        self.draw(oled)
        oled.show()
        sleep(0.3)
        self.load_bytemap(self._archivo + str(0))
        self.draw(oled)
        oled.show()
        sleep(0.3)
        self.load_bytemap(self._archivo + str(2))
        self.draw(oled)
        oled.show()
        sleep(0.3)
        self.load_bytemap(self._archivo + str(0))
        sleep(0.3)
        
    # Accesorio
    def ajustar_accesorio(self):
        if not self._accesorio == None:
            if self._especie == "bebe":
                self._accesorio.mover_a(self.posX + 6, self.posY - 6)
            elif self._especie == "nene_p":
                self._accesorio.mover_a(self.posX + 9, self.posY - 6)
            elif self._especie == "nene_m":
                self._accesorio.mover_a(self.posX + 9, self.posY - 10)
            elif self._especie == "poenico":
                self._accesorio.mover_a(self.posX + 13, self.posY - 1)
            elif self._especie == "perliano":
                self._accesorio.mover_a(self.posX + 13, self.posY)
            elif self._especie == "lilithiano":
                self._accesorio.mover_a(self.posX + 8, self.posY - 6)
            elif self._especie == "miqiano":
                self._accesorio.mover_a(self.posX + 8, self.posY - 1)
            elif self._especie == "qimienico":
                self._accesorio.mover_a(self.posX + 9, self.posY - 4)
            elif self._especie == "tommi":
                self._accesorio.mover_a(self.posX + 0, self.posY - 9)
    
    def poner_accesorio(self, accesorio):
        if accesorio == "ninguno":
            return
        if accesorio == "acc_helicopter":
            self._accesorio = Animado(accesorio, 0, 0, 4, 75)
        elif accesorio == "acc_cacerolaaccesorio":
            self._accesorio = Animado(accesorio, 0, 0, 2, 250)
        else:
            self._accesorio = Sprite(accesorio, 0, 0)
        self.ajustar_accesorio()
        
    def quitar_accesorio(self):
        self._accesorio = None
        
    
        
    # Evolucion
    def evolucionar(self, estatus):
        # Si es bebe evoluciona en Nene, P o en M
        if estatus.fase == "Bebe":
            # Si lo has atiborrado muchismo -> 100% M 0% P
            if estatus.atiborrado > 25:
                self.evol_nene_m()
            # Si lo has atiborrado mucho -> 85% M 15% P
            elif estatus.atiborrado > 18:
                if urandom.randint(0, 100) < 85:
                    self.evol_nene_m()
                else:
                    self.evol_nene_p()
            # Si lo has atiborrado bastante -> 60% M 40% P
            elif estatus.atiborrado > 13:
                if urandom.randint(0, 100) < 60:
                    self.evol_nene_m()
                else:
                    self.evol_nene_p()
            # Si lo has atiborrado poco -> 15% M 85% P
            elif estatus.atiborrado > 5:
                if urandom.randint(0, 100) < 15:
                    self.evol_nene_m()
                else:
                    self.evol_nene_p()
            # Si no lo has atiborrado -> 0% M 100% P
            else:
                self.evol_nene_p()
        # Si es nene evoluciona en 6 distintos dependiendo del tipo
        elif estatus.fase == "Nene":
            # Si es P, en Poenico, Perliano o Lilithiano
            if self._especie == "nene_p":
                # Si la disciplina esta entre 40 y 60, tienes >= 20 de dinero y has comprado el diamante, -> Lilithiano
                if estatus.disciplina >= 40 and estatus.disciplina <= 60 and estatus.dinero >= 20 and self._diamante:
                    self.evol_lilithiano()
                # Si disciplina < 30 -> 95% Perliano 5% Poenico
                elif estatus.disciplina < 30:
                    if urandom.randint(0, 100) < 95:
                        self.evol_perliano()
                    else:
                        self.evol_poenico()
                # Si disciplina entre 30 y 60 -> 75% Perliano 25% Poenico
                elif estatus.disciplina < 60:
                    if urandom.randint(0, 100) < 65:
                        self.evol_perliano()
                    else:
                        self.evol_poenico()
                # Si disciplina entre 60 y 80 -> 20% Perliano 80% Poenico
                elif estatus.disciplina < 80:
                    if urandom.randint(0, 100) < 20:
                        self.evol_perliano()
                    else:
                        self.evol_poenico()
                # Si disciplina >= 80 -> 5% Perliano 95% Poenico
                elif estatus.disciplina >= 80:
                    if urandom.randint(0, 100) < 5:
                        self.evol_perliano()
                    else:
                        self.evol_poenico()
                        
            # Si es P, en Miqiano, Qimienico o Tommi
            else:
                # Si la disciplina esta entre 40 y 60, tienes >= 35 de atiborrado y le has dado >= 17 caramelos -> Tommi
                if estatus.disciplina >= 40 and estatus.disciplina <= 60 and estatus.atiborrado >= 35 and estatus.mimado >= 17:
                    self.evol_tommi()
                # Si disciplina < 30 -> 95% Qimienico 5% Miqiano
                elif estatus.disciplina < 30:
                    if urandom.randint(0, 100) < 95:
                        self.evol_qimienico()
                    else:
                        self.evol_miqiano()
                # Si disciplina entre 30 y 60 -> 75% Qimienico 25% Miqiano
                elif estatus.disciplina < 60:
                    if urandom.randint(0, 100) < 75:
                        self.evol_qimienico()
                    else:
                        self.evol_miqiano()
                # Si disciplina entre 60 y 80 -> 20% Qimienico 80% Miqiano
                elif estatus.disciplina < 80:
                    if urandom.randint(0, 100) < 20:
                        self.evol_qimienico()
                    else:
                        self.evol_miqiano()
                # Si disciplina >= 80 -> 5% Qimienico 95% Miqiano
                elif estatus.disciplina >= 80:
                    if urandom.randint(0, 100) < 5:
                        self.evol_qimienico()
                    else:
                        self.evol_miqiano()
                
                
        estatus.siguiente_fase()
        if not self._accesorio == None:
            self.ajustar_accesorio()
            
    def evol_especie(self):
        if self._especie == "bebe":
            self.evol_bebe()
        elif self._especie == "nene_m":
            self.evol_nene_m()
        elif self._especie == "nene_p":
            self.evol_nene_p()
        elif self._especie == "poenico":
            self.evol_poenico()
        elif self._especie == "perliano":
            self.evol_perliano()
        elif self._especie == "miqiano":
            self.evol_miqiano()
        elif self._especie == "qimienico":
            self.evol_qimienico()
        elif self._especie == "lilithiano":
            self.evol_lilithiano()
        elif self._especie == "tommi":
            self.evol_tommi()
                
    def evol_bebe(self):
        self._especie = "bebe"
        self._archivo = "bebe"
        self.cambiar_sprite(self._archivo + str(0), self.posX, 44)
        self._comportamiento = {
            "ev_llenito": {"min": 50000, "max": 110500},     
            "ev_felicidad": {"min": 70000, "max": 140000},   
            "ev_energia": {"min": 70000, "max": 102000},      
            "ev_caca": {"min": 150000, "max": 230000},
            "ev_atencion": {"min": 240000, "max": 320000},
            "ev_mimos": {"min": 240000, "max": 320000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 6500000, "max": 7000000}
        }

    def evol_nene_m(self):
        self._especie = "nene_m"
        self._archivo = "nene_m"
        self.cambiar_sprite(self._archivo + str(0), self.posX, 41)
        self._comportamiento = {
            "ev_llenito": {"min": 45000, "max": 76500},      
            "ev_felicidad": {"min": 60000, "max": 87500},    
            "ev_energia": {"min": 58000, "max": 93500},      
            "ev_caca": {"min": 75000, "max": 120000},
            "ev_atencion": {"min": 160000, "max": 210000},
            "ev_mimos": {"min": 160000, "max": 210000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 7000000, "max": 7600000}
        }

    def evol_nene_p(self):
        self._especie = "nene_p"
        self._archivo = "nene_p"
        self.cambiar_sprite(self._archivo + str(0), self.posX, 41)
        self._comportamiento = {
            "ev_llenito": {"min": 65000, "max": 102000},     
            "ev_felicidad": {"min": 68000, "max": 105000},   
            "ev_energia": {"min": 70000, "max": 102000},     
            "ev_caca": {"min": 150000, "max": 230000},
            "ev_atencion": {"min": 240000, "max": 320000},
            "ev_mimos": {"min": 240000, "max": 320000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 7000000, "max": 7600000}
        }

    def evol_poenico(self):
        self._especie = "poenico"
        self._archivo = "poenico"
        self.cambiar_sprite(self._archivo + str(0), self.posX - 7, 26)
        self._comportamiento = {
            "ev_llenito": {"min": 90000, "max": 144500},    
            "ev_felicidad": {"min": 70000, "max": 126000},   
            "ev_energia": {"min": 75000, "max": 127500},     
            "ev_caca": {"min": 160000, "max": 240000},
            "ev_atencion": {"min": 320000, "max": 400000},
            "ev_mimos": {"min": 320000, "max": 400000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 6500000, "max": 7000000}
        }

    def evol_perliano(self):
        self._especie = "perliano"
        self._archivo = "perliano"
        self.cambiar_sprite(self._archivo + str(0), self.posX - 7, 26)
        self._comportamiento = {
            "ev_llenito": {"min": 90000, "max": 144500},    
            "ev_felicidad": {"min": 45000, "max": 77000},    
            "ev_energia": {"min": 75000, "max": 127500},     
            "ev_caca": {"min": 150000, "max": 220000},
            "ev_atencion": {"min": 160000, "max": 230000},
            "ev_mimos": {"min": 160000, "max": 230000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 6500000, "max": 7000000}
        }

    def evol_miqiano(self):
        self._especie = "miqiano"
        self._archivo = "miqiano"
        self.cambiar_sprite(self._archivo + str(0), self.posX, 24)
        self._comportamiento = {
            "ev_llenito": {"min": 40000, "max": 72250},      
            "ev_felicidad": {"min": 60000, "max": 91000},    
            "ev_energia": {"min": 60000, "max": 102000},     
            "ev_caca": {"min": 120000, "max": 170000},
            "ev_atencion": {"min": 220000, "max": 300000},
            "ev_mimos": {"min": 180000, "max": 230000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 6500000, "max": 7000000}
        }

    def evol_qimienico(self):
        self._especie = "qimienico"
        self._archivo = "qimienico"
        self.cambiar_sprite(self._archivo + str(0), self.posX, 26)
        self._comportamiento = {
            "ev_llenito": {"min": 45000, "max": 80750},      
            "ev_felicidad": {"min": 35000, "max": 63000},    
            "ev_energia": {"min": 70000, "max": 110500},     
            "ev_caca": {"min": 130000, "max": 260000},
            "ev_atencion": {"min": 200000, "max": 300000},
            "ev_mimos": {"min": 200000, "max": 300000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 6500000, "max": 7000000}
        }

    def evol_lilithiano(self):
        self._especie = "lilithiano"
        self._archivo = "lilithiano"
        self.cambiar_sprite(self._archivo + str(0), self.posX, 24)
        self._comportamiento = {
            "ev_llenito": {"min": 85000, "max": 127500},    
            "ev_felicidad": {"min": 60000, "max": 91000},    
            "ev_energia": {"min": 85000, "max": 127500},    
            "ev_caca": {"min": 160000, "max": 240000},
            "ev_atencion": {"min": 200000, "max": 300000},
            "ev_mimos": {"min": 200000, "max": 300000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 6500000, "max": 7000000}
        }

    def evol_tommi(self):
        self._especie = "tommi"
        self._archivo = "tommi"
        self.cambiar_sprite(self._archivo + str(0), self.posX, 44)
        self._comportamiento = {
            "ev_llenito": {"min": 34000, "max": 63750},      
            "ev_felicidad": {"min": 60000, "max": 91000},    
            "ev_energia": {"min": 85000, "max": 127500},    
            "ev_caca": {"min": 130000, "max": 200000},
            "ev_atencion": {"min": 250000, "max": 320000},
            "ev_mimos": {"min": 250000, "max": 320000},
            "ev_carta": {"min": 8250000, "max": 9875000},
            "ev_evolucion": {"min": 6500000, "max": 7000000}
        }


    # Getters para el comportamiento
    def get_min(self, evento):
        multiplicador = 1
        if self._reloj_ac:
            multiplicador = 0.3
        if self._relojtriste_ac:
            multiplicador = 1.5
        if evento == "ev_evolucion":
            multiplicador = 0.8
        if self._vater and evento == "ev_caca":
            return int(self._comportamiento[evento]["min"]*1.8*multiplicador)
        else:
            return int(self._comportamiento[evento]["min"]*multiplicador)
    
    def get_max(self, evento):
        multiplicador = 1
        if self._reloj_ac:
            multiplicador = 0.3
        if self._relojtriste_ac:
            multiplicador = 1.5
        if evento == "ev_evolucion":
            multiplicador = 0.8
        if self._vater and evento == "ev_caca":
            return int(self._comportamiento[evento]["max"]*1.8*multiplicador)
        else:
            return int(self._comportamiento[evento]["max"]*multiplicador)
    
    # Editores del comportamiento
    def activar_vater(self):
        self._vater = True
        
    def activar_reloj(self):
        self._reloj_ac = True
        
    def activar_relojtriste(self):
        self._relojtriste_ac = True
        
    def activar_diamante(self):
        self._diamante = True
        
    def set_vater(self, b):
        self._vater = False
        
    def set_reloj(self, b):
        self._reloj_ac = False
        
    def set_diamante(self, b):
        self._diamante = False
        
    def toggle_reloj(self):
        self._reloj_ac = not self._reloj_ac
        
    def toggle_relojtriste(self):
        self._relojtriste_ac = not self._relojtriste_ac

    # Setters y getters
    @property
    def nombre(self):
        return self._nombre
    
    @nombre.setter
    def nombre(self, n):
        self._nombre = str(n)
        
    @property
    def especie(self):
        return self._especie
    
    @property
    def reloj(self):
        return self._reloj_ac
    
    @property
    def relojtriste(self):
        return self._relojtriste_ac
    
    @property
    def accesorio(self):
        if self._accesorio == None:
            return "ninguno"
        else:
            return re.sub(r'\d+$', '', self._accesorio.name)
        
    def get_accesorio_object(self):
        return self._accesorio
    
    @property
    def registro(self):
        return self._registro_nenes
        
    @especie.setter
    def especie(self, n):
        self._especie = str(n)
        
    def cargar_accesorio(self, acc):
        if str(acc) == "ninguno":
            self._accesorio = None
        else:
            self.poner_accesorio(acc)
            
    def cargar_registro(self, registro):
        self._registro_nenes = registro

    









