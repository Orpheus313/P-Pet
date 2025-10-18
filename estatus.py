from time import ticks_ms
import urandom

fases = ["Bebe", "Nene", "Adulto"]

class Estatus:
    
    _led = None
    
    def __init__(self, led_rgb):
        self._led = led_rgb
        self._fase = 0
        self._felicidad = 90
        self._llenito = 50
        self._energia = 50
        self._disciplina = 50
        self._dinero = 200
        self._caramelos = 0
        self._mimado = 40
        self._atiborrado = 40
        self._enfermo = False
        self._caca = False
        self._libro = False
        self._indispuesto = False
        
    def inicializar(self):
        self._fase = 0
        self._felicidad =40
        self._llenito = 50
        self._energia = 70
        self._disciplina = 0
        self._dinero = 5
        self._caramelos = 0
        self._mimado = 0
        self._atiborrado = 0
        self._enfermo = False
        self._caca = False
        self._libro = False
        self._indispuesto = False
        
    # Actualiza el color del LED segun el estado de animo
    def actualizar_led(self):
        f = self._felicidad / 100
        r = 1 - f
        g = f
        b = 0 
        self._led.value = (r, g, b)

    @property
    def felicidad(self):
        return self._felicidad

    @felicidad.setter
    def felicidad(self, i):
        self._felicidad = max(0, min(100, i))

    @property
    def llenito(self):
        return self._llenito

    @llenito.setter
    def llenito(self, i):
        self._llenito = max(0, min(100, i))

    @property
    def energia(self):
        return self._energia

    @energia.setter
    def energia(self, i):
        self._energia = max(0, min(100, i))

    @property
    def disciplina(self):
        return self._disciplina

    @disciplina.setter
    def disciplina(self, i):
        self._disciplina = max(0, min(100, i))

    @property
    def dinero(self):
        return self._dinero

    @dinero.setter
    def dinero(self, i):
        self._dinero = max(0, i)

    @property
    def caramelos(self):
        return self._caramelos

    @caramelos.setter
    def caramelos(self, i):
        self._caramelos = max(0, i)

    @property
    def mimado(self):
        return self._mimado

    @mimado.setter
    def mimado(self, i):
        self._mimado = max(0, i)

    @property
    def atiborrado(self):
        return self._atiborrado

    @atiborrado.setter
    def atiborrado(self, i):
        self._atiborrado = max(0, i)

    @property
    def enfermo(self):
        return self._enfermo

    @enfermo.setter
    def enfermo(self, estado: bool):
        self._enfermo = bool(estado)

    @property
    def caca(self):
        return self._caca

    @caca.setter
    def caca(self, estado: bool):
        self._caca = bool(estado)
        
    @property
    def indispuesto(self):
        return self._indispuesto

    @indispuesto.setter
    def indispuesto(self, estado: bool):
        self._indispuesto = bool(estado)

    @property
    def fase(self):
        return fases[self._fase]
    
    @property
    def fase_num(self):
        return self._fase
    
    @fase.setter
    def fase(self, n):
        self._fase = n

    def cambio_felicidad(self, i):
        self.felicidad += i
        self.actualizar_led()

    def cambio_llenito(self, i):
        self.llenito += i

    def cambio_energia(self, i):
        self.energia += i

    def cambio_disciplina(self, i):
        self.disciplina += i
        if i > 0 and self._libro:
            self.disciplina += urandom.randint(1, 4)

    def cambio_dinero(self, i):
        self.dinero += i

    def cambio_caramelos(self, i):
        self.caramelos += i

    def cambio_mimado(self, i):
        self.mimado += i

    def cambio_atiborrado(self, i):
        self.atiborrado += i

    def siguiente_fase(self):
        self._fase += 1
        if self._fase == len(fases):
            self._fase = 0

    def activar_libro(self):
        self._libro = True
        
    def set_libro(self, b):
        self._libro = b

    def enfermar(self):
        self.enfermo = True

    def curar(self):
        self.enfermo = False

    def cacar(self):
        self.caca = True

    def limpiar(self):
        self.caca = False

 
    









