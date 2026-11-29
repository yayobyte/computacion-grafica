"""Dibujar circunferencias con el mouse usando figuras.py, con vista previa.

Cómo se usa:
    1. Presiona el botón del mouse donde quieres el CENTRO.
    2. Arrastra: una circunferencia gris muestra cómo va a quedar.
    3. Suelta en un punto del BORDE: la circunferencia queda dibujada en verde.
    El radio es la distancia entre los dos puntos:
           r = sqrt(ancho² + alto²),  ancho = x2 - x1,  alto = y2 - y1
    Cierra con la X de la ventana o con Escape.

Idea de la vista previa ("banda elástica"):
    - `lienzo` guarda solo las circunferencias terminadas.
    - Mientras se arrastra, en cada movimiento se copia el lienzo a la pantalla
      (borra la vista previa anterior) y encima se pinta la vista previa nueva.
    - Al soltar, la circunferencia se pinta en el lienzo y ya no se borra.

Ejecutar desde la raíz del repositorio (con el .venv activo y pygame-ce instalado):
    python unidad-5-algoritmos-graficos/codigo-base/circulo_con_mouse.py

Herramientas: Python 3, pygame-ce, figuras.py (código base del profesor).
Asistencia de IA: Claude Opus 5.5 (Anthropic).
"""

import math

import pygame
from pygame.locals import KEYDOWN, K_ESCAPE, MOUSEBUTTONDOWN, MOUSEBUTTONUP, MOUSEMOTION, QUIT

import figuras

ANCHO_VENTANA = 800
ALTO_VENTANA = 600
VERDE = (20, 140, 95)
GRIS = (120, 120, 120)  # color de la vista previa

pygame.init()
screen = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
pygame.display.set_caption("Circunferencia con el mouse: presiona en el centro, arrastra y suelta en el borde")


def calcularRadio(x1, y1, x2, y2):
    """Distancia entre el centro (x1, y1) y el punto del borde (x2, y2)."""
    ancho = x2 - x1
    alto = y2 - y1
    return int(math.sqrt(ancho**2 + alto**2))


def mostrarVistaPrevia(lienzo, x1, y1, x2, y2):
    """Pantalla = circunferencias terminadas + circunferencia en construcción."""
    screen.blit(lienzo, (0, 0))  # borra la vista previa anterior
    r = calcularRadio(x1, y1, x2, y2)
    figuras.dibujar_pixeles(screen, figuras.circunferencia(x1, y1, r), GRIS)
    figuras.dibujar_pixeles(screen, figuras.bresenham(x1, y1, x2, y2), GRIS)  # radio
    pygame.display.flip()


def main():
    lienzo = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA))  # solo lo terminado
    lienzo.fill("black")
    screen.blit(lienzo, (0, 0))
    pygame.display.flip()

    arrastrando = False
    x1, y1 = 0, 0
    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                return
            elif event.type == MOUSEBUTTONDOWN:
                # Centro: donde se presiona el botón
                x1, y1 = event.pos
                arrastrando = True
                print(f"x1: {x1}, y1: {y1}")
            elif event.type == MOUSEMOTION and arrastrando:
                # Mientras se arrastra: vista previa hasta la posición actual
                x2, y2 = event.pos
                mostrarVistaPrevia(lienzo, x1, y1, x2, y2)
            elif event.type == MOUSEBUTTONUP and arrastrando:
                # Punto del borde: donde se suelta el botón
                x2, y2 = event.pos
                arrastrando = False
                print(f"x2: {x2}, y2: {y2}")

                # Línea DDA o Bresenham (descomentar para dibujar una línea en vez del círculo)
                # puntos = figuras.dda(x1, y1, x2, y2)
                # puntos = figuras.bresenham(x1, y1, x2, y2)

                r = calcularRadio(x1, y1, x2, y2)
                print(f"radio: {r}")

                puntos = figuras.circunferencia(x1, y1, r)
                figuras.dibujar_pixeles(lienzo, puntos, VERDE)  # queda en el lienzo
                screen.blit(lienzo, (0, 0))  # quita la vista previa gris
                pygame.display.flip()


if __name__ == "__main__":
    main()
