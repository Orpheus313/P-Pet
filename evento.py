from time import ticks_ms, ticks_diff
import urandom

class Evento:
    _nombre = None
    _nene = None
    _siguiente = None
    _expira_en = None
    _activo = False

    def __init__(self, n, nene, expirable):
        self._nombre = n
        self._nene = nene
        self._siguiente = ticks_ms() + urandom.randint(self._nene.get_min(self._nombre), self._nene.get_max(self._nombre))
        self._expirable = expirable
        
    def actualizar_siguiente(self):
        self._siguiente = ticks_ms() + urandom.randint(self._nene.get_min(self._nombre), self._nene.get_max(self._nombre))
        
    def set_siguiente(self, ms):
        self._siguiente = ms

    def activar(self):
        self._activo = True
        self._expira_en = None

    def desactivar(self):
        self._activo = False
        
    def restante(self):
        return ticks_diff(self._siguiente, ticks_ms())

    def esperar(self, ms):
        self._siguiente = ticks_ms() + ms
        if self._activo and self._expirable:
            self._expira_en += ms
            print(self._expira_en - ticks_ms())
        
    def contrarreloj(self, ms):
        self._expira_en = ticks_ms() + ms

    @property
    def nombre(self):
        return self._nombre

    @property
    def siguiente(self):
        return self._siguiente

    @property
    def activo(self):
        return self._activo
    
    @property
    def expirable(self):
        return self._expirable
    
    @property
    def expira_en(self):
        return self._expira_en





