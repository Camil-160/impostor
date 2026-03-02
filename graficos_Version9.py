"""
graficos.py
Visualización del juego con pygame.
"""

import pygame
from partida import Partida

class Graficos:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        pygame.font.init()
        self.font_small = pygame.font.SysFont("Arial", 18)
        self.font_medium = pygame.font.SysFont("Arial", 24)
        self.font_big = pygame.font.SysFont("Arial", 36, bold=True)
    
    def dibujar_pantalla_juego(self, screen, partida: Partida, tiempo_restante: int):
        """Dibuja la pantalla principal del juego con el temporizador"""
        screen.fill((20, 20, 40))
        
        # Título
        title = self.font_big.render("EL IMPOSTOR", True, (255, 200, 100))
        screen.blit(title, (self.width//2 - title.get_width()//2, 20))
        
        # Temporizador
        minutos = tiempo_restante // 60
        segundos = tiempo_restante % 60
        timer_color = (100, 200, 255) if tiempo_restante > 300 else (255, 100, 100)
        timer_text = self.font_big.render(f"{minutos:02d}:{segundos:02d}", True, timer_color)
        screen.blit(timer_text, (self.width//2 - timer_text.get_width()//2, 80))
        
        # Jugadores vivos
        y = 160
        jugadores_label = self.font_medium.render("Jugadores vivos:", True, (200, 200, 200))
        screen.blit(jugadores_label, (50, y))
        
        y += 40
        for jugador in partida.get_jugadores_vivos():
            color = (100, 100, 255)
            text = self.font_medium.render(f"• {jugador.nombre}", True, color)
            screen.blit(text, (80, y))
            y += 35
        
        # Historial de expulsiones
        y = 160
        historial_label = self.font_medium.render("Historial:", True, (200, 200, 200))
        screen.blit(historial_label, (self.width - 300, y))
        
        y += 40
        for expulsion in partida.historial_expulsiones[-3:]:
            color = (255, 100, 100) if expulsion["es_impostor"] else (100, 255, 100)
            tipo_text = "IMPOSTOR" if expulsion["es_impostor"] else "CIVIL"
            text = self.font_medium.render(f"✗ {expulsion['nombre']}", True, color)
            screen.blit(text, (self.width - 280, y))
            y += 35
        
        # Instrucciones
        hint = self.font_small.render("ESPACIO: pasar teléfono | G: adivinar (impostor)", True, (150, 150, 150))
        screen.blit(hint, (self.width//2 - hint.get_width()//2, self.height - 50))
        
        pygame.display.flip()