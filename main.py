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
from botonPullDown import Boton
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
fases_juego = ["nacimiento", "normal", "durmiendo", "jugando", "tienda", "estatus", "guardando", "despedida", "elegir_minijuego"]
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
    "pastilla": False,
    "pitupinga": False
    
}

# Entidades principales
nene = Nene("bebe", 40, 44, sonido)
sprt_caquita = Animado("caca", 105, 48, 2, 500)
sprt_casa = Sprite("casa", 5, 32)
sprt_pitupinga = Animado("pitupinga", 80, 39, 4, 90)
sprt_enfermedad = Sprite("enfermedad", 108, 5)
sprt_atencion = Sprite("atencion", 108, 5)
sprt_mimos = Sprite("mimos", 108, 5)
sprt_carta_ev = Sprite("carta", 108, 5)
sprt_estrella = Sprite("estrella", 108, 5)
sprt_zzz = Animado("zzz", 32, 29, 4, 250)
sprt_animal_1 = Sprite("caracol", 10, 14)
sprt_animal_2 = Sprite("caracol", 86, 14)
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
    nene.inicializar()
    estatus.inicializar()
    tienda.inicializar()
    minijuego.inicializar()
    prob_enfermar = 1
    ultima_recuperacion = ticks_ms()
    sprt_casa.cambiar_sprite("casa", 5, 32)
    for item in inventario:
        inventario[item] = False
    for evento in eventos:
        evento.desactivar()
        evento.actualizar_siguiente()
        
# Carga los datos
def cargar_datos(data_manager):
    if data_manager.get("sonidos"):
        sonido.encender()
    else:
        sonido.apagar()
    data_manager.load_estatus(estatus)
    data_manager.load_tienda(tienda, inventario)
    data_manager.load_nene(nene)
    for evento in eventos:
        evento.desactivar()
        evento.actualizar_siguiente()
    evento_evolucion.set_siguiente(data_manager.get("tick_evolucion") + ticks_ms())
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
    data_manager.guardar()
    

# Procesar la accion elegida
def procesar_accion(accion_elegida):
    global fase_actual

    if estatus.indispuesto and (accion_elegida == "accion_comer" or accion_elegida == "accion_limpiar"
                                or accion_elegida == "accion_medicina" or accion_elegida == "accion_jugar"):
        sonido.play_error()
        nene.animacion_triste(oled)
        mensaje(f"{nene.nombre} esta", "rebelde...", 2)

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
        fase_actual = 4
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
        if estatus.llenito >= 75:
            if inventario["nutella"] and urandom.randint(0, 100) < 60:
                estatus.cambio_atiborrado(1)
            estatus.cambio_atiborrado(1)
            estatus.cambio_felicidad(urandom.randint(-4,-2))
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
        estatus.cambio_energia(urandom.randint(-9, -5))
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
    inc_dinero = urandom.randint(3, 5)
    fbuf = framebuf.FrameBuffer(bytearray(24), 24, 8, framebuf.MONO_HLSB)
    fbuf.text(f"+{inc_dinero}$", 0, 0)
    oled.blit(fbuf, 94, 15)
    nene.mover_a(40, 64 - nene.alto)
    nene.ajustar_accesorio()
    nene.animacion_triste(oled)
    nene.animacion_triste(oled)
    estatus.cambio_disciplina(urandom.randint(1, 3))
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
    estatus.cambio_disciplina(urandom.randint(-2, 0))
    estatus.cambio_felicidad(urandom.randint(3, 5))
    estatus.cambio_dinero(inc_dinero)
    
# Procesar el final del juego de las cartas():
def final_cartas(ronda):
    sprt_casa.draw(oled)
    inc_dinero = urandom.randint(ronda - 1, ronda)
    fbuf = framebuf.FrameBuffer(bytearray(24), 24, 8, framebuf.MONO_HLSB)
    fbuf.text(f"+{inc_dinero}$", 0, 0)
    oled.blit(fbuf, 94, 15)
    nene.mover_a(40, 64 - nene.alto)
    nene.ajustar_accesorio()
    if inc_dinero > 6:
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
        estatus.cambio_felicidad(urandom.randint(7, 11))
        estatus.cambio_disciplina(urandom.randint(-5, -2))
        estatus.cambio_caramelos(-1)
        estatus.cambio_mimado(urandom.randint(1,2))
        if estatus.indispuesto:
            mensaje(f"{nene.nombre} se", "ha calmado", 2)
            nene.animacion_feliz(oled)
    else:
        nene.animacion_triste(oled)
        mensaje("Jolines :(", "No quedan...", 1.5)
    
# Procesar los efectos de cacar
def procesar_cacar():
    global prob_enfermar
    prob_enfermar = 18
    estatus.cambio_felicidad(urandom.randint(-2, -1))
    nene.animacion_triste(oled)
    estatus.cacar()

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
        nene_carta.mover_a(25-int(nene_carta.ancho/2), 60 - nene.alto)
    else:
        nene_carta.mover_a(25-int(nene_carta.ancho/2), 41 - nene.alto)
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
    
# Procesar el acto de nacer
def procesar_nacimiento():
    led_rgb.pulse(colors=((1, 0, 0), (0, 1, 0), (0, 0, 1)), fps=10)
    inicializar()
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
    
    if inventario["pitupinga"]:
        limite_der =  sprt_pitupinga.posX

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
            
# Variables del juego
juego_animales = {
    "nada": {"gana_a": ["nada"]},
    "caracol": {"gana_a": ["medusa"]},
    "cabra": {"gana_a": ["caracol", "sal"]},
    "medusa": {"gana_a": ["cabra"]},
    "sal": {"gana_a": ["caracol", "medusa"]}
}
juego_posibles = ["nada", "caracol", "cabra", "medusa"]
juego_pts1 = 0
juego_pts2 = 0

# Inicializacion del juego
def inicializar_jugar():
    global juego_pts1
    global juego_pts2
    juego_pts1 = 0
    juego_pts2 = 0
    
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
                        "Cominos", "Lasania", "Churros", "Sandia"]
    rng_comida = comidas_posibles[urandom.randint(0, len(comidas_posibles) - 1)]

    if estatus.llenito >= 90 or rng_comida == "Tomate":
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
        if estatus.llenito >= 90:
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
    global contador_caricias
    global sensor_presionado
    
    ultima_pitupinga = ticks_ms()
    ultima_indisp = ticks_ms()
    pitupinga_activa = False
    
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
            # Ajustamos la posicion del nene si está chocando con pitupinga !!! ola nerea te amo jajja viste meti a pitupinga en el juego mola
            if nene.posX + nene.ancho > sprt_pitupinga.posX and inventario["pitupinga"]:
                    nene.mover_a(sprt_pitupinga.posX - nene.ancho, nene.posY)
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
                
            # Si está pitupinga la procesamos (judicialmente)
            if pitupinga_activa:
                sprt_pitupinga.draw(oled)
                if urandom.randint(0, 430) < 1:
                    nene.animacion_corazoncitos(oled)
                    estatus.cambio_felicidad(urandom.randint(1,4))
                if urandom.randint(0, 300) < 20:
                    direccion = urandom.randint(0,2)
                    if direccion == 0 and sprt_pitupinga.posX > nene.posX + nene.ancho + 1:
                        sprt_pitupinga.mover_x(-1)
                    elif direccion == 1 and sprt_pitupinga.posX + sprt_pitupinga.ancho < sprt_caquita.posX - 1:
                        sprt_pitupinga.mover_x(1)
                if ticks_diff(ticks_ms(), ultima_pitupinga) >= 300000:
                    pitupinga_activa = False
                    nene.animacion_feliz(oled)
                    sonido.play_evolucion()

            # Procesamos que el nene pueda estar indispuesto
            if estatus.indispuesto and ticks_diff(ticks_ms(), ultima_indisp) >= 720000:
                nene.animacion_triste(oled)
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
            tirada_indisp = urandom.randint(0, 15000)
            if estatus.disciplina < 60:
                prob_indsp = int((60 - estatus.disciplina) ** 1.07)
                if tirada_indisp < prob_indsp:
                    ultima_indisp = ticks_ms()
                    procesar_indisp()
            # Probabilidad de moverse
            moverse()
            # Probabilidad de pitupinga
            if not pitupinga_activa and inventario["pitupinga"] and urandom.randint(0,8000) <= 1:
                pitupinga_activa = True
                ultima_pitupinga = ticks_ms()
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
            if boton_a.is_pressed and estatus.energia > 50:
                sonido.play_evolucion()
                fase_actual = 1
                estatus.actualizar_led()
                if inventario["lego"]:
                    sprt_casa.cambiar_sprite("casa_lego", 5, 32)
                else:
                    sprt_casa.cambiar_sprite("casa", 5, 32)
            if boton_b.is_pressed and estatus.energia > 50:
                sonido.play_evolucion()
                fase_actual = 1
                estatus.actualizar_led()
                if inventario["lego"]:
                    sprt_casa.cambiar_sprite("casa_lego", 5, 32)
                else:
                    sprt_casa.cambiar_sprite("casa", 5, 32)
            if boton_c.is_pressed and estatus.energia > 50:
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
                    
            ultima_pitupinga += 98
            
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
                # inicializamos el juego
                inicializar_jugar()
                sal_usada = False
        
                # Bucle principal (hasta que uno gane mejor de 3)
                while juego_pts1 < 2 and juego_pts2 < 2:
                    decision_jug = "nada"
                    contador = 0
                    # Contamos hasta 3 para dejar elegir
                    sonido.play_321()
                    for i in range(30):
                        
                        # limpiar pantalla
                        oled.fill(0)
                        # dibujar margen
                        fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                        fbuf.rect(0, 0, 128, 64, 1)
                        # Comprobamos si ha pasado un segundo
                        contador = 3 - (i // 10)
                        # Enseñamos el tiempo restante
                        fbuf.text(f"{contador}!!!", 48, 28)
                        oled.blit(fbuf, 0, 0)
                
                        # Leemos la decision del jugador
                        if boton_a.is_pressed:
                            if decision_jug == "caracol" and not sal_usada and inventario["sal"]:
                                decision_jug = "sal"
                            else:
                                decision_jug = "caracol"
                        if boton_b.is_pressed:
                            if decision_jug == "cabra" and not sal_usada and inventario["sal"]:
                                decision_jug = "sal"
                            else:
                                decision_jug = "cabra"
                        if boton_c.is_pressed:
                            if decision_jug == "medusa" and not sal_usada and inventario["sal"]:
                                decision_jug = "sal"
                            else:
                                decision_jug = "medusa"
                    
                        # enseñamos y dejamos pasar frames
                        show()
                        sleep(0.07)
                
                    # Elegimos la decision del nene y desactivamos la sal si la ha elegido el jugador
                    decision_nene = juego_posibles[urandom.randint(1, 3)]
                    if decision_jug == "sal":
                        sal_usada = True
                    # limpiar pantalla
                    oled.fill(0)
                    # dibujar margen
                    fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                    fbuf.rect(0, 0, 128, 64, 1)
                    oled.blit(fbuf, 0, 0)
            
                    # dibujamos los animales decididos
                    if not decision_jug == "nada":
                        sprt_animal_1.cambiar_sprite(decision_jug, 13, 14)
                        sprt_animal_1.draw(oled)
                    sprt_animal_2.cambiar_sprite(decision_nene, 83, 14)
                    sprt_animal_2.draw(oled)
            
                    # Escrbimos el VS.
                    fbuf = framebuf.FrameBuffer(bytearray(24), 24, 8, framebuf.MONO_HLSB)
                    fbuf.text("VS", 0, 0)
                    oled.blit(fbuf, 59, 28)
            
                    # Comprobamos a ver quien ha ganado
                    if decision_nene in juego_animales[decision_jug]["gana_a"]:
                        sonido.play_acierto()
                        juego_pts1 += 1
                    elif decision_jug in juego_animales[decision_nene]["gana_a"]  or decision_jug == "nada":
                        sonido.play_error()
                        juego_pts2 += 1
                    show()
                    sleep(2)
            
                    # Enseñamos quien gana
                    oled.fill(0)
                    fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                    fbuf.rect(0, 0, 128, 64, 1)
                    fbuf.text(f"{juego_pts1} - {juego_pts2}", 44, 28)
                    oled.blit(fbuf, 0, 0)
                    show()
                    sleep(1.5)
            
                # Terminar el juego
                oled.fill(0)
                sprt_casa.draw(oled)
                fase_actual = 1
                estatus.actualizar_led()
                if juego_pts1 == 2:
                    if estatus.energia < 15:
                        procesar_dormir()
                    procesar_ganar()
                else:
                    if estatus.energia < 15:
                        procesar_dormir()
                    procesar_perder()
                    
            # Juego de memoria
            elif minijuegos.get_minijuego_name() == "Cartas":
                # Inicializamos el juego
                ronda = 3
                derrota = False
                # Contamos hasta 3
                while not derrota:
                    sonido.play_321()
                    for i in range(30):
                        
                        # limpiar pantalla
                        oled.fill(0)
                        # dibujar margen
                        fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                        fbuf.rect(0, 0, 128, 64, 1)
                        # Comprobamos si ha pasado un segundo
                        contador = 3 - (i // 10)
                        # Enseñamos el tiempo restante
                        fbuf.text(f"{contador}!!!", 48, 28)
                        oled.blit(fbuf, 0, 0)
                        # enseñamos y dejamos pasar frames
                        show()
                        sleep(0.07)
                    # Inicializamos la lista de cartas
                    lista_cartas = []
                    # Mostramos las cartas a memorizar
                    for i in range(ronda):
                        sal_usada = False
                        # limpiar pantalla
                        oled.fill(0)
                        # dibujar margen
                        fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                        fbuf.rect(0, 0, 128, 64, 1)
                        oled.blit(fbuf, 0, 0)
                        # enseñamos y dejamos pasar frames
                        show()
                        sleep(0.4)
                        # dibujar carta
                        sprt_carta.draw(oled)
                        # Seleccionamos aleatoriamente la carta a mostrar
                        eleccion = urandom.randint(1, 3)
                        # dibujamos eleccion
                        sprt_animal_1.cambiar_sprite(juego_posibles[eleccion], 46, 12)
                        sprt_animal_1.draw(oled)
                        # Añadimos la eleccion al array
                        lista_cartas.append(eleccion)
                        # enseñamos y dejamos pasar frames
                        show()
                        if ronda < 8:
                            sleep(1.05)
                        elif ronda < 10:
                            sleep(0.95)
                        else:
                            sleep(0.75)
                        # limpiar pantalla
                        oled.fill(0)
                        # dibujar margen
                        fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                        fbuf.rect(0, 0, 128, 64, 1)
                        oled.blit(fbuf, 0, 0)
                        # enseñamos y dejamos pasar frames
                        show()
                        sleep(0.4)
                    # El jugador debe introducir el patron correcto
                    i = 0
                    sal_usada = False
                    while i < ronda and not derrota:
                        # limpiar pantalla
                        oled.fill(0)
                        # dibujar margen
                        fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                        fbuf.rect(0, 0, 128, 64, 1)
                        # Enseñamos las entradas restantes
                        fbuf.text(f"{ronda-i}...", 48, 28)
                        oled.blit(fbuf, 0, 0)
                        # Leemos la entrada
                        if boton_a.is_pressed:
                            if lista_cartas[i] == 1:
                                i += 1
                            else:
                                if not sal_usada and inventario["sal"]:
                                    parpadear(1)
                                    sal_usada = True
                                else:
                                    derrota = True
                        if boton_b.is_pressed:
                            if lista_cartas[i] == 2:
                                i += 1
                            else:
                                if not sal_usada and inventario["sal"]:
                                    parpadear(1)
                                    sal_usada = True
                                else:
                                    derrota = True
                        if boton_c.is_pressed:
                            if lista_cartas[i] == 3:
                                i += 1
                            else:
                                if not sal_usada and inventario["sal"]:
                                    parpadear(1)
                                    sal_usada = True
                                else:
                                    derrota = True
                        if derrota:
                            sonido.play_error()
                            parpadear(3)
                        # enseñamos y dejamos pasar frames
                        show()
                        sleep(0.07)
                    # Comprobamos si el jugador ha fallado o no
                    if derrota:
                        fase_actual = 1
                        oled.fill(0)
                        estatus.actualizar_led()
                        if estatus.energia < 15:
                            procesar_dormir()
                        final_cartas(ronda - 2)
                    else:
                        sonido.play_acierto()
                        parpadear(5)
                        ronda += 1
        
            elif minijuegos.get_minijuego()["nombre"] == "Pintar":
                derrota = False
                ronda = 1
                sprt_lienzo = Animado("lienzo", 86, 13, 4, 200)
                nene.mover_a(50-int(nene.ancho/2), 60- nene.alto)
                nene.ajustar_accesorio()
                # Diccionario de colores
                paleta_vistosa = [
                    (10,0,0), (0,10,0), (0,0,10),
                    (10,10,0), (10,0,10), (0,10,10),
                    (10,4,0), (10,0,4), (8,0,10), (0,8,10),
                    (10,6,0), (8,8,0), (0,10,4), (10,2,6),
                    (6,2,10), (2,10,8), (8,10,2), (10,4,8),
                    (6,0,10), (10,8,2), (4,8,10), (2,10,6),
                    (10,2,4), (10,10,10)
                ]
                paleta_vistosa_dict = {color: False for color in paleta_vistosa}
                while not derrota:
                    # limpiar pantalla
                    oled.fill(0)
                    sonido.play_barrer()
                    # Generamos el color aleatorio que no haya sido elegido antes
                    R, G, B = paleta_vistosa[urandom.randint(0, len(paleta_vistosa)-1)]
                    while ((paleta_vistosa_dict[(R,G,B)])):
                        R, G, B = paleta_vistosa[urandom.randint(0, len(paleta_vistosa)-1)]
                    paleta_vistosa_dict[(R,G,B)] = True
                    led_rgb.color = (R*25, G*25, B*25)
                    # Mensaje y reseteamos el led
                    mensaje("Reproduce", "el color!", 5, volum=False)
                    led_rgb.color = (0,0,0)
                    # Cogemos los ticks de ese momento
                    r_jug = 0
                    g_jug = 0
                    b_jug = 0
                    comienzo_pintar = ticks_ms()
                    sonido.play_10()
                    while ticks_diff(ticks_ms(), comienzo_pintar) < 10000:
                        # dibujar margen
                        fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                        fbuf.rect(0, 0, 128, 64, 1)
                        oled.blit(fbuf, 0, 0)
                        # dibujar sprites
                        sprt_lienzo.draw(oled)
                        nene.draw(oled)
                        # movimiento del nene
                        if urandom.randint(0, 200) < 23:
                            nene.mover_x(urandom.randint(-1,1))
                        # leemos las entradas
                        if boton_a.is_pressed:
                            r_jug = min(r_jug + 1, 10)
                            led_rgb.color = (r_jug*25,g_jug*25,b_jug*25)
                        if boton_b.is_pressed:
                            g_jug = min(g_jug + 1, 10)
                            led_rgb.color = (r_jug*25,g_jug*25,b_jug*25)
                        if boton_c.is_pressed:
                            b_jug = min(b_jug + 1, 10)
                            led_rgb.color = (r_jug*25,g_jug*25,b_jug*25)
                        show()
                        sleep(0.07)
                    parpadear(5)
                    led_rgb.color = (r_jug*25,g_jug*25,b_jug*25)
                    sonido.play_dar()
                    sleep(0.7)
                    led_rgb.color = (0,0,0)
                    sleep(0.4)
                    led_rgb.color = (R*25, G*25, B*25)
                    sonido.play_dar()
                    sleep(0.7)
                    led_rgb.color = (0,0,0)
                    sleep(0.4)
                    led_rgb.color = (r_jug*25,g_jug*25,b_jug*25)
                    sonido.play_dar()
                    sleep(0.7)
                    led_rgb.color = (0,0,0)
                    sleep(0.4)
                    led_rgb.color = (R*25, G*25, B*25)
                    sonido.play_dar()
                    sleep(0.7)
                    # Comprobamos si el jugador se ha acercado
                    diferencia = ((R - r_jug)**2 + (G - g_jug)**2 + (B - b_jug)**2)**0.5
                    if diferencia <= 3:
                        nene.animacion_feliz(oled)
                    else:
                        derrota = True
                        nene.animacion_triste(oled)
                        
                    if all(paleta_vistosa_dict.values()):
                        parpadear(5)
                        sonido.play_evolucion()
                        mensaje("Has superado", "el arcoiris!", 2, volum=False)
                        derrota = True
                        
                    if derrota :
                        fase_actual = 1
                        oled.fill(0)
                        estatus.actualizar_led()
                        if estatus.energia < 15:
                            procesar_dormir()
                        final_cartas(ronda)
                    else:
                        sonido.play_acierto()
                        parpadear(5)
                        ronda += 1
                        
        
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
                estatus.actualizar_led()
                fase_actual = 1
        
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

 





