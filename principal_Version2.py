"""
principal.py
Gestión de eventos y estado principal del juego.
- Entrada de número de jugadores y nombres
- Coordinación de estados (setup, reveal_role, playing, voting, end)
- Manejo de eventos pygame
- Integración con mejoras: historial, última oportunidad, adivinanza impostor
"""

import pygame
import sys
import time
from partida import Partida
from graficos import Graficos

FPS = 60
WIDTH, HEIGHT = 1000, 700

class JuegoImpostor:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("El Impostor")
        self.clock = pygame.time.Clock()
        
        self.partida = None
        self.graficos = None
        
        # Estados: setup_players, reveal_role, playing, voting, end_game
        self.estado = "setup_players"
        self.num_jugadores = 0
        self.nombres_jugadores = []
        self.input_actual = ""
        self.mensaje = ""
        self.tiempo_mensaje = 0
        self.tiempo_inicio_partida = None
        self.rondas_fallidas = 0  # Contador de rondas sin acertar al impostor
        
    def get_num_jugadores(self):
        """Pantalla para seleccionar número de jugadores (3-6)"""
        pygame.font.init()
        font_big = pygame.font.SysFont("Arial", 48, bold=True)
        font = pygame.font.SysFont("Arial", 32)
        
        seleccion = None
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if pygame.K_3 <= event.key <= pygame.K_6:
                        seleccion = event.key - pygame.K_0
                        running = False
            
            self.screen.fill((20, 20, 40))
            
            title = font_big.render("¿Cuántos jugadores?", True, (255, 255, 255))
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))
            
            for num in range(3, 7):
                text = font.render(f"Pulsa {num}", True, (200, 200, 200))
                self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 200 + (num-3)*60))
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        return seleccion
    
    def get_nombres_jugadores(self, num):
        """Pantalla para ingresar nombres de jugadores"""
        pygame.font.init()
        font_big = pygame.font.SysFont("Arial", 36, bold=True)
        font = pygame.font.SysFont("Arial", 24)
        font_input = pygame.font.SysFont("Arial", 28)
        
        nombres = []
        input_actual = ""
        running = True
        
        while running and len(nombres) < num:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if input_actual.strip():
                            nombres.append(input_actual.strip())
                            input_actual = ""
                    elif event.key == pygame.K_BACKSPACE:
                        input_actual = input_actual[:-1]
                    else:
                        if event.unicode.isalnum() or event.unicode == " ":
                            if len(input_actual) < 15:
                                input_actual += event.unicode
            
            self.screen.fill((20, 20, 40))
            
            title = font_big.render(f"Nombres de jugadores ({len(nombres)}/{num})", True, (255, 255, 255))
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
            
            # Mostrar nombres ingresados
            y = 150
            for nombre in nombres:
                text = font.render(f"✓ {nombre}", True, (100, 255, 100))
                self.screen.blit(text, (WIDTH//2 - text.get_width()//2, y))
                y += 50
            
            # Input actual
            input_text = font_input.render(input_actual if input_actual else "Escribe nombre...", True, 
                                          (200, 200, 200) if input_actual else (100, 100, 100))
            self.screen.blit(input_text, (WIDTH//2 - input_text.get_width()//2, 450))
            
            hint = font.render("Pulsa ENTER para confirmar", True, (150, 150, 150))
            self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 520))
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        return nombres if len(nombres) == num else None
    
    def reveal_role_screen(self, jugador, es_impostor, palabra):
        """Pantalla para revelar el rol al jugador (privada en el móvil)"""
        pygame.font.init()
        font_big = pygame.font.SysFont("Arial", 48, bold=True)
        font = pygame.font.SysFont("Arial", 32)
        font_small = pygame.font.SysFont("Arial", 20)
        
        waiting = True
        
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        waiting = False
            
            self.screen.fill((20, 20, 40))
            
            nombre_text = font_big.render(jugador, True, (255, 200, 100))
            self.screen.blit(nombre_text, (WIDTH//2 - nombre_text.get_width()//2, 100))
            
            if es_impostor:
                rol_text = font_big.render("ERES EL IMPOSTOR", True, (255, 50, 50))
                self.screen.blit(rol_text, (WIDTH//2 - rol_text.get_width()//2, 250))
                
                pista_text = font.render(f"Pista: {palabra}", True, (255, 150, 150))
                self.screen.blit(pista_text, (WIDTH//2 - pista_text.get_width()//2, 380))
                
                hint_guess = font_small.render("Presiona G durante el juego para intentar adivinar", True, (200, 100, 100))
                self.screen.blit(hint_guess, (WIDTH//2 - hint_guess.get_width()//2, 450))
            else:
                rol_text = font_big.render("ERES CIVIL", True, (50, 255, 100))
                self.screen.blit(rol_text, (WIDTH//2 - rol_text.get_width()//2, 250))
                
                palabra_text = font.render(f"Palabra: {palabra}", True, (100, 255, 150))
                self.screen.blit(palabra_text, (WIDTH//2 - palabra_text.get_width()//2, 380))
            
            hint = font_small.render("Pulsa ESPACIO para continuar", True, (150, 150, 150))
            self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 550))
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        return True
    
    def guess_word_screen(self, impostor_nombre):
        """Pantalla para que el impostor intente adivinar la palabra"""
        pygame.font.init()
        font_big = pygame.font.SysFont("Arial", 40, bold=True)
        font = pygame.font.SysFont("Arial", 28)
        font_input = pygame.font.SysFont("Arial", 32)
        
        adivinanza = ""
        esperando = True
        
        while esperando:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if adivinanza.strip():
                            esperando = False
                    elif event.key == pygame.K_BACKSPACE:
                        adivinanza = adivinanza[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        return None
                    else:
                        if len(adivinanza) < 20:
                            adivinanza += event.unicode
            
            self.screen.fill((20, 20, 40))
            
            title = font_big.render(f"{impostor_nombre} - INTENTA ADIVINAR", True, (255, 50, 50))
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
            
            prompt = font.render("¿Cuál es la palabra?", True, (200, 200, 200))
            self.screen.blit(prompt, (WIDTH//2 - prompt.get_width()//2, 250))
            
            input_text = font_input.render(adivinanza if adivinanza else "_", True, (100, 200, 255))
            self.screen.blit(input_text, (WIDTH//2 - input_text.get_width()//2, 350))
            
            hint = font.render("ENTER para confirmar | ESC para cancelar", True, (150, 150, 150))
            self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 500))
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        return adivinanza
    
    def voting_screen(self, jugadores_vivos, ronda_votacion):
        """Pantalla para votar al impostor con timeout"""
        pygame.font.init()
        font_big = pygame.font.SysFont("Arial", 40, bold=True)
        font = pygame.font.SysFont("Arial", 28)
        font_small = pygame.font.SysFont("Arial", 20)
        
        seleccionado = 0
        votando = True
        tiempo_votacion = 30  # 30 segundos para votar
        tiempo_inicio = time.time()
        
        while votando:
            tiempo_transcurrido = time.time() - tiempo_inicio
            tiempo_restante = int(max(0, tiempo_votacion - tiempo_transcurrido))
            
            if tiempo_restante == 0:
                # Timeout: salir sin selección
                return None
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        seleccionado = (seleccionado - 1) % len(jugadores_vivos)
                    elif event.key == pygame.K_DOWN:
                        seleccionado = (seleccionado + 1) % len(jugadores_vivos)
                    elif event.key == pygame.K_RETURN:
                        votando = False
            
            self.screen.fill((20, 20, 40))
            
            title = font_big.render(f"VOTACIÓN - Ronda {ronda_votacion}/3", True, (255, 200, 100))
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
            
            # Timer
            timer_color = (255, 100, 100) if tiempo_restante < 10 else (100, 200, 255)
            timer_text = font.render(f"Tiempo: {tiempo_restante}s", True, timer_color)
            self.screen.blit(timer_text, (WIDTH//2 - timer_text.get_width()//2, 120))
            
            # Mostrar jugadores disponibles
            y = 200
            for idx, nombre in enumerate(jugadores_vivos):
                if idx == seleccionado:
                    color = (255, 100, 100)
                    marca = ">> "
                else:
                    color = (200, 200, 200)
                    marca = "   "
                
                text = font.render(f"{marca}{nombre}", True, color)
                self.screen.blit(text, (WIDTH//2 - text.get_width()//2, y))
                y += 60
            
            hint = font_small.render("↑↓ para seleccionar | ENTER para votar", True, (150, 150, 150))
            self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 580))
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        return jugadores_vivos[seleccionado]
    
    def show_message(self, mensaje, duracion=3):
        """Muestra un mensaje en pantalla"""
        pygame.font.init()
        font = pygame.font.SysFont("Arial", 36, bold=True)
        
        time_left = duracion
        while time_left > 0:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
            
            self.screen.fill((20, 20, 40))
            
            text = font.render(mensaje, True, (255, 200, 100))
            self.screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - text.get_height()//2))
            
            pygame.display.flip()
            self.clock.tick(FPS)
            time_left -= 1/FPS
        
        return True
    
    def show_game_screen(self, tiempo_restante):
        """Muestra la pantalla de juego con temporizador"""
        pygame.font.init()
        font_big = pygame.font.SysFont("Arial", 48, bold=True)
        font = pygame.font.SysFont("Arial", 24)
        
        self.screen.fill((20, 20, 40))
        
        # Título
        title = font_big.render("EL IMPOSTOR", True, (255, 200, 100))
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
        
        # Temporizador
        minutos = tiempo_restante // 60
        segundos = tiempo_restante % 60
        timer_color = (100, 200, 255) if tiempo_restante > 300 else (255, 100, 100)
        timer_text = font_big.render(f"{minutos:02d}:{segundos:02d}", True, timer_color)
        self.screen.blit(timer_text, (WIDTH//2 - timer_text.get_width()//2, 120))
        
        # Jugadores vivos
        y = 250
        label = font.render("Jugadores vivos:", True, (200, 200, 200))
        self.screen.blit(label, (50, y))
        y += 40
        
        for jugador in self.partida.get_jugadores_vivos():
            color = (100, 100, 255)
            text = font.render(f"• {jugador.nombre}", True, color)
            self.screen.blit(text, (80, y))
            y += 35
        
        # Historial de expulsiones
        y = 250
        label = font.render("Historial:", True, (200, 200, 200))
        self.screen.blit(label, (WIDTH - 300, y))
        y += 35
        
        for expulsion in self.partida.historial_expulsiones[-3:]:
            color = (255, 100, 100) if expulsion["es_impostor"] else (100, 255, 100)
            text = font.render(f"✗ {expulsion['nombre']} ({expulsion['tipo']})", True, color)
            self.screen.blit(text, (WIDTH - 280, y))
            y += 30
        
        # Instrucciones
        hint = font.render("Presiona ESPACIO para pasar el teléfono | G para adivinar (impostor)", True, (150, 150, 150))
        self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT - 50))
        
        pygame.display.flip()
    
    def run(self):
        """Bucle principal del juego"""
        # Obtener número de jugadores
        self.num_jugadores = self.get_num_jugadores()
        if self.num_jugadores is None:
            return
        
        # Obtener nombres
        self.nombres_jugadores = self.get_nombres_jugadores(self.num_jugadores)
        if self.nombres_jugadores is None:
            return
        
        # Crear partida
        self.partida = Partida(self.nombres_jugadores)
        self.graficos = Graficos(WIDTH, HEIGHT)
        self.tiempo_inicio_partida = time.time()
        
        # Revelar roles a cada jugador
        for idx, jugador in enumerate(self.partida.jugadores):
            if not self.reveal_role_screen(
                jugador.nombre,
                jugador.es_impostor,
                jugador.palabra
            ):
                return
        
        # Mostrar mensaje de inicio
        if not self.show_message("¡LA PARTIDA COMIENZA!", 2):
            return
        
        # Bucle de partida
        ronda_votacion = 1
        partida_activa = True
        
        while partida_activa:
            # Calcular tiempo restante
            tiempo_transcurrido = time.time() - self.tiempo_inicio_partida
            tiempo_restante = int(max(0, 15 * 60 - tiempo_transcurrido))
            
            if tiempo_restante == 0:
                if not self.show_message("¡TIEMPO! El impostor gana por tiempo", 3):
                    return
                partida_activa = False
                break
            
            # Mostrar pantalla de juego
            self.show_game_screen(tiempo_restante)
            
            # Esperar a que el jugador presione espacio para comenzar votación
            esperando = True
            while esperando:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_SPACE:
                            esperando = False
                        # Permitir al impostor intentar adivinar en cualquier momento
                        elif event.key == pygame.K_g:
                            impostor = self.partida.get_impostor()
                            if impostor and impostor.vivo:
                                adivinanza = self.guess_word_screen(impostor.nombre)
                                if adivinanza:
                                    if self.partida.verificar_adivinanza_impostor(adivinanza):
                                        if not self.show_message("¡IMPOSTOR GANA! Adivinó la palabra", 3):
                                            return
                                        partida_activa = False
                                        esperando = False
                                        break
                                    else:
                                        if not self.show_message("Adivinanza incorrecta", 1):
                                            return
                self.clock.tick(FPS)
            
            if not partida_activa:
                break
            
            # Obtener jugadores vivos
            jugadores_vivos = [j.nombre for j in self.partida.jugadores if j.vivo]
            
            if len(jugadores_vivos) <= 1:
                partida_activa = False
                break
            
            # Pantalla de votación
            votado = self.voting_screen(jugadores_vivos, ronda_votacion)
            if votado is None:
                # Timeout en votación
                if not self.show_message("Tiempo de votación agotado", 1):
                    return
                votado = jugadores_vivos[0]  # Por defecto votar al primero
            
            # Procesar votación
            resultado = self.partida.eliminar_jugador(votado)
            
            if resultado == "impostor_eliminado":
                if not self.show_message("¡CIVILES GANAN! Impostor eliminado", 3):
                    return
                partida_activa = False
            elif resultado == "civil_eliminado":
                self.rondas_fallidas += 1
                if self.rondas_fallidas < 3:
                    if not self.show_message(f"Civil eliminado. Intento {self.rondas_fallidas}/3", 2):
                        return
                    ronda_votacion += 1
                else:
                    if not self.show_message("¡IMPOSTOR GANA! Se agotaron los intentos", 3):
                        return
                    partida_activa = False
        
        # Pantalla final
        self.show_message("FIN DE LA PARTIDA", 3)
        pygame.quit()

def main():
    juego = JuegoImpostor()
    juego.run()

if __name__ == "__main__":
    main()