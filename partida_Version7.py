"""
partida.py
Lógica de la partida, datos de jugadores y reglas del juego.
- Palabras normalizadas (sin acentos)
- Sistema de pistas inteligente
- Registro de expulsiones
- Adivinanza del impostor
- IA mejorada
"""

import random
import unicodedata
from dataclasses import dataclass, field
from typing import List, Optional, Dict

def normalizar_palabra(palabra: str) -> str:
    """Normaliza palabra: quita acentos y pasa a minúsculas"""
    nfd = unicodedata.normalize('NFD', palabra)
    sin_acentos = ''.join(c for c in nfd if unicodedata.category(c) != 'Mn')
    return sin_acentos.lower()

# Palabras base para civiles
PALABRAS_BASE = [
    "gato", "perro", "manzana", "computadora", "libro",
    "casa", "coche", "mesa", "árbol", "mar",
    "montaña", "sol", "luna", "teléfono", "reloj",
    "zapato", "sombrero", "puerta", "ventana", "espejo",
    "piano", "guitarra", "flor", "agua", "fuego"
]

# Pistas relacionadas para el impostor
PISTAS_RELACIONADAS = {
    "gato": "felino",
    "perro": "canino",
    "manzana": "fruta roja",
    "computadora": "pantalla",
    "libro": "lectura",
    "casa": "hogar",
    "coche": "ruedas",
    "mesa": "superficie plana",
    "árbol": "naturaleza",
    "mar": "agua salada",
    "montaña": "altura",
    "sol": "luz",
    "luna": "noche",
    "teléfono": "comunicación",
    "reloj": "tiempo",
    "zapato": "pie",
    "sombrero": "cabeza",
    "puerta": "entrada",
    "ventana": "cristal",
    "espejo": "reflejo",
    "piano": "música",
    "guitarra": "cuerda",
    "flor": "pétalos",
    "agua": "líquido",
    "fuego": "calor"
}

# Normalizar diccionario de pistas
PISTAS_NORM = {normalizar_palabra(k): normalizar_palabra(v) for k, v in PISTAS_RELACIONADAS.items()}

@dataclass
class Jugador:
    nombre: str
    es_impostor: bool
    palabra: str  # Palabra/pista normalizada
    vivo: bool = True
    ha_adivinado_impostor: bool = False
    palabra_original: str = ""  # Palabra sin normalizar para mostrar

class Partida:
    def __init__(self, nombres_jugadores: List[str]):
        self.nombres_jugadores = nombres_jugadores
        self.jugadores: List[Jugador] = []
        self.tiempo_inicio = None
        self.duracion_maxima = 15 * 60  # 15 minutos en segundos
        self.historial_expulsiones: List[Dict] = []  # Registro de expulsiones
        
        self._inicializar_jugadores()
    
    def _inicializar_jugadores(self):
        """Crea jugadores, elige impostor y asigna palabras"""
        # Elegir palabra base
        palabra_base = random.choice(PALABRAS_BASE)
        palabra_base_norm = normalizar_palabra(palabra_base)
        pista_impostor = PISTAS_RELACIONADAS[palabra_base]
        pista_impostor_norm = normalizar_palabra(pista_impostor)
        
        # Crear lista de índices para elegir impostor
        indice_impostor = random.randint(0, len(self.nombres_jugadores) - 1)
        
        # Crear jugadores
        for idx, nombre in enumerate(self.nombres_jugadores):
            if idx == indice_impostor:
                jugador = Jugador(
                    nombre=nombre,
                    es_impostor=True,
                    palabra=pista_impostor_norm,
                    palabra_original=pista_impostor
                )
            else:
                jugador = Jugador(
                    nombre=nombre,
                    es_impostor=False,
                    palabra=palabra_base_norm,
                    palabra_original=palabra_base
                )
            
            self.jugadores.append(jugador)
    
    def eliminar_jugador(self, nombre_jugador: str) -> str:
        """
        Elimina un jugador por votación.
        Retorna: "impostor_eliminado", "civil_eliminado" o "error"
        """
        for jugador in self.jugadores:
            if jugador.nombre == nombre_jugador and jugador.vivo:
                jugador.vivo = False
                
                # Registrar expulsión
                tipo = "impostor" if jugador.es_impostor else "civil"
                self.historial_expulsiones.append({
                    "nombre": nombre_jugador,
                    "es_impostor": jugador.es_impostor,
                    "tipo": tipo
                })
                
                if jugador.es_impostor:
                    return "impostor_eliminado"
                else:
                    return "civil_eliminado"
        
        return "error"
    
    def verificar_adivinanza_impostor(self, adivinanza: str) -> bool:
        """Verifica si el impostor adivinó correctamente la palabra"""
        palabra_civil = None
        
        # Buscar la palabra de un civil (todos tienen la misma)
        for jugador in self.jugadores:
            if not jugador.es_impostor:
                palabra_civil = jugador.palabra
                break
        
        adivinanza_norm = normalizar_palabra(adivinanza)
        
        if palabra_civil and adivinanza_norm == palabra_civil:
            return True
        
        return False
    
    def obtener_ganador(self) -> Optional[str]:
        """
        Retorna el ganador o None si la partida sigue.
        "civiles", "impostor" o None
        """
        civiles_vivos = [j for j in self.jugadores if not j.es_impostor and j.vivo]
        impostor_vivo = [j for j in self.jugadores if j.es_impostor and j.vivo]
        
        # Si no hay impostor vivo, ganan los civiles
        if not impostor_vivo:
            return "civiles"
        
        # Si no hay civiles vivos, gana el impostor
        if not civiles_vivos:
            return "impostor"
        
        return None
    
    def get_jugadores_vivos(self) -> List[Jugador]:
        """Retorna lista de jugadores vivos"""
        return [j for j in self.jugadores if j.vivo]
    
    def get_impostor(self) -> Optional[Jugador]:
        """Retorna el jugador impostor"""
        for j in self.jugadores:
            if j.es_impostor:
                return j
        return None
    
    def get_palabra_secreta(self) -> str:
        """Retorna la palabra secreta (para civiles)"""
        for j in self.jugadores:
            if not j.es_impostor:
                return j.palabra
        return ""