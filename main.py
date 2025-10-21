from machine import Pin, I2C, ADC
import gc
from ssd1306 import SSD1306_I2C
import framebuf
from time import sleep, ticks_ms, ticks_diff
from sonido import Sonido
from picozero import RGBLED

# Inicializamos la pantalla
pix_res_x = 128
pix_res_y = 64
i2c_dev = I2C(1, scl=Pin(27), sda=Pin(26), freq=400000)
oled = SSD1306_I2C(pix_res_x, pix_res_y, i2c_dev)

# Inicializamos el sonido
sonido = Sonido(11)

# Inicializamos el Led
led_rgb = RGBLED(6, 7, 8, initial_value=(0, 0, 0))
led_rgb.pulse(colors=((1, 0, 0), (0, 1, 0), (0, 0, 1)), fps=10)

# Intro
sonido.play_inicio()
fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
fbuf.rect(0, 0, 128, 64, 1)
fbuf.text("P&Pet!", 40, 28)
oled.blit(fbuf, 0, 0)
try:
    oled.show()
except OSError:
    print("Error I2C, reintentando...")
    sleep(0.05)
    try:
        oled.show()
    except:
        pass 

from sprite import Sprite
from nene import Nene
from animado import Animado
import urandom
from acciones import Acciones
from botonPullUp import Boton
from estatus import Estatus
from evento import Evento
from tienda import Tienda
from minijuegos import Minijuegos
from datamanager import DataManager


# Inicializamos los botones
boton_a = Boton(13)
boton_b = Boton(14)
boton_c = Boton(15)

# Inicializamos sensor de tacto
sensor_tacto = ADC(28)

# Inicializamos la semilla de numeros aleatorios
urandom.seed(sensor_tacto.read_u16())

# Fases del juego
# La mayoría finalmente no se han usado pero soy tonto y me da miedo quitarlas por si peta UWU
fases_juego = ["nacimiento", "normal", "durmiendo", "jugando", "tienda", "estatus", "guardando", "despedida", "elegir_minijuego", "elegir_tienda"]
fase_actual = 1

# Estatus del nene
estatus = Estatus(led_rgb)

# Hacia que lado esta mirando
mirando = "derecha"

# Objetos que puede tener el nene
inventario = {
    
    "sal": False,
    "lego": False,
    "nutella": False,
    "cartas": False,
    "pintura": False,
    "cacerola": False,
    "pastilla": False
    
}

mascotas = []

# Entidades principales
nene = Nene("bebe", 40, 44, sonido)
sprt_caquita = Animado("caca", 105, 48, 2, 500)
sprt_casa = Sprite("casa", 5, 32)
sprt_mascota = Animado("pitupinga", 80, 39, 4, 90)
sprt_enfermedad = Sprite("enfermedad", 108, 5)
sprt_atencion = Sprite("atencion", 108, 5)
sprt_mimos = Sprite("mimos", 108, 5)
sprt_carta_ev = Sprite("carta", 108, 5)
sprt_estrella = Sprite("estrella", 108, 5)
sprt_zzz = Animado("zzz", 32, 29, 4, 250)
sprt_carta = Sprite("carta_juego", 43, 2)
sprt_señor_tienda = Sprite("señor_tienda", 6, 20)
tienda = Tienda()
minijuegos = Minijuegos()
accion = Acciones()

# Eventos posibles
eventos = []

# Baja la barrita de llenito
evento_llenito = Evento("ev_llenito", nene, False)
eventos.append(evento_llenito)

# Baja la barrita de felicidad
evento_felicidad = Evento("ev_felicidad", nene, False)
eventos.append(evento_felicidad)

# Baja la barrita de energia
evento_energia = Evento("ev_energia", nene, False)
eventos.append(evento_energia)

# El nene hace popo
evento_caca = Evento("ev_caca", nene, False)
eventos.append(evento_caca)

# El nene pide atencion (puede ser con razon o no) 
evento_atencion = Evento("ev_atencion", nene, True)
eventos.append(evento_atencion)

# El nene pide mimos (aumenta felicidad si se acaricia)
evento_mimos = Evento("ev_mimos", nene, True)
eventos.append(evento_mimos)

# El nene pide mimos (aumenta felicidad si se acaricia)
evento_carta = Evento("ev_carta", nene, True)
eventos.append(evento_carta)

# El nene se hace mayor
evento_evolucion = Evento("ev_evolucion", nene, True)
eventos.append(evento_evolucion)

# El nene recupera energia al dormir
ultima_recuperacion = ticks_ms()

# Flag de si hay una mascota activa
mascota_activa = False

# Cuenta las veces que se pasa el dedo por el capacitador
contador_caricias = 0
sensor_presionado = False

# Probabilidades 
prob_enfermar = 1

# !!! LAS FUNCIONS PROCESAR_EVENTO, PROCESAR_COMPRA, PROCESAR_ACCION, ETC. SE PODRIAN HABER HECHO DE FORMA MAS LIMPIA Y LEGIBLE SIN USO DE ELSE IFS A TRAVES DE FUNCIONES LAMBDA Y AÑADIENDO CLASES PARA ACCESORIOS, ITEM, EVENTOS, ETC.
# SIN EMBARGO ESTE ES UN PROYECTO SIMPLE QUE INICIALMENTE NO IBA A TENER TANTAS COSAS Y SINCERAMENTE ME DA UNA PEREZA REFACTORIZAR TODO CADA 3 DÍAS PARA QUE EL CODIGO SEA MAS BONITO, QUE LA CHUPEN LAS BUENAS PRACTICAS DEL PROGRAMADOR
# SI EN UN FUTURO AÑADO COSAS NUEVAS A LO MEJOR LO HAGO, POR AHORA NO TENGO NINGUNA INTENCION ASI QUE LO SIENTO POR EL CODIGO GUARRETE Y VAGO !!!

# Funcion de enseñar por pantalla
def show():
    try:
        oled.show()
    except OSError:	
        print("Error I2C, reintentando...")
        sleep(0.05)
        try:
            oled.show()
        except:
            pass 

# Funcion de mostrar un mensaje 
def mensaje(l1 , l2, segs, volum = True):
    # Mensaje
    if not accion.get_accion() == "accion_tienda" and volum:
        sonido.play_dar()
    fbuf = framebuf.FrameBuffer(bytearray(118 * 40 * 1), 118, 40, framebuf.MONO_HLSB)
    fbuf.rect(0, 0, 118, 40, 1)
    fbuf.text(l1, 8, 8)
    fbuf.text(l2, 8, 25)
    oled.blit(fbuf, 5, 5)
    # enseñamos y dejamos pasar frames
    show()
    sleep(segs)
    
# Animacion de parpadear la pantalla como un flash
def parpadear(n):
    for j in range(n):
        oled.invert(True)
        sleep(0.02)
        show()
        sleep(0.15)
        oled.invert(False)
        sleep(0.02)
        show()
        sleep(0.15)

# Resetea los objetos del juego
def inicializar():
    global prob_enfermar
    global ultima_recuperacion
    global inventario
    global mascota_activa
    nene.inicializar()
    estatus.inicializar()
    tienda.inicializar()
    minijuegos.inicializar()
    mascota_activa = False
    prob_enfermar = 1
    ultima_recuperacion = ticks_ms()
    mascotas = []
    sprt_casa.cambiar_sprite("casa", 5, 32)
    for item in inventario:
        inventario[item] = False
    for evento in eventos:
        evento.desactivar()
        evento.actualizar_siguiente()
        
# Auxiliar para hacer copias del diccionario lol
def deepcopy_dict(d):
    nd = {}
    for k, v in d.items():
        if isinstance(v, dict):
            nd[k] = deepcopy_dict(v)
        else:
            nd[k] = v
    return nd
        
# Carga los datos
def cargar_datos(data_manager):
    if data_manager.get("sonidos"):
        sonido.encender()
    else:
        sonido.apagar()
    data_manager.load_estatus(estatus)
    data_manager.load_tienda(tienda, inventario, mascotas)
    data_manager.load_nene(nene)
    tienda.actualizar_disponibles(estatus)
    for evento in eventos:
        evento.desactivar()
        evento.actualizar_siguiente()
    evento_evolucion.set_siguiente(data_manager.get("tick_evolucion") + ticks_ms())
    evento_carta.set_siguiente(data_manager.get("tick_carta") + ticks_ms())
    if inventario["lego"]:
        sprt_casa.cambiar_sprite("casa_lego", 5, 32)
    if estatus.caca:
        procesar_cacar()
    if estatus.enfermo:
        procesar_enfermar()
    print(estatus.fase)

# Guarda los datos
def guardar_datos(data_manager):
    data_manager.save_estatus(estatus)
    data_manager.set("sonidos", sonido.encendido)
    data_manager.save_tienda(tienda)
    data_manager.save_nene(nene)
    data_manager.set("tick_evolucion", evento_evolucion.restante())
    data_manager.set("tick_carta", evento_carta.restante())
    data_manager.guardar()
    

# Procesar la accion elegida
def procesar_accion(accion_elegida):
    global fase_actual

    if estatus.indispuesto and (accion_elegida == "accion_comer" or accion_elegida == "accion_limpiar"
                                or accion_elegida == "accion_medicina" or accion_elegida == "accion_jugar"):
        sonido.play_error()
        nene.animacion_triste(oled)
        mensaje(f"{nene.nombre} esta", "rebelde...", 2)
        return

    if accion_elegida == "accion_comer":
        procesar_comer()
    elif accion_elegida == "accion_limpiar" and estatus.caca:
        procesar_limpiar()
    elif accion_elegida == "accion_medicina" and estatus.enfermo:
        procesar_curar()
    elif accion_elegida == "accion_mimos":
        if evento_atencion.activo:
            procesar_atencion_caricia()
        elif evento_mimos.activo:
            procesar_mimos_caricia()
        nene.animacion_corazoncitos(oled)
    elif accion_elegida == "accion_jugar":
        procesar_jugar()
    elif accion_elegida == "accion_tienda":
        led_rgb.pulse(colors=((1, 0, 0), (0, 1, 0), (0, 0, 1)), fps=10)
        fase_actual = 9
    elif accion_elegida == "accion_caramelo":
        procesar_caramelo()
    elif accion_elegida == "accion_estatus":
        fase_actual = 5
    elif accion_elegida == "accion_guardar":
        data_manager = DataManager()
        guardar_datos(data_manager)
        mensaje("Guardando...", "Un segundo...", 2.5)
        sonido.play_acierto()

# La gestión de eventos en general está hecha como el jodido ojete me da miedo hasta mirarla, tienes que tocar
# quinientas cosas cada vez que añades un evento es una locura pero me la pela muchísimo que te jodan polimorfismo
# Procesar el evento invocado
def procesar_evento(evento_invocado):
    global fase_actual
    global contador_caricias
    
    # Ev_Llenito baja la barra de llenito
    if evento_invocado == "ev_llenito":
        if not estatus.enfermo:
            estatus.cambio_llenito(urandom.randint(-6, -4))
        else:
            estatus.cambio_llenito(urandom.randint(-9, -7))
            
        # Se programa el siguiente evento de este tipo
        evento_llenito.actualizar_siguiente()

    # Ev_Felicidad baja la barra de felicidad
    elif evento_invocado == "ev_felicidad":
        if not estatus.enfermo:
            estatus.cambio_felicidad(urandom.randint(-5, -3))
        else:
            estatus.cambio_felicidad(urandom.randint(-9, -6))
            
        if estatus.caca:
            estatus.cambio_felicidad(urandom.randint(-3, -1))
            
        if estatus.llenito < 65:
            estatus.cambio_felicidad(urandom.randint(-2, 0))
            
        if estatus.llenito < 30:
            estatus.cambio_felicidad(urandom.randint(-2, 0))
            
        if estatus.felicidad < 15:
            nene.animacion_triste(oled)
            
        if estatus.felicidad == 0:
            procesar_abandono()
            
        # Se programa el siguiente evento de este tipo
        evento_felicidad.actualizar_siguiente()

    # Ev_Energia baja la barra de energia
    elif evento_invocado == "ev_energia":
        if not estatus.enfermo:
            estatus.cambio_energia(urandom.randint(-6, -4))
        else:
            estatus.cambio_energia(urandom.randint(-8, -6))
            
        if estatus.llenito < 50:
            estatus.cambio_energia(urandom.randint(-4, -2))
            
        if estatus.energia < 20:
            nene.animacion_triste(oled)
            
        if estatus.energia < 15:
            procesar_dormir()
            
        # Se programa el siguiente evento de este tipo
        evento_energia.actualizar_siguiente()

    # Ev_Caca hace que el nene caque y activa la flag de caca
    elif evento_invocado == "ev_caca":
        if evento_caca.activo:
            evento_caca.actualizar_siguiente()
        else:
            evento_caca.activar()
            procesar_cacar()
            # Se programa el siguiente evento de este tipo
            evento_caca.actualizar_siguiente()

    # Ev_Atencion el nene te pide atencion y activa la flag de atencion
    # Si hay una enfermedad u otro evento mas importante en curso, se pone en espera
    elif evento_invocado == "ev_atencion":
        if estatus.enfermo or evento_evolucion.activo or evento_mimos.activo or evento_carta.activo:
            evento_atencion.esperar(urandom.randint(200000,400000))
        else:
            sonido.play_acierto()
            evento_atencion.activar()
            contador_caricias = 0
            evento_atencion.contrarreloj(70000)

    # Ev_Mimos el nene te pide atencion y activa la flag de mimos
    # Si hay una enfermedad en curso u otro evento mas importante en curso, se pone en espera  
    elif evento_invocado == "ev_mimos":
        if estatus.enfermo or evento_atencion.activo or evento_evolucion.activo or evento_carta.activo:
            evento_mimos.esperar(urandom.randint(200000,400000))
        else:
            sonido.play_acierto()
            evento_mimos.activar()
            contador_caricias = 0
            evento_mimos.contrarreloj(70000)
            
    # Ev_Carta si has criado a otros nenes en el pasado te mandan cartitas
    # Si hay una enfermedad en curso u otro evento mas importante en curso, se pone en espera
    # Si no hay nenes anteriores pues no se hace nada
    elif evento_invocado == "ev_carta":
        if nene.hay_registrados():
            if estatus.enfermo or evento_atencion.activo or evento_evolucion.activo or evento_mimos.activo:
                evento_carta.esperar(urandom.randint(200000,400000))
            else:
                sonido.play_acierto()
                evento_carta.activar()
                evento_carta.contrarreloj(70000)
        else:
            evento_carta.actualizar_siguiente()

    # Ev_Evolucion el nene intenta crecer, activa la flag de evolucion y desactiva las otras
    # Si hay una enfermedad en curso o el nene no esta lo suficientemente feliz, se pone en espera  
    elif evento_invocado == "ev_evolucion":
        if estatus.enfermo or estatus.felicidad < 70:
            evento_evolucion.esperar(urandom.randint(100000,300000))
        else:
            sonido.play_acierto()
            evento_evolucion.activar()
            evento_evolucion.contrarreloj(70000)
            if evento_mimos.activo:
                evento_mimos.desactivar()
                evento_mimos.esperar(urandom.randint(200000,400000))
            if evento_atencion.activo:
                evento_atencion.desactivar()
                evento_atencion.esperar(urandom.randint(200000,400000))
            if evento_carta.activo:
                evento_carta.desactivar()
                evento_carta.esperar(urandom.randint(200000,400000))

# Procesar los efectos de que un evento expire
def procesar_expirar(evento_expirado):
    # Si se le ignora la atencion baja la felicidad un poco y mucho la disciplina y llenito
    if evento_expirado == "ev_atencion":
        estatus.cambio_felicidad(urandom.randint(-5,-3))
        estatus.cambio_disciplina(urandom.randint(-5,-3))
        estatus.cambio_llenito(urandom.randint(-7,-4))
        nene.animacion_triste(oled)
        nene.animacion_triste(oled)
        evento_atencion.desactivar()
        evento_atencion.actualizar_siguiente()

    # Si se le ignora los mimos baja un monton felicidad
    elif evento_expirado == "ev_mimos":
        estatus.cambio_felicidad(urandom.randint(-12,-8))
        nene.animacion_triste(oled) 
        nene.animacion_triste(oled)
        evento_mimos.desactivar()
        evento_mimos.actualizar_siguiente()

    # Si se le ignora la evolucion simplemente hace la animacion
    elif evento_expirado == "ev_evolucion":
        nene.animacion_triste(oled)
        nene.animacion_triste(oled)
        evento_evolucion.esperar(urandom.randint(200000,400000))
        evento_evolucion.desactivar()
    

# Procesar los efectos de dormir
def procesar_dormir():
    global fase_actual
    global ultima_recuperacion
    ultima_recuperacion = ticks_ms()
    fase_actual = 2
    if inventario["lego"]:
        sprt_casa.cambiar_sprite("casa_lego_durm", 5, 32)
    else:
        sprt_casa.cambiar_sprite("casa_durm", 5, 32)
        
# Procesar los efectos de comer
def procesar_comer():
    if estatus.llenito < 100:
        animacion_comer()
        estatus.cambio_llenito(urandom.randint(4, 7))
        estatus.cambio_felicidad(urandom.randint(0, 2))
        if inventario["nutella"]:
            estatus.cambio_llenito(urandom.randint(2, 5))
            estatus.cambio_felicidad(urandom.randint(1, 3))
        if estatus.llenito > 76:
            if inventario["nutella"] and urandom.randint(0, 100) < 60:
                estatus.cambio_atiborrado(1)
            estatus.cambio_atiborrado(1)
            if urandom.randint(0, 100) <= 5:
                procesar_enfermar()
    else:
        nene.animacion_triste(oled)
        estatus.cambio_felicidad(-1)
        mensaje("No quiere!!", "Esta llenito", 1.5)
    

# Procesar los efectos de limpiar
def procesar_limpiar():
    global prob_enfermar
    prob_enfermar = 1
    estatus.limpiar()
    evento_caca.desactivar()
    evento_caca.actualizar_siguiente()
    estatus.cambio_felicidad(urandom.randint(3,4))
    animacion_limpiar()

# Procesar los efectos de enfermar
def procesar_enfermar():
    sonido.play_error()
    estatus.enfermar()

    # Si habia algun evento activo se desactivan y se ponen en espera
    if evento_atencion.activo:
        evento_atencion.desactivar()
        evento_atencion.esperar(urandom.randint(200000,400000))
    elif evento_mimos.activo:
        evento_mimos.desactivar()
        evento_mimos.esperar(urandom.randint(200000,400000))
    elif evento_carta.activo:
        evento_carta.desactivar()
        evento_carta.esperar(urandom.randint(200000,400000))
    elif evento_evolucion.activo:
        evento_evolucion.desactivar()
        evento_evolucion.esperar(urandom.randint(200000,400000))

# Procesar los efectos de ponerse indispuesto
def procesar_indisp():
    sonido.play_error()
    nene.animacion_triste(oled)
    nene.animacion_triste(oled)
    estatus.indispuesto = True

# Procesar los efectos de curar
def procesar_curar():
    prob_curarse = 40
    if inventario["pastilla"]:
        prob_curarse = 60
    animacion_curar()
    if urandom.randint(0, 100) <= prob_curarse:
        estatus.curar()
        estatus.actualizar_led()
        nene.animacion_feliz(oled)
    else:
        estatus.cambio_felicidad(urandom.randint(-3,-1))
        estatus.cambio_llenito(urandom.randint(-3,-1))
        nene.animacion_triste(oled)
    
# Procesar los efectos de jugar con el nene
def procesar_jugar():
    global fase_actual
    if estatus.energia > 15:
        sonido.play_feliz()
        estatus.cambio_energia(urandom.randint(-7, -4))
        led_rgb.pulse(colors=((1, 0, 0), (0, 1, 0), (0, 0, 1)), fps=10)
        nene.animacion_feliz(oled)
        for it in inventario:
            if it in minijuegos.get_minijuegos():
                minijuegos.set_disponible(it, inventario[it])
        fase_actual = 8
    else:
        nene.animacion_triste(oled)
        mensaje("Vaya... esta", "cansadete :/", 1.5)
    
# Procesar los efectos de ganar al nene
def procesar_ganar():
    inc_dinero = urandom.randint(3, 7)
    fbuf = framebuf.FrameBuffer(bytearray(24), 24, 8, framebuf.MONO_HLSB)
    fbuf.text(f"+{inc_dinero}$", 0, 0)
    oled.blit(fbuf, 94, 15)
    nene.mover_a(40, 64 - nene.alto)
    nene.ajustar_accesorio()
    nene.animacion_triste(oled)
    nene.animacion_triste(oled)
    estatus.cambio_energia(urandom.randint(1, 3))
    estatus.cambio_disciplina(urandom.randint(2, 5))
    estatus.cambio_felicidad(urandom.randint(1, 3))
    estatus.cambio_dinero(inc_dinero)
    
    
# Procesar los efectos de perder contra el nene
def procesar_perder():
    inc_dinero = urandom.randint(1, 3)
    fbuf = framebuf.FrameBuffer(bytearray(24), 24, 8, framebuf.MONO_HLSB)
    fbuf.text(f"+{inc_dinero}$", 0, 0)
    oled.blit(fbuf, 94, 15)
    nene.mover_a(40, 64 - nene.alto)
    nene.ajustar_accesorio()
    nene.animacion_feliz(oled)
    nene.animacion_feliz(oled)
    estatus.cambio_disciplina(urandom.randint(-3, 0))
    estatus.cambio_felicidad(urandom.randint(3, 5))
    estatus.cambio_dinero(inc_dinero)
    
# Procesar el final del juego de las cartas
def final_cartas(ronda):
    sprt_casa.draw(oled)
    inc_dinero = urandom.randint(ronda - 1, ronda + 2)
    fbuf = framebuf.FrameBuffer(bytearray(24), 24, 8, framebuf.MONO_HLSB)
    fbuf.text(f"+{inc_dinero}$", 0, 0)
    oled.blit(fbuf, 94, 15)
    nene.mover_a(40, 64 - nene.alto)
    nene.ajustar_accesorio()
    if inc_dinero > 8:
        nene.animacion_feliz(oled)
        nene.animacion_feliz(oled)
        estatus.cambio_felicidad(urandom.randint(5, 7))
        estatus.cambio_disciplina(urandom.randint(4, 7))
    elif inc_dinero > 6:
        nene.animacion_feliz(oled)
        nene.animacion_feliz(oled)
        estatus.cambio_felicidad(urandom.randint(3, 6))
        estatus.cambio_disciplina(urandom.randint(2, 6))
    elif inc_dinero > 4:
        nene.animacion_feliz(oled)
        estatus.cambio_felicidad(urandom.randint(2, 4))
        estatus.cambio_disciplina(urandom.randint(1, 4))
    else:
        nene.animacion_triste(oled)
        estatus.cambio_felicidad(urandom.randint(-4, -2))
        estatus.cambio_disciplina(urandom.randint(0, 2))
    estatus.cambio_dinero(inc_dinero)
    
# Procesar el final del juego de cocinar
def final_cocina(puntos):
    sprt_casa.draw(oled)
    inc_dinero = max(1 + urandom.randint(int(puntos/5) - 2, int(puntos/5) + 2), 0)
    fbuf = framebuf.FrameBuffer(bytearray(24), 24, 8, framebuf.MONO_HLSB)
    fbuf.text(f"+{inc_dinero}$", 0, 0)
    oled.blit(fbuf, 94, 15)
    nene.mover_a(40, 64 - nene.alto)
    nene.ajustar_accesorio()
    if inc_dinero > 8:
        nene.animacion_feliz(oled)
        nene.animacion_feliz(oled)
        estatus.cambio_felicidad(urandom.randint(3, 6))
        estatus.cambio_disciplina(urandom.randint(2, 6))
    elif inc_dinero > 5:
        nene.animacion_feliz(oled)
        estatus.cambio_felicidad(urandom.randint(2, 4))
        estatus.cambio_disciplina(urandom.randint(1, 4))
    else:
        nene.animacion_triste(oled)
        estatus.cambio_felicidad(urandom.randint(-4, -2))
        estatus.cambio_disciplina(urandom.randint(0, 2))
    estatus.cambio_dinero(inc_dinero)
    if puntos >= 50 and (not tienda.get_logro("cocina50")[0] or tienda.get_logro("cocina50")[1] == 0):
        sonido.play_evolucion()
        mensaje("Mas de 50?", "Menudo chef!", 2)
        mensaje("Desbloqueaste", "algo nuevo...", 2)
        tienda.ganar_logro("cocina50")
    if puntos >= 70 and (not tienda.get_logro("cocina70")[0] or tienda.get_logro("cocina70")[1] == 0):
        sonido.play_evolucion()
        mensaje("+70 puntos?!", "Almondingas!", 2)
        mensaje("Desbloqueaste", "algo nuevo...", 2)
        tienda.ganar_logro("cocina70")
    
# Procesa la compra realizada
# Esta funcion da absoluto asco, en un futuro hare mas categorias de objetos (mascota, power-up, activable, etc) para que sea menos fea
# por ahora es todo lo que no deberias de hacer pogramando
def procesar_compra():
    global fase_actual
    
    if not tienda.get_item()["vendido"]:
        sonido.play_compra()
        if estatus.dinero >= tienda.get_item()["precio"]:
            item_comprado = tienda.get_item_name()
            if item_comprado == "caramelo":
                estatus.cambio_caramelos(1)
                sleep(0.5)
            elif item_comprado == "lego":
                sprt_casa.cambiar_sprite("casa_lego", 5, 32)
                inventario[item_comprado] = True
                fase_actual = 1
                estatus.actualizar_led()
            elif item_comprado == "vater":
                nene.activar_vater()
            elif item_comprado == "libro":
                estatus.activar_libro()
            elif item_comprado == "reloj":
                nene.activar_reloj()
            elif item_comprado == "relojtriste":
                nene.activar_relojtriste()
            elif tienda.get_item()["categoria"] == "accesorio":
                nene.poner_accesorio(f"acc_{item_comprado}")
                fase_actual = 1
                estatus.actualizar_led()
            elif item_comprado == "diamante":
                nene.activar_diamante()
            elif tienda.get_item()["categoria"] == "mascota":
                mascotas.append(item_comprado)
            else:
                inventario[item_comprado] = True
                
            if not item_comprado == "caramelo":
                tienda.get_item()["vendido"] = True
                mensaje(tienda.get_item()["m1"], tienda.get_item()["m2"], 2)
                
            estatus.cambio_dinero(-tienda.get_item()["precio"])
        else:
            sonido.play_error()
        
    else:
        sonido.play_dar()
        item_comprado = tienda.get_item_name()
        if tienda.get_item()["categoria"] == "accesorio":
            if nene.accesorio == f"acc_{item_comprado}":
                nene.quitar_accesorio()
            else:
                nene.poner_accesorio(f"acc_{item_comprado}")
            fase_actual = 1
        elif item_comprado == "reloj":
            nene.toggle_reloj()
            if nene.reloj:
                mensaje("Piin-Pooon!", "Activado!", 2)
            else:
                mensaje("Piin-Pooon!", "Desactivado!", 2)
            fase_actual = 1
        elif item_comprado == "relojtriste":
            nene.toggle_relojtriste()
            if nene.relojtriste:
                mensaje("Piin-Pooon!", "Activado!", 2)
            else:
                mensaje("Piin-Pooon!", "Desactivado!", 2)
            fase_actual = 1
        
        estatus.actualizar_led()
    
    
# Procesar los efectos de dar un caramelo
def procesar_caramelo():
    sonido.play_dar()
    if estatus.caramelos > 0:
        animacion_caramelo()
        estatus.cambio_felicidad(urandom.randint(4, 6))
        estatus.cambio_disciplina(urandom.randint(-3, -1))
        estatus.cambio_caramelos(-1)
        estatus.cambio_mimado(urandom.randint(1,2))
        if estatus.indispuesto:
            mensaje(f"{nene.nombre} se", "ha calmado", 2)
            estatus.indispuesto = False
    else:
        nene.animacion_triste(oled)
        mensaje("Jolines :(", "No quedan...", 1.5)
    
# Procesar los efectos de cacar
def procesar_cacar():
    global prob_enfermar
    prob_enfermar = 18
    estatus.cambio_felicidad(-2)
    nene.animacion_triste(oled)
    estatus.cacar()

# Procesar los efectos de la mascota que toque
def procesar_mascota(mascota_elegida):
    global sprt_mascota
    if mascota_elegida == "pitupinga":
        nene.animacion_corazoncitos(oled)
        estatus.cambio_felicidad(urandom.randint(2,5))
    elif mascota_elegida == "pikmin":
        sprt_mascota = Sprite("pikminanimado1", 80, 39)
        sonido.play_feliz()
        nene.feliz()
        nene.draw(oled)
        sprt_mascota.draw(oled)
        show()
        
        sleep(0.4)
        nene.serio()
        nene.draw(oled)
        sprt_mascota.load_bytemap("pikminanimado0")
        sprt_mascota.draw(oled)
        show()
        
        sleep(0.4)
        nene.feliz()
        nene.draw(oled)
        sprt_mascota.load_bytemap("pikminanimado1")
        sprt_mascota.draw(oled)
        show()
        sleep(0.4)
        nene.serio()
        nene.draw(oled)
        sprt_mascota.load_bytemap("pikminanimado0")
        sprt_mascota.draw(oled)
        show()
        sleep(0.4)
        sprt_mascota = Animado("pikmin", 80, 39, 4, 120, ciclo=True)
        estatus.cambio_energia(urandom.randint(1,5))
        estatus.cambio_llenito(urandom.randint(1,5))
        

# Procesar los efectos de castigar cuando llama la atencion
def procesar_atencion_castigo():
    if estatus.llenito > 60 and estatus.felicidad > 60:
        estatus.cambio_disciplina(urandom.randint(1, 4))
    else:
        estatus.cambio_felicidad(urandom.randint(-6, -4))
    evento_atencion.desactivar()
    nene.animacion_triste(oled)
    # Se programa el siguiente evento de este tipo
    evento_atencion.actualizar_siguiente()
    estatus.actualizar_led()

# Procesar los efectos de castigar cuando pide mimos
def procesar_mimos_castigo():
    estatus.cambio_felicidad(urandom.randint(-10, -6))
    estatus.cambio_disciplina(urandom.randint(1, 4))
    evento_mimos.desactivar()
    nene.animacion_triste(oled)
    # Se programa el siguiente evento de este tipo
    evento_mimos.actualizar_siguiente()
    estatus.actualizar_led()
    
# Procesar los efectos de acariciar cuando llama la atencion
def procesar_atencion_caricia():
    if estatus.llenito > 60 and estatus.felicidad > 60:
        estatus.cambio_disciplina(urandom.randint(-6, -4))
        estatus.cambio_felicidad(urandom.randint(3, 4))
    else:
        estatus.cambio_felicidad(urandom.randint(5, 7))
    evento_atencion.desactivar()
    # Se programa el siguiente evento de este tipo
    evento_atencion.actualizar_siguiente()
    estatus.actualizar_led()

# Procesar los efectos de acariciar cuando pide mimos
def procesar_mimos_caricia():
    estatus.cambio_felicidad(urandom.randint(3, 6))
    evento_mimos.desactivar()
    # Se programa el siguiente evento de este tipo
    evento_mimos.actualizar_siguiente()
    estatus.actualizar_led()
    
# Procesa el evento en el que un nene te manda una postal
def procesar_carta():
    # Seleccionamos un nene aleatorio no abandonado
    registro_nenes = list(nene.registro)
    nombre,especie,accesorio = registro_nenes[urandom.randint(0, len(registro_nenes)-1)]
    while accesorio == "abandono":
        nombre,especie,accesorio = registro_nenes[urandom.randint(0, len(registro_nenes)-1)]
    # Mensaje de sorpresa
    mensaje("Una carta?", f"De {nombre}!", 2)
    sonido.play_evolucion()
    # Creamos y posicionamos al nene
    nene_carta = Nene(especie, 0, 0, sonido)
    nene_carta.feliz()
    if especie == "tommi":
        nene_carta.mover_a(25-int(nene_carta.ancho/2), 75 - nene_carta.alto)
    else:
        nene_carta.mover_a(25-int(nene_carta.ancho/2), 60 - nene_carta.alto)
    nene_carta.especie = especie
    nene_carta.poner_accesorio(accesorio)
    # Dibujamos la escena
    oled.fill(0)
    fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
    fbuf.rect(0, 0, 128, 64, 1)
    cosas_disp = ["cartas", "choquis", "uwus", "comida", "miaus", "cosas", "sellos", "fotos", "besos", "cuscus", "abrasos"]
    cosa = cosas_disp[urandom.randint(0, len(cosas_disp) - 1)]
    fbuf.text(f"\"Ola! Te mando {cosa}!", 8, 7)
    fbuf.text(f"{cosa}\"!", 50, 18)
    fbuf.text(f"-{nombre}", 52, 52)
    oled.blit(fbuf, 0, 0)
    nene_carta.draw(oled)
    show()
    decidido = False
    while not decidido:
        if boton_a.is_pressed or boton_b.is_pressed or boton_c.is_pressed:
            decidido = True
        sleep(0.07)
    oled.fill(0)
    estatus.cambio_felicidad(urandom.randint(2,6))
    nene.animacion_corazoncitos(oled)
    evento_carta.desactivar()
    evento_carta.actualizar_siguiente()
    
# Procesar el acto de evolucionar
def procesar_evolucion():
    led_rgb.pulse(colors=((1, 0, 0), (0, 1, 0), (0, 0, 1)), fps=10)
    evento_evolucion.desactivar()
    # Animacion de evolucion
    nene.animacion_feliz(oled)
    sonido.play_acierto()
    parpadear(6)
    # Mensaje de sorpresa :0
    mensaje("O!! Sielos!!", "Que ocurre??", 3)
    # Animacion de evolucion
    nene.animacion_feliz(oled)
    sonido.play_acierto()
    parpadear(6)
    # Mensaje de evolucion
    mensaje(f"{nene.nombre} esta", "cambiando?!?", 3)
    # Animacion de evolucion
    sonido.play_acierto()
    parpadear(6)
    # Evolucionar
    nene.evolucionar(estatus)
    # Animacion de evolucion
    nene.animacion_corazoncitos(oled)
    parpadear(2)
    sonido.play_evolucion()
    # Se programa el siguiente evento de este tipo
    evento_evolucion.actualizar_siguiente()
    estatus.actualizar_led()
    # Desbloqueas items nuevos de la tienda
    tienda.actualizar_disponibles(estatus)
    
# Procesar el acto de nacer
def procesar_nacimiento():
    led_rgb.pulse(colors=((1, 0, 0), (0, 1, 0), (0, 0, 1)), fps=10)
    logros_nuevos = deepcopy_dict(tienda.get_logros())
    inicializar()
    tienda.heredar_logros(logros_nuevos)
    tienda.actualizar_disponibles()
    animacion_nacimiento()
    mensaje("Se llamara...", f"{nene.nombre}! <3", 3)
    nene.animacion_feliz(oled)
    estatus.actualizar_led()

# Procesar el acto de despedirse
def procesar_despedida():
    led_rgb.pulse(colors=((1, 0, 0), (0, 1, 0), (0, 0, 1)), fps=10)
    evento_evolucion.desactivar()
    mensaje(f"Oh! {nene.nombre}", "quiere viajar", 3.5)
    mensaje("y vivir mas", "aventuras", 3.5)
    mensaje("Aceptas o", "se queda?", 3.5)
    fbuf = framebuf.FrameBuffer(bytearray(118 * 40 * 1), 118, 40, framebuf.MONO_HLSB)
    fbuf.rect(0, 0, 118, 40, 1)
    fbuf.text("(Izq aceptar", 10, 8)
    fbuf.text("Der. rechaz.)", 10, 25)
    oled.blit(fbuf, 5, 5)
    show()
    decidido = False
    aceptas = False
    while not decidido:
        if boton_a.is_pressed:
            aceptas = True
            decidido = True
        if boton_c.is_pressed:
            decidido = True
        sleep(0.07)
    if not aceptas:
        nene.animacion_feliz(oled)
        mensaje(f"{nene.nombre} se", "queda mas :)", 3)
        evento_evolucion.desactivar()
        evento_evolucion.esperar(urandom.randint(200000,400000))
        estatus.actualizar_led()
    else:
        nene.animacion_feliz(oled)
        mensajes_despedida = ["cartitas!\"", "bombones!\"", "recuerdos!\"", "comida!\"", "regalos!\"", "sellos!\"", "fotitos!\"", "besitos!\"", "chicharrones!\"", "abrasos!\""]
        mensaje("\"Te mandare", mensajes_despedida[urandom.randint(0, len(mensajes_despedida) - 1)], 3)
        mensaje("/Te abraza", "\"Adios! <3\"", 3)
        nene.animacion_feliz(oled)
        mensaje("Pues a criar", "un nuevo bb!", 3)
        oled.fill(0)
        nene.animacion_corazoncitos(oled)
        nene.registrar_nene()
        procesar_nacimiento()
    sonido.play_evolucion()

# Procesa cuando el nene te abandono
def procesar_abandono():
    decidido = False
    sonido.play_error()
    while not decidido:
        fbuf = framebuf.FrameBuffer(bytearray(118 * 40 * 1), 118, 40, framebuf.MONO_HLSB)
        fbuf.rect(0, 0, 118, 40, 1)
        fbuf.text(f"{nene.nombre} se", 10, 8)
        fbuf.text("fue triste...", 10, 25)
        oled.blit(fbuf, 5, 5)
        if boton_a.is_pressed:
            decidido = True
        if boton_b.is_pressed:
            decidido = True
        if boton_c.is_pressed:
            decidido = True
        show()
        sleep(0.07)
    sonido.play_error()
    decidido = False
    while not decidido:
        fbuf = framebuf.FrameBuffer(bytearray(118 * 40 * 1), 118, 40, framebuf.MONO_HLSB)
        fbuf.rect(0, 0, 118, 40, 1)
        fbuf.text("Pulsa un btn.", 10, 8)
        fbuf.text("pa reiniciar", 10, 25)
        oled.blit(fbuf, 5, 5)
        if boton_a.is_pressed:
            decidido = True
        if boton_b.is_pressed:
            decidido = True
        if boton_c.is_pressed:
            decidido = True
        show()
        sleep(0.07)
    nene.registrar_nene(abandono=True)
    procesar_nacimiento()

# Funcion de movimiento aleatorio
def moverse():
  
    global mirando

    rnd = urandom.randint(0, 300)
    
    lim_der = 105
    
    if mascotas:
        limite_der =  sprt_mascota.posX

    # Mirando a la izquierda
    if mirando == "izquierda":
        # seguir a la izquierda
        if rnd <= 20:
            if nene.posX > 29:
                nene.mover_x(-1)
                mirando = "izquierda"
            else:
                nene.mover_x(1)
                mirando = "derecha"
            return
        
        # cambiar a derecha
        elif rnd <= 27:
            if nene.posX + nene.ancho < lim_der:
                nene.mover_x(1)
                mirando = "derecha"
            else:
                nene.mover_x(-1)
                mirando = "izquierda"
            return 
    # Mirando a la derecha
    else: 
        # seguir a la derecha
        if rnd <= 20:
            if nene.posX + nene.ancho < lim_der:
                nene.mover_x(1)
                mirando = "derecha"
            else:
                nene.mover_x(-1)
                mirando = "izquierda"
            return
        # cambiar a izquierda
        elif rnd <= 27:
            if nene.posX > 29:
                nene.mover_x(-1)
                mirando = "izquierda"
            else:
                nene.mover_x(1)
                mirando = "derecha"
            return
    
    rnd = urandom.randint(0, 300)

    # moverse hacia arriba
    if rnd <= 3:
        if nene.posY > 54 - nene.alto:
            nene.mover_y(-1)
    # moverse hacia abajo
    elif rnd <= 6:
        if nene.posY + nene.alto < 64:
            nene.mover_y(1)
            

# Animacion de nacer
def animacion_nacimiento():
    oled.fill(0)
    fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
    fbuf.rect(0, 0, 128, 64, 1)
    oled.blit(fbuf, 0, 0)
    sprt_huevo = Sprite("huevo0", 39, 2)
    sprt_huevo.draw(oled)
    show()
    sleep(2)
    sprt_huevo = Animado("huevo", 39, 2, 4, 250)
    final_an = ticks_ms() + 5000
    while ticks_diff(final_an, ticks_ms()) >= 0:
        sonido.play_huevo()
        oled.fill(0)
        fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
        fbuf.rect(0, 0, 128, 64, 1)
        oled.blit(fbuf, 0, 0)
        sprt_huevo.draw(oled)
        sprt_huevo.mover_x(urandom.randint(-2,2))
        show()
        sleep(0.2)
    sonido.play_acierto()
    parpadear(2)
    sprt_huevo = Sprite("huevo0", sprt_huevo.posX, 2)
    sprt_huevo.draw(oled)
    show()
    sleep(2)
    for i in range(4):
        sonido.play_dar()
        oled.fill(0)
        fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
        fbuf.rect(0, 0, 128, 64, 1)
        oled.blit(fbuf, 0, 0)
        sprt_huevo.cambiar_sprite("huevo_r" + str(i), sprt_huevo.posX, 2)
        sprt_huevo.draw(oled)
        show()
        sleep(1.5)
        
    sonido.play_acierto()
        
    parpadear(2)
    nene.animacion_feliz(oled)
    sleep(1.5)

# Animacion comer
def animacion_comer():
    sonido.play_dar()
    # Comida cayendo
    sprt_comida = Animado("comida", int(nene.posX + nene.ancho/2 - 2), 0, 3, 25)
    while sprt_comida.posY <= nene.posY:
        oled.fill_rect(sprt_comida.posX, 0, sprt_comida.ancho, sprt_comida.posY , 0)
        sprt_comida.draw(oled)
        show()
        sprt_comida.mover_y(1)
        sleep(0.025)

    # Reaccion del nene (triste si se atiborra o le toca tomate)
    comidas_posibles = ["Almondingas", "Cuscus", "Espaguetis", "Empaguesas", "Fresitas", "Tomate",
                        "Burgui", "Arros", "Malta", "Patatas", "Cosido", "Tartita", "Toltilla", "Poio",
                        "Tacos", "Burritos", "Filipinos", "Helao", "Vainilla", "Caca", "Carbonara",
                        "Pasta", "Pipsa", "Melon", "Atun", "Choriso", "Morsilla", "T.Queso", "Choco",
                        "Verduras", "Lechita", "Sobrasada", "Cerveza", "Pescaito", "Bravas", "Mansana",
                        "Keso", "Tetas", "Humanos", "Mais", "Pasta", "Arros.B", "Webos", "Cocretas", "KrspKrm",
                        "Cominos", "Lasania", "Churros", "Sandia", "Pieses", "Piedras"]
    rng_comida = comidas_posibles[urandom.randint(0, len(comidas_posibles) - 1)]

    if estatus.llenito > 76 or rng_comida == "Tomate":
        nene.animacion_triste(oled)
    else:
        nene.animacion_feliz(oled)
    
    # Mensaje aleatorio de la comida seleccionada
    
    fbuf = framebuf.FrameBuffer(bytearray(118 * 40 * 1), 118, 40, framebuf.MONO_HLSB)
    fbuf.rect(0, 0, 118, 40, 1)
   
    if rng_comida == "Tomate":
        fbuf.text(f"Ewwww!!!", 10, 8)
        fbuf.text(f"{rng_comida}!!", 10, 25)
    else:
        if estatus.llenito > 76:
            if inventario["nutella"] and urandom.randint(1,3) == 3:
                fbuf.text(f"{rng_comida}...", 10, 8)
                fbuf.text("con nutella...", 10, 25)
            else:
                fbuf.text(f"Hmmm...", 10, 8)
                fbuf.text(f"{rng_comida}...", 10, 25)
        else:
            if inventario["nutella"] and urandom.randint(1,3) == 3:
                fbuf.text(f"{rng_comida}!", 10, 8)
                fbuf.text("con nutella!!!", 10, 25)
            else:
                fbuf.text(f"Yupii!", 10, 8)
                fbuf.text(f"{rng_comida}!", 10, 25)
    oled.blit(fbuf, 5, 5)

    # enseñamos y dejamos pasar frames
    show()
    sleep(1.5)
    
# Animacion comer
def animacion_caramelo():
    # Caramelo cayendo
    sprt_caramelo = Sprite("caramelo", int(nene.posX + nene.ancho/2 - 4), 0)
    while sprt_caramelo.posY <= nene.posY:
        oled.fill_rect(sprt_caramelo.posX, 0, sprt_caramelo.ancho, sprt_caramelo.posY , 0)
        sprt_caramelo.draw(oled)
        show()
        sprt_caramelo.mover_y(1)
        sleep(0.025)

    # Reaccion del nene
    nene.animacion_feliz(oled)
    
    # Mensaje de felisidas
    mensaje("Bieeen!!!", "Caramelito!!", 1.5)
    
# Animacion limpiar
def animacion_limpiar():
    sonido.play_barrer()
    sprt_limpiar = Animado("limpiar", 105, 48, 3, 200)
    for i in range(60):
        sprt_limpiar.draw(oled)
        show()
        sleep(0.01)
        
    oled.fill_rect(105, 48, 16, 16, 0)
    nene.animacion_feliz(oled)

# Animacion curar
def animacion_curar():
    sonido.play_dar()
    # pildora cayendo
    sprt_pildora = Sprite("pildora", int(nene.posX + nene.ancho/2 - 4), 0)
    while sprt_pildora.posY <= nene.posY:
        oled.fill_rect(sprt_pildora.posX, 0, sprt_pildora.ancho, sprt_pildora.posY , 0)
        sprt_pildora.draw(oled)
        show()
        sprt_pildora.mover_y(1)
        sleep(0.025)
   
# MAIN
def main():
    
    global fase_actual
    global ultima_recuperacion
    global juego_pts1
    global juego_pts2
    global sprt_mascota
    global mascota_activa
    global contador_caricias
    global sensor_presionado
    
    ultima_mascota = ticks_ms()
    ultima_indisp = ticks_ms()
    mascota_activa = False
    mascota_elegida = "caca!!!"
    index_elegir_tienda = 0
    
    data_mangr = DataManager()
    data_mangr.cargar()
    
    if not data_mangr.get("empezado"):
        procesar_nacimiento()
    else:
        cargar_datos(data_mangr)
        oled.fill(0)
        nene.animacion_feliz(oled)
        
    encender_o_apagar_sonido = False
    estatus.actualizar_led()
    
    # Bucle principal
    while True:

        # ----------  FASE NORMAL ----------
        if fases_juego[fase_actual] == "normal":
            # limpiar pantalla
            oled.fill(0)
            print("")
            
            # dibujamos lo estático
            # Ajustamos la posicion del nene si está chocando con mascota !!! ola nerea te amo jajja viste meti a pitupinga en el juego mola
            if nene.posX + nene.ancho > sprt_mascota.posX and mascotas:
                    nene.mover_a(sprt_mascota.posX - nene.ancho, nene.posY)
                    nene.ajustar_accesorio()
            nene.draw(oled)
            sprt_casa.draw(oled)
            accion.draw(oled)

            # si hay sprites extra los dibujamos
            if estatus.caca:
                sprt_caquita.draw(oled)
            if estatus.enfermo:
                sprt_enfermedad.draw(oled)
            if evento_atencion.activo:
                sprt_atencion.draw(oled)
            if evento_mimos.activo:
                sprt_mimos.draw(oled)
            if evento_carta.activo:
                sprt_carta_ev.draw(oled)
            if evento_evolucion.activo:
                sprt_estrella.draw(oled)
                
            # Si está pitupinga la procesamos (judicialmente) (u otras mascotas)
            if mascota_activa:
                sprt_mascota.draw(oled)
                if urandom.randint(0, 350) < 1:
                    procesar_mascota(mascota_elegida)
                if not mascota_elegida == "pikmin":
                    if urandom.randint(0, 300) < 20:
                        direccion = urandom.randint(0,2)
                        if direccion == 0 and sprt_mascota.posX > nene.posX + nene.ancho + 1:
                            sprt_mascota.mover_x(-1)
                        elif direccion == 1 and sprt_mascota.posX + sprt_mascota.ancho < sprt_caquita.posX - 1:
                            sprt_mascota.mover_x(1)
                if ticks_diff(ticks_ms(), ultima_mascota) >= 300000: 
                    mascota_activa = False
                    nene.animacion_feliz(oled)
                    sonido.play_evolucion()

            # Procesamos que el nene pueda estar indispuesto
            if estatus.indispuesto and ticks_diff(ticks_ms(), ultima_indisp) >= 430000:
                nene.animacion_triste(oled)
                mensaje(f"{nene.nombre} se", "ha calmado", 2)
                estatus.indispuesto = False

            # procesamos las entradas
            if boton_a.is_pressed:
                sonido.play_toggle()
                accion.avanzar_index()
            if boton_b.is_pressed:
                sonido.play_dar()
                procesar_accion(accion.get_accion())
            if boton_c.is_pressed:
                if evento_atencion.activo:
                    procesar_atencion_castigo()
                elif evento_mimos.activo:
                    procesar_mimos_castigo()
                elif evento_carta.activo:
                    procesar_carta()
                elif evento_evolucion.activo:
                    if estatus.fase == "Adulto":
                        procesar_despedida()
                    else:
                        procesar_evolucion()
            
            if boton_a.down and boton_c.down:
                if not encender_o_apagar_sonido:
                    encender_o_apagar_sonido = True
                    sonido.bajar_o_subir_volumen()
            else:
                encender_o_apagar_sonido = False
                        

            # procesamos eventos y cambios nuevos
            ahora = ticks_ms()
            for evento in eventos:
                if (evento.activo and (evento.nombre == "ev_evolucion" or evento.nombre == "ev_atencion" or evento.nombre == "ev_mimos" or evento.nombre == "ev_carta")) or estatus.enfermo:
                    led_rgb.value = (0, 0, 1)
                # Si el evento no esta activo miramos si han pasado los ticks suficientes para activarse
                if not evento.activo:
                    if ticks_diff(ahora, evento.siguiente) >= 0:
                        # Si han pasado, procesamos dicho evento 
                        print(f"{evento.nombre} se ha invocado")
                        procesar_evento(evento.nombre)
                # Si el evento esta activo miramos si ha expirado
                elif evento.expirable:
                    if ticks_diff(ahora, evento.expira_en) >= 0:
                        # Si ha expirado, procesamos las consecuencias
                        print(f"{evento.nombre} ha expirado")
                        procesar_expirar(evento.nombre)
                
            
            # procesamos eventos aleatorios
            # Probabilidad de enfermarse
            if inventario["pastilla"]:
                if urandom.randint(0, 30000) <= prob_enfermar and not estatus.enfermo:
                    procesar_enfermar()
            else:
                if urandom.randint(0, 22000) <= prob_enfermar and not estatus.enfermo:
                    procesar_enfermar()
            # Probabilidad de reir
            if urandom.randint(0, 10000) <= 1 and estatus.felicidad > 65:
               nene.animacion_feliz(oled)
            # Probabilidad de ponerse indispuesto
            factor = 1.21
            if estatus.fase == "Bebe":
                factor = 1.09
            tirada_indisp = urandom.randint(0, 330000)
            if estatus.disciplina <= 70 and not estatus.indispuesto:
                prob_indsp = int((70 - estatus.disciplina) ** factor)
                if tirada_indisp < prob_indsp:
                    ultima_indisp = ticks_ms()
                    procesar_indisp()
            # Probabilidad de moverse
            moverse()
            # Probabilidad de mascota
            if not mascota_activa and mascotas and urandom.randint(0, 13000) <= 1: 
                mascota_elegida = mascotas[urandom.randint(0, len(mascotas) - 1)]
                if mascota_elegida == "pikmin":
                    sprt_mascota = Animado(mascota_elegida, 80, 39, 4, 120, ciclo=True)
                else:
                    sprt_mascota = Animado(mascota_elegida, 80, 39, 4, 90)
                mascota_activa = True
                ultima_mascota = ticks_ms()
                nene.animacion_feliz(oled)
                sonido.play_evolucion()
            

            # enseñamos y dejamos pasar frames
            show()
            sleep(0.07)
        
        # ----------  FASE DE DORMIR ----------
        elif fases_juego[fase_actual] == "durmiendo":
            # limpiar pantalla
            oled.fill(0)
            print("")
            print(estatus.energia)
            # dibujamos lo estático
            sprt_casa.draw(oled)
            sprt_zzz.draw(oled)
        
            # procesamos las entradas
            if boton_a.is_pressed and estatus.energia > 40:
                sonido.play_evolucion()
                fase_actual = 1
                estatus.actualizar_led()
                if inventario["lego"]:
                    sprt_casa.cambiar_sprite("casa_lego", 5, 32)
                else:
                    sprt_casa.cambiar_sprite("casa", 5, 32)
            if boton_b.is_pressed and estatus.energia > 40:
                sonido.play_evolucion()
                fase_actual = 1
                estatus.actualizar_led()
                if inventario["lego"]:
                    sprt_casa.cambiar_sprite("casa_lego", 5, 32)
                else:
                    sprt_casa.cambiar_sprite("casa", 5, 32)
            if boton_c.is_pressed and estatus.energia > 40:
                sonido.play_evolucion()
                fase_actual = 1
                estatus.actualizar_led()
                if inventario["lego"]:
                    sprt_casa.cambiar_sprite("casa_lego", 5, 32)
                else:
                    sprt_casa.cambiar_sprite("casa", 5, 32)
            
            if estatus.energia == 100:
                sonido.play_evolucion()
                fase_actual = 1
                estatus.actualizar_led()
                if inventario["lego"]:
                    sprt_casa.cambiar_sprite("casa_lego", 5, 32)
                else:
                    sprt_casa.cambiar_sprite("casa", 5, 32)
            
            # Retrasamos los eventos
            for evento in eventos:
                if not evento.nombre == "ev_evolucion":
                    evento.esperar(98)
                    
            ultima_mascota += 98
            
            # El nene recupera energia
            ahora = ticks_ms()
            if ticks_diff(ahora, ultima_recuperacion) >= 9700:
                sonido.play_dar()
                if inventario["lego"]:
                    estatus.cambio_energia(2)
                else:
                    estatus.cambio_energia(1)
                ultima_recuperacion = ahora     
                
            # enseñamos y dejamos pasar frames
            show()
            sleep(0.07)

        # ----------  FASE DE ELEGIR MINIJUEGO --------
        elif fases_juego[fase_actual] == "elegir_minijuego":
            # limpiar pantalla
            oled.fill(0)

            # dibujamos
            fbuf1 = framebuf.FrameBuffer(bytearray(64 * 8), 64, 8, framebuf.MONO_HLSB)
            fbuf1.text("A jogar!", 4, 0, 1)
            oled.blit(fbuf1, 59, 9)  

            nombre_juego = minijuegos.get_minijuego()["nombre"]
            fbuf2 = framebuf.FrameBuffer(bytearray(128 * 8), 128, 8, framebuf.MONO_HLSB)
            fbuf2.text(nombre_juego, 0, 0, 1)
            oled.blit(fbuf2, 15, 51)

            minijuegos.draw(oled)
            nene.mover_a(90-int(nene.ancho/2), 60 - nene.alto)
            nene.ajustar_accesorio()
            nene.draw(oled)
        
            # Retrasamos los eventos
            for evento in eventos:
                evento.esperar(75)
        
            # procesamos las entradas
            if boton_a.is_pressed:
                sonido.play_toggle()
                minijuegos.avanzar_index()
            if boton_b.is_pressed:
                nene.animacion_feliz(oled)
                fase_actual = 3
            if boton_c.is_pressed:
                nene.mover_a(40, 64 - nene.alto)
                nene.ajustar_accesorio()
                sonido.play_error()
                estatus.actualizar_led()
                fase_actual = 1
        
            # enseñamos y dejamos pasar frames
            show()
            sleep(0.07)
        
        # ----------  FASE DE JUGAR ----------
        elif fases_juego[fase_actual] == "jugando":
            led_rgb.pulse(colors=((1, 0, 0), (0, 1, 0), (0, 0, 1)), fps=10)
            
            # Juego de caracol, cabra, medusa
            if minijuegos.get_minijuego_name() == "C.C.M":
                minijuegos.minijuego_ccm(oled, boton_a, boton_b, boton_c, sonido, estatus, inventario, sprt_casa,
                       procesar_ganar=procesar_ganar, procesar_perder=procesar_perder, procesar_dormir=procesar_dormir, show=show)
                if fases_juego[fase_actual] == "jugando":
                    fase_actual = 1
                    
            # Juego de memoria
            elif minijuegos.get_minijuego_name() == "Cartas":
                minijuegos.minijuego_memoria(oled, boton_a, boton_b, boton_c, sonido, estatus, inventario, sprt_carta, show, procesar_dormir, final_cartas, parpadear)
                if fases_juego[fase_actual] == "jugando":
                    fase_actual = 1
            
            # Juego de pintar
            elif minijuegos.get_minijuego()["nombre"] == "Pintar":
                minijuegos.minijuego_pintar(oled, boton_a, boton_b, boton_c, sonido, estatus, inventario, nene, led_rgb, mensaje, show, procesar_dormir, final_cartas, parpadear)
                if fases_juego[fase_actual] == "jugando":
                    fase_actual = 1
                
            # Juego de cocinar
            elif minijuegos.get_minijuego()["nombre"] == "Cocina":
                minijuegos.minijuego_cocina(oled, boton_a, boton_b, boton_c, sonido, estatus, inventario, nene, led_rgb, mensaje, show, procesar_dormir, final_cocina, parpadear, eventos, ultima_mascota)
                if fases_juego[fase_actual] == "jugando":
                    fase_actual = 1
                        
        
        # ----------  FASE DE ELEGIR TIENDA ----------
        elif fases_juego[fase_actual] == "elegir_tienda":
            
            # Sprite de flechita
            sprt_flechita = Sprite("flechita", 85, 23 + 12*index_elegir_tienda)
            
            # limpiar pantalla
            oled.fill(0)

            # escribir apartados y dibujar la flechita
            fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
            fbuf.rect(0, 0, 128, 64, 1)
            fbuf.text("Apartados:", 24, 7)
            fbuf.text("Articulos", 8, 23)
            fbuf.text("Mejoras", 8, 35)
            fbuf.text("Ropa", 8, 47)
            oled.blit(fbuf, 0, 0)
            
            sprt_flechita.draw(oled)
            
            # Retrasamos los eventos
            for evento in eventos:
                evento.esperar(75)
            
            # procesamos las entradas
            if boton_a.is_pressed:
                sonido.play_toggle()
                index_elegir_tienda += 1
                if index_elegir_tienda > 2:
                    index_elegir_tienda = 0
            if boton_b.is_pressed:
                sonido.play_acierto()
                tienda.set_apartado(index_elegir_tienda)
                fase_actual = 4
            if boton_c.is_pressed:
                sonido.play_error()
                estatus.actualizar_led()
                fase_actual = 1
            
            # enseñamos y dejamos pasar frames
            show()
            sleep(0.07)
            
        
        # ----------  FASE DE TIENDA ----------
        elif fases_juego[fase_actual] == "tienda":
            
            # limpiar pantalla
            oled.fill(0)

            # escribir dineros y dibujar item
            fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
            fbuf.rect(0, 0, 128, 64, 1)
            fbuf.text("Oro:", 90, 15)
            precio = tienda.get_item()["precio"]
            fbuf.text(f"{estatus.dinero}$", 99, 25)
            if not tienda.get_item()["vendido"]:
                fbuf.text(f"{precio}$", 54, 51)
            else:
                fbuf.text("SOLD!", 46, 51)
            if tienda.get_item_name() == "caramelo":
                texto_caramelos = f"{estatus.caramelos}"
                fbuf.text(texto_caramelos, 35 - len(texto_caramelos) * 8 , 6)

            oled.blit(fbuf, 0, 0)
            tienda.draw(oled)
            sprt_señor_tienda.draw(oled)
        
            # Retrasamos los eventos
            for evento in eventos:
                evento.esperar(75)
        
            # procesamos las entradas
            if boton_a.is_pressed:
                sonido.play_toggle()
                tienda.avanzar_index()
            if boton_b.is_pressed:
                procesar_compra()
            if boton_c.is_pressed:
                sonido.play_error()
                fase_actual = 9
        
            # enseñamos y dejamos pasar frames
            show()
            sleep(0.07)

        # ----------  FASE DE MIRAR EL ESTATUS ----------
        elif fases_juego[fase_actual] == "estatus":
            # limpiar pantalla
            oled.fill(0)

            # escribir stats
            fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
            fbuf.rect(0, 0, 128, 64, 1)
            fbuf.text(nene.nombre, 32, 5)
            fbuf.text(f"Felicidad: {estatus.felicidad}", 5, 17)
            fbuf.text(f"Llenito: {estatus.llenito}", 5, 29)
            fbuf.text(f"Energia: {estatus.energia}", 5, 53)
            fbuf.text(f"Disciplina: {estatus.disciplina}", 5, 41)
            oled.blit(fbuf, 0, 0)

            # procesamos las entradas
            if boton_a.is_pressed or boton_b.is_pressed or boton_c.is_pressed:
                sonido.play_dar()
                fase_actual = 1

            # enseñamos y dejamos pasar frames
            show()
            sleep(0.07)


main()

 











