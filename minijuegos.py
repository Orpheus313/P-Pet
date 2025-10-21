from sprite import Sprite
import framebuf
from time import sleep, ticks_ms, ticks_diff
from sonido import Sonido
from animado import Animado
from evento import Evento
from picozero import RGBLED
from estatus import Estatus
from ssd1306 import SSD1306_I2C
import urandom
from botonPullDown import Boton

minijuegos = {    
    "CCM": {"disponible": True, "img": "ccm", "nombre": "C.C.M"},
    "cartas": {"disponible": False, "img": "item_cartas", "nombre": "Cartas"},
    "pintura": {"disponible": False, "img": "item_pintura", "nombre": "Pintar"},
    "cacerola": {"disponible": False, "img": "item_cacerola", "nombre": "Cocina"}
    }

minijuegos_posibles = ["CCM", "cartas", "pintura", "cacerola"]

class Minijuegos:

    dibujo = None
    index = 0   

    def __init__(self):
        self.dibujo = Sprite("ccm", 15, 5)
        
    def inicializar(self):
        self.index = 0
        for it in minijuegos:
            minijuegos[it]["disponible"] = False
        minijuegos["CCM"]["disponible"] = True
        self.dibujo.cambiar_sprite(minijuegos[minijuegos_posibles[0]]["img"], 15, 5)
        

    def avanzar_index(self):
        self.index += 1
        if self.index >= len(minijuegos_posibles):
            self.index = 0

        while not minijuegos[minijuegos_posibles[self.index]]["disponible"]:
            self.index += 1
            if self.index >= len(minijuegos_posibles):
                self.index = 0

        self.dibujo.cambiar_sprite(minijuegos[minijuegos_posibles[self.index]]["img"], 15, 5)

    def draw(self, oled):
        self.dibujo.draw(oled)

    def get_minijuego(self):
        return minijuegos[minijuegos_posibles[self.index]]
    
    def get_minijuego_name(self):
        return minijuegos[minijuegos_posibles[self.index]]["nombre"]
    
    def set_disponible(self, it, b):
        minijuegos[it]["disponible"] = b
        
    def get_minijuegos(self):
        return minijuegos
    
    def minijuego_ccm(self, oled, boton_a, boton_b, boton_c, sonido, estatus, inventario, sprt_casa, procesar_ganar, procesar_perder, procesar_dormir, show):
        juego_pts1 = 0
        juego_pts2 = 0
        sprt_animal_1 = Sprite("caracol", 10, 14)
        sprt_animal_2 = Sprite("caracol", 86, 14)
        juego_animales = {
            "nada": {"gana_a": ["nada"]},
            "caracol": {"gana_a": ["medusa"]},
            "cabra": {"gana_a": ["caracol", "sal"]},
            "medusa": {"gana_a": ["cabra"]},
            "sal": {"gana_a": ["caracol", "medusa"]}
        }
        juego_posibles = ["nada", "caracol", "cabra", "medusa"]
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
            if decision_jug != "nada":
                sprt_animal_1.cambiar_sprite(decision_jug, 13, 14)
                sprt_animal_1.draw(oled)
            sprt_animal_2.cambiar_sprite(decision_nene, 83, 14)
            sprt_animal_2.draw(oled)

            # Escribimos el VS.
            fbuf = framebuf.FrameBuffer(bytearray(24), 24, 8, framebuf.MONO_HLSB)
            fbuf.text("VS", 0, 0)
            oled.blit(fbuf, 59, 28)

            # Comprobamos a ver quien ha ganado
            if decision_nene in juego_animales[decision_jug]["gana_a"]:
                sonido.play_acierto()
                juego_pts1 += 1
            elif decision_jug in juego_animales[decision_nene]["gana_a"] or decision_jug == "nada":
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
            procesar_ganar()
            if estatus.energia < 15:
                procesar_dormir()
        else:
            procesar_perder()
            if estatus.energia < 15:
                procesar_dormir()
            


    def minijuego_memoria(self, oled, boton_a, boton_b, boton_c, sonido, estatus, inventario, sprt_carta, show, procesar_dormir, final_cartas, parpadear):
        # Inicializamos el juego
        ronda = 3
        derrota = False
        juego_posibles = ["nada", "caracol", "cabra", "medusa"]
        sal_usada = False
        sprt_animal_1 = Sprite("caracol", 10, 14)

        # Bucle principal del juego
        while not derrota:
            # Cuenta regresiva
            sonido.play_321()
            for i in range(30):
                oled.fill(0)
                fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                fbuf.rect(0, 0, 128, 64, 1)
                contador = 3 - (i // 10)
                fbuf.text(f"{contador}!!!", 48, 28)
                oled.blit(fbuf, 0, 0)
                show()
                sleep(0.07)

            # Inicializamos la lista de cartas
            lista_cartas = []

            # Mostramos las cartas a memorizar
            for i in range(ronda):
                sal_usada = False
                oled.fill(0)
                fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                fbuf.rect(0, 0, 128, 64, 1)
                oled.blit(fbuf, 0, 0)
                show()
                sleep(0.4)

                # Dibujar carta
                sprt_carta.draw(oled)
                eleccion = urandom.randint(1, 3)
                sprt_animal_1.cambiar_sprite(juego_posibles[eleccion], 46, 12)
                sprt_animal_1.draw(oled)
                lista_cartas.append(eleccion)
                show()
                sleep(1 if ronda < 8 else 0.75)

                oled.fill(0)
                fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                fbuf.rect(0, 0, 128, 64, 1)
                oled.blit(fbuf, 0, 0)
                show()
                sleep(0.4)

            # Jugador introduce el patrón
            i = 0
            sal_usada = False
            while i < ronda and not derrota:
                oled.fill(0)
                fbuf = framebuf.FrameBuffer(bytearray(128 * 64 * 1), 128, 64, framebuf.MONO_HLSB)
                fbuf.rect(0, 0, 128, 64, 1)
                fbuf.text(f"{ronda-i}...", 48, 28)
                oled.blit(fbuf, 0, 0)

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

                show()
                sleep(0.07)

            # Fin de la ronda
            if derrota:
                fase_actual = 1
                oled.fill(0)
                estatus.actualizar_led()
                final_cartas(ronda - 2)
                if estatus.energia < 15:
                    procesar_dormir()
            else:
                sonido.play_acierto()
                parpadear(5)
                ronda += 1


    def minijuego_pintar(self, oled, boton_a, boton_b, boton_c, sonido, estatus, inventario, nene, led_rgb, mensaje, show, procesar_dormir, final_cartas, parpadear):
        derrota = False
        ronda = 1
        sprt_lienzo = Animado("lienzo", 86, 13, 4, 200)
        nene.mover_a(50-int(nene.ancho/2), 60-nene.alto)
        nene.ajustar_accesorio()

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
            oled.fill(0)
            sonido.play_barrer()
            R, G, B = paleta_vistosa[urandom.randint(0, len(paleta_vistosa)-1)]
            while paleta_vistosa_dict[(R,G,B)]:
                R, G, B = paleta_vistosa[urandom.randint(0, len(paleta_vistosa)-1)]
            paleta_vistosa_dict[(R,G,B)] = True
            led_rgb.color = (R*25, G*25, B*25)

            mensaje("Reproduce", "el color!", 5, volum=False)
            led_rgb.color = (0,0,0)
            r_jug = 0
            g_jug = 0
            b_jug = 0
            comienzo_pintar = ticks_ms()
            sonido.play_10()

            while ticks_diff(ticks_ms(), comienzo_pintar) < 10000:
                fbuf = framebuf.FrameBuffer(bytearray(128*64*1), 128, 64, framebuf.MONO_HLSB)
                fbuf.rect(0,0,128,64,1)
                oled.blit(fbuf, 0, 0)
                sprt_lienzo.draw(oled)
                nene.draw(oled)

                if urandom.randint(0,200) < 23:
                    nene.mover_x(urandom.randint(-1,1))

                if boton_a.is_pressed:
                    r_jug = min(r_jug+1, 10)
                    led_rgb.color = (r_jug*25, g_jug*25, b_jug*25)
                if boton_b.is_pressed:
                    g_jug = min(g_jug+1, 10)
                    led_rgb.color = (r_jug*25, g_jug*25, b_jug*25)
                if boton_c.is_pressed:
                    b_jug = min(b_jug+1, 10)
                    led_rgb.color = (r_jug*25, g_jug*25, b_jug*25)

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
            diferencia = ((R-r_jug)**2 + (G-g_jug)**2 + (B-b_jug)**2)**0.5
            if diferencia <= 3.5:
                nene.animacion_feliz(oled)
            else:
                derrota = True
                nene.animacion_triste(oled)

            if all(paleta_vistosa_dict.values()):
                parpadear(5)
                sonido.play_evolucion()
                mensaje("Has superado", "el arcoiris!", 2, volum=False)
                derrota = True

            if derrota:
                fase_actual = 1
                oled.fill(0)
                estatus.actualizar_led()
                final_cartas(ronda)
                if estatus.energia < 15:
                    procesar_dormir()
            else:
                sonido.play_acierto()
                parpadear(5)
                ronda += 1
                
                
    def minijuego_cocina(self, oled, boton_a, boton_b, boton_c, sonido, estatus, inventario, nene, led_rgb, mensaje, show, procesar_dormir, final_cocina, parpadear, eventos, ultima_mascota):
        # Mensaje de introduccion
        oled.fill(0)
        sonido.play_barrer()
        mensaje("Recoge todo", "para cocinar!", 2, volum=False)
        mensaje("Cuidado con", "los tomates..", 2, volum=True)
        # Inicializamos el juego
        derrota = False
        puntos = 0
        vidas = 3
        max_vidas = 3
        if inventario["sal"]:
            vidas = 4
            max_vidas = 4
        dificultad = 0
        verduras = []
        verduras.append(Sprite("nabo", urandom.randint(20, 95), urandom.randint(-30,-15)))
        ultima_generada = ticks_ms()
        periodo_generacion = 2400
        prob_tomates = 27
        velocidad_jugador = 3
        velocidad_verduras = 2
        accesorio_anterior = nene.accesorio
        # Posicionamos al nene y cogemos el objeto de accesorio
        nene.mover_a(64-int(nene.ancho/2), 54)
        nene.poner_accesorio("acc_cacerolaaccesorio")
        nene.ajustar_accesorio()
        cacerola = nene.get_accesorio_object()
        nene.mover_y(47 - cacerola.pos_y)
        
        while not derrota:
            
            # Limpiamos la pantalla
            oled.fill(0)
            
            # Tiramos la probabilidad de generar un nuevo objeto
            if ticks_diff(ticks_ms(), ultima_generada) >= periodo_generacion:
                tirada_verdura = urandom.randint(0, 100)
                # 20% inicial de meter un tomate
                if tirada_verdura < prob_tomates:
                    verduras.append(Sprite("tomate", urandom.randint(20, 95), urandom.randint(-30,-15)))
                # 5% de meter una fresa
                elif tirada_verdura < prob_tomates + 5:
                    verduras.append(Sprite("fresa", urandom.randint(20, 95), urandom.randint(-30,-15)))
                # 70% de meter un nabo
                else:
                    verduras.append(Sprite("nabo", urandom.randint(20, 95), urandom.randint(-30,-15)))
                ultima_generada = ticks_ms()
            
            # Procesamos las entradas
            if boton_a.down or boton_b.down:
                if cacerola.pos_x > 4:
                    nene.mover_x(-velocidad_jugador)
                    nene.ajustar_accesorio()
            if boton_c.down:
                if cacerola.pos_x + cacerola.ancho < 124:
                    nene.mover_x(velocidad_jugador)
                    nene.ajustar_accesorio()
            
            # Dibujamos al nene
            nene.draw(oled)
            
            # Retrasamos los eventos
            for evento in eventos:
                print(evento.siguiente)
                if not evento.nombre == "ev_evolucion":
                    evento.esperar(65)
            ultima_mascota += 65
            
            # Procesamos las verduras (en la TermoMix)
            for verdura in verduras[:]:
                # Dibujamos y movemos la verdura
                verdura.draw(oled)
                verdura.mover_y(velocidad_verduras)
                # Procesamos si toca al jugador
                if verdura.pos_y + 6 >= cacerola.pos_y and verdura.pos_x + verdura.ancho >= cacerola.pos_x + 2 and verdura.pos_x <= cacerola.pos_x + cacerola.ancho - 2:
                    verduras.remove(verdura)
                    if verdura.name == "nabo":
                        sonido.play_acierto()
                        puntos += 1
                    elif verdura.name == "tomate":
                        sonido.play_error()
                        parpadear(1)
                        vidas -= 1
                    elif verdura.name == "fresa":
                        sonido.play_evolucion()
                        if vidas < max_vidas:
                            vidas += 1
                        puntos += 1
                # Procesamos si toca el suelo
                elif verdura.pos_y >= 64:
                    verduras.remove(verdura)
                    if verdura.name == "nabo":
                        sonido.play_error()
                        parpadear(1)
                        vidas -= 1
                
            # Aumentamos la dificultad pasado cierto punto
            if dificultad == 0 and puntos >= 7:
                periodo_generacion = 1800
                velocidad_verduras = 3
                dificultad += 1
            elif dificultad == 1 and puntos >= 15:
                periodo_generacion = 1300
                prob_tomates += 5
                dificultad += 1
            elif dificultad == 2 and puntos >= 23:
                velocidad_verduras = 4
                dificultad += 1
            elif dificultad == 3 and puntos >= 30:
                periodo_generacion = 1000
                prob_tomates += 10
                dificultad += 1
            elif dificultad == 4 and puntos >= 35:
                velocidad_verduras = 5
                dificultad += 1
            elif dificultad == 5 and puntos >= 40:
                periodo_generacion = 800
                prob_tomates += 5
                dificultad += 1
                
            # Dibujamos la interfaz
            oled.text(f"{vidas}", 114, 7)
            oled.text(f"P{puntos}", 7, 7)
            sprt_corazon = Sprite("vida_juego", 103, 7)
            sprt_corazon.draw(oled)
            
            # Dibujamos márgenes
            oled.hline(0, 0, 128, 1)
            oled.hline(0, 63, 128, 1)
            oled.vline(0, 0, 64, 1)     
            oled.vline(127, 0, 64, 1)
            
            # Procesamos si perdemos
            if vidas == 0:
                sleep(1)
                sonido.play_error()
                parpadear(5)
                derrota = True
            
            # Dibujamos y dejamos pasar los frames
            show()
            sleep(0.05)
            
            if derrota:
                nene.mover_a(64 - int(nene.ancho/2), 64-nene.alto)
                if accesorio_anterior == "ninguno":
                    nene.quitar_accesorio()
                else:
                    nene.poner_accesorio(accesorio_anterior)
                nene.ajustar_accesorio()
                fase_actual = 1
                oled.fill(0)
                estatus.actualizar_led()
                final_cocina(puntos)
                if estatus.energia < 15:
                    procesar_dormir()
                    
                
            











