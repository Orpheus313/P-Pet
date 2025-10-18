from picozero import Speaker
import urandom

class Sonido:
    
    _speaker = None
    _encendido = True
    
    def __init__(self, pin):
        self._speaker = Speaker(pin)
        self._speaker.volume = 2
        
    def play_feliz(self):
        if not self._encendido:
            return
        opciones = [
            [("c6", 0.4), (None, 0.2), ("e6", 0.4), (None, 0.2)],
            [("d6", 0.4), (None, 0.2), ("g6", 0.4), (None, 0.2)],
            [("e6", 0.4), (None, 0.2), ("a6", 0.4), (None, 0.2)],
        ]
        melodia = opciones[urandom.randint(0, len(opciones) - 1)]
        self._speaker.play(melodia, wait=False)

    def play_triste(self):
        if not self._encendido:
            return
        opciones = [
            [("g5", 0.4), (None, 0.2), ("c5", 0.4), (None, 0.2)],
            [("f5", 0.4), (None, 0.2), ("d5", 0.4), (None, 0.2)],
            [("a4", 0.4), (None, 0.2), ("f4", 0.4), (None, 0.2)],
        ]
        melodia = opciones[urandom.randint(0, len(opciones) - 1)]
        self._speaker.play(melodia, wait=False)

        
    def play_321(self):
        if not self._encendido:
            return
        self._speaker.play([("c6", 1), ("d6", 1), ("b6", 1)], wait=False)
        
    def play_54321(self):
        if not self._encendido:
            return
        self._speaker.play([
            ("g6", 0.8),
            (None, 0.2),
            ("f6", 0.8),
            (None, 0.2),
            ("e6", 0.8),
            (None, 0.2),
            ("d6", 0.8),
            (None, 0.2),
            ("c6", 0.8)    
        ], wait=False)
        
    def play_10(self):
        if not self._encendido:
            return
        self._speaker.play([
            ("c5", 0.5), ("e5", 0.5), ("g5", 0.5), ("c6", 0.5),   # subida alegre
            ("b5", 0.5), ("g5", 0.5), ("e5", 0.5), ("c5", 0.5),   # bajada
            ("d5", 0.5), ("f5", 0.5), ("a5", 0.5), ("d6", 0.5),   # subida
            ("c6", 0.5), ("a5", 0.5), ("f5", 0.5), ("d5", 0.5),   # bajada
            ("e5", 0.5), ("g5", 0.5),                              # final rápido
            ("c4", 1.0), ("g4", 1.0)                 # cierre grave
        ], wait=False)

    def play_inicio(self):
        if not self._encendido:
            return
        self._speaker.play([
            ("d5", 0.25),  
            ("f5", 0.25),  
            ("a5", 0.4)    
        ], wait=False)
        
    def play_compra(self):
        if not self._encendido:
            return
        self._speaker.play([
            ("c6", 0.2),  
            ("g6", 0.3)  
        ], wait=False)
        
    def play_error(self):
        if not self._encendido:
            return
        self._speaker.play([
            ("g4", 0.3),   
            ("e4", 0.5)    
        ], wait=False)
        
    def play_acierto(self):
        if not self._encendido:
            return
        self._speaker.play([("c6", 0.1), ("e6", 0.1), ("g6", 0.1)], wait=False)
        
    def play_dar(self):
        if not self._encendido:
            return
        self._speaker.play([
            ("c6", 0.3)  
        ], wait=False)
        
    def play_huevo(self):
        if not self._encendido:
            return
        self._speaker.play([
            ("a6", 0.5)  
        ], wait=False)
    
    def play_barrer(self):
        if not self._encendido:
            return
        barrido = [
            ("d5", 0.1), ("d#5", 0.1), ("e5", 0.1), ("f5", 0.1),
            ("f#5", 0.1), ("g5", 0.1), ("g#5", 0.1), ("a5", 0.1),
            ("a#5", 0.1), ("b5", 0.1), ("c6", 0.1), ("c#6", 0.1),
            ("d6", 0.1), ("d#6", 0.1), ("e6", 0.1), ("f6", 0.1),
            ("f#6", 0.1), ("g6", 0.1), ("g#6", 0.1), ("a6", 0.1)
        ]
    
        self._speaker.play(barrido, wait=False)
        
    def play_toggle(self):
        if not self._encendido:
            return
        self._speaker.play([("c6", 0.05), ("e6", 0.05)], wait=False)
       
    def play_evolucion(self):
        if not self._encendido:
            return
        melodia = [
            ("c5", 0.1), ("d5", 0.1), ("e5", 0.1), ("f5", 0.1),
            ("g5", 0.1), ("a5", 0.1), ("b5", 0.1), ("c6", 0.3)
        ]
        self._speaker.play(melodia, wait=False)


    def bajar_o_subir_volumen(self):
        self._encendido = not self._encendido
        
    def encender(self):
        self._encendido = True
        
    def apagar(self):
        self._encendido = False
        
    @property
    def encendido(self):
        return self._encendido






