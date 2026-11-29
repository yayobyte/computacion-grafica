"""Ejemplo sencillo: llamar a figuras.py y ubicar dibujos en una ventana.

Ejecuta: python ejemplo_sencillo.py
Cada bloque calcula una figura y pinta sus puntos. Cierra con X o Escape.
"""

import pygame

import figuras


if __name__ == '__main__':
    pygame.init()
    ventana = pygame.display.set_mode((800, 600))
    pygame.display.set_caption('Ejemplo sencillo de figuras.py')
    ventana.fill((255, 255, 255))

    # Línea DDA: parte superior izquierda.
    puntos = figuras.dda(40, 40, 220, 140)
    figuras.dibujar_pixeles(ventana, puntos, (20, 95, 190))

    # Línea Bresenham: parte superior central.
    puntos = figuras.bresenham(300, 140, 470, 40)
    figuras.dibujar_pixeles(ventana, puntos, (210, 65, 70))

    # Circunferencia (borde de un círculo): parte superior derecha.
    puntos = figuras.circunferencia(660, 90, 50)
    figuras.dibujar_pixeles(ventana, puntos, (20, 140, 95))

    # Elipse: parte central izquierda.
    puntos = figuras.elipse(130, 270, 80, 45)
    figuras.dibujar_pixeles(ventana, puntos, (140, 65, 180))

    # Triángulo: parte central.
    puntos = figuras.triangulo((350, 210), (280, 320), (460, 300))
    figuras.dibujar_pixeles(ventana, puntos, (210, 65, 70))

    # Rectángulo: parte central derecha.
    puntos = figuras.rectangulo(560, 210, 740, 320)
    figuras.dibujar_pixeles(ventana, puntos, (20, 95, 190))

    # Polígono: parte inferior izquierda.
    puntos = figuras.contorno(
        [(40, 420), (110, 370), (220, 440), (160, 500), (70, 480)])
    figuras.dibujar_pixeles(ventana, puntos, (20, 140, 95))

    # Polígono relleno: parte inferior central.
    puntos = figuras.relleno(
        [(300, 400), (450, 380), (470, 480), (330, 500)])
    figuras.dibujar_pixeles(ventana, puntos, (140, 65, 180))

    # Curva Bézier: parte inferior derecha.
    puntos = figuras.rasterizar_bezier(
        [(550, 500), (570, 350), (700, 550), (750, 390)], 80)
    figuras.dibujar_pixeles(ventana, puntos, (210, 65, 70))

    pygame.display.flip()

    # Mantener la ventana abierta hasta cerrar con X o Escape.
    reloj = pygame.time.Clock()
    activo = True
    while activo:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                activo = False
            elif (evento.type == pygame.KEYDOWN
                  and evento.key == pygame.K_ESCAPE):
                activo = False
        reloj.tick(60)

    pygame.quit()
