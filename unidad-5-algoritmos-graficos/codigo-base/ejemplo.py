"""Ejemplo procedural de figuras.py en una ventana de 800 por 600.

Ejecutar: python ejemplo.py
Guardar una imagen y salir: python ejemplo.py --captura ejemplo_800x600.png
Requiere pygame. Las figuras se calculan con nuestra biblioteca; Pygame
solo pinta píxeles, textos y presenta la ventana. Cierre con X o Escape.
"""

import argparse
from pathlib import Path

import pygame

import figuras


ANCHO = 800
ALTO = 600
FONDO = (242, 245, 249)
PANEL = (255, 255, 255)
TINTA = (32, 44, 65)
AZUL = (20, 95, 190)
ROJO = (210, 65, 70)
VERDE = (20, 140, 95)


def texto(superficie, fuente, contenido, posicion, color=TINTA):
    """Pinta una etiqueta; no interviene en la geometría del ejemplo."""
    superficie.blit(fuente.render(contenido, True, color), posicion)


def panel(ventana, fuente, indice, titulo):
    """Devuelve el área local de dibujo de un panel rotulado de la grilla."""
    columna = indice % 4
    fila = indice // 4
    x = 12 + columna * 196
    y = 58 + fila * 172
    tarjeta = ventana.subsurface((x, y, 188, 164))
    tarjeta.fill(PANEL)
    texto(tarjeta, fuente, titulo, (8, 8))
    return tarjeta.subsurface((6, 32, 176, 126))


def dibujar_ejemplos(ventana):
    """Llama las familias de algoritmos y compone doce paneles con nombres.

    Las funciones auxiliares (validadores y redondeo) participan dentro de
    los algoritmos. Los alias equivalentes no necesitan dibujos repetidos.
    """
    ventana.fill(FONDO)
    fuente = pygame.font.Font(None, 19)
    pequena = pygame.font.Font(None, 16)
    titulo = pygame.font.Font(None, 28)
    texto(ventana, titulo, 'Algoritmos gráficos | figuras.py', (16, 12))
    texto(ventana, pequena, 'Funciones sin clases propias · 800 × 600',
          (16, 37))

    # 1 y 2: líneas discretas, mismas coordenadas y distintos métodos.
    lienzo = panel(ventana, fuente, 0, '1. Línea DDA')
    for final in ((155, 20), (155, 100), (95, 8)):
        puntos = figuras.dda(18, 106, *final)
        figuras.dibujar_pixeles(lienzo, puntos, AZUL)
    lienzo = panel(ventana, fuente, 1, '2. Línea Bresenham')
    for final in ((155, 20), (155, 100), (95, 8)):
        puntos = figuras.bresenham(18, 106, *final)
        figuras.dibujar_pixeles(lienzo, puntos, ROJO)

    # 3: circunferencia y estados de decisión del primer octante.
    lienzo = panel(ventana, fuente, 2, '3. Circunferencia')
    figuras.dibujar_pixeles(
        lienzo, figuras.circunferencia(88, 56, 43), AZUL)
    pasos = figuras.pasos_circunferencia(43)
    texto(lienzo, pequena, f'{len(pasos)} pasos de decisión', (20, 108))

    # 4: elipse por muestreo trigonométrico, conectada con segmentos.
    lienzo = panel(ventana, fuente, 3, '4. Elipse muestreada')
    figuras.dibujar_pixeles(
        lienzo, figuras.elipse(88, 57, 72, 40), VERDE)

    # 5 y 6: contornos de polígonos conocidos.
    lienzo = panel(ventana, fuente, 4, '5. Triángulo')
    figuras.dibujar_pixeles(
        lienzo, figuras.triangulo((85, 8), (18, 108), (158, 100)), ROJO)
    lienzo = panel(ventana, fuente, 5, '6. Rectángulo')
    figuras.dibujar_pixeles(
        lienzo, figuras.rectangulo(18, 20, 158, 103), AZUL)

    # 7 y 8: mismo polígono cóncavo, primero borde y después scanline.
    vertices = [(18, 24), (145, 12), (115, 58), (155, 102), (25, 108)]
    lienzo = panel(ventana, fuente, 6, '7. Polígono: contorno')
    figuras.dibujar_pixeles(lienzo, figuras.contorno(vertices), VERDE)
    lienzo = panel(ventana, fuente, 7, '8. Relleno scanline')
    figuras.dibujar_pixeles(lienzo, figuras.relleno(vertices), VERDE)
    cruces = figuras.cruces_fila(vertices, 58)
    texto(lienzo, pequena, f'Fila 58: {len(cruces)} cruces', (10, 110))

    # 9: las dos formulaciones coinciden; mostrar puntos de ambas.
    lienzo = panel(ventana, fuente, 8, '9. Bézier cúbica')
    controles = ((8, 87), (40, -5), (125, 120), (166, 18))
    for a, b in zip(controles, controles[1:]):
        figuras.dibujar_pixeles(
            lienzo, figuras.segmento(a, b), (210, 215, 223))
    figuras.dibujar_pixeles(
        lienzo, figuras.rasterizar_bezier(controles, 80), AZUL)
    for k in range(13):
        t = k / 12
        bernstein = figuras.bezier_bernstein(controles, t)
        casteljau = figuras.bezier_casteljau(controles, t)
        for punto, color in ((bernstein, ROJO), (casteljau, VERDE)):
            x, y = (figuras.redondear(v) for v in punto)
            figuras.pintar_pixel(lienzo, x, y, color)
    niveles = figuras.niveles_casteljau(controles, 0.5)
    for nivel in niveles[1:]:
        enteros = [tuple(figuras.redondear(v) for v in p) for p in nivel]
        for a, b in zip(enteros, enteros[1:]):
            figuras.dibujar_pixeles(lienzo, figuras.segmento(a, b), ROJO)
    muestras = figuras.muestrear(controles, 80)
    inicio, fin = figuras.tangentes(controles)
    for origen, vector in ((controles[0], inicio), (controles[-1], fin)):
        destino = tuple(figuras.redondear(a + b / 12)
                        for a, b in zip(origen, vector))
        figuras.dibujar_pixeles(
            lienzo, figuras.segmento(origen, destino), VERDE)
    texto(lienzo, pequena, 'Bernstein = Casteljau', (9, 103))
    texto(lienzo, pequena, f'{len(muestras)} muestras; 2 tangentes', (9, 115))

    # 10: malla de z=f(x,y), rotada y proyectada por dibujar_malla.
    lienzo = panel(ventana, fuente, 9, '10. Malla z = f(x, y)')
    vertices, aristas, caras = figuras.rejilla(
        lambda x, y: (x * x - y * y) / 2, 7, 7)
    figuras.dibujar_malla(lienzo, vertices, aristas, theta=0.4, escala=49)
    texto(lienzo, pequena, f'{len(caras)} caras triangulares', (8, 110))

    # 11: superficie paramétrica con rotación, proyección y paso a píxel.
    lienzo = panel(ventana, fuente, 10, '11. Malla paramétrica')
    vertices, aristas, caras = figuras.rejilla_parametrica(
        lambda u, v: (u, v, (u * u + v * v) / 3), 7, 7)
    proyectados = []
    for punto in vertices:
        rotado = figuras.rotar_z(punto, 0.6)
        plano = figuras.proyectar(rotado, oblicua=True)
        proyectados.append(figuras.pantalla(plano, (88, 76), 46))
    for a, b in aristas:
        puntos = figuras.bresenham(*proyectados[a], *proyectados[b])
        figuras.dibujar_pixeles(lienzo, puntos, AZUL)
    texto(lienzo, pequena, 'Rotación y proyección', (16, 110))

    # 12: cápsula gruesa sin/con antialias por supermuestreo.
    lienzo = panel(ventana, fuente, 11, '12. Raster y antialias')
    figura = figuras.capsula((15, 8), (155, 27), 7)
    for factor, y in ((1, 15), (4, 65)):
        raster = figuras.rasterizar_capsula(
            (176, 36), figura, factor, AZUL, PANEL)
        figuras.dibujar_raster(lienzo.subsurface((0, y, 176, 36)), raster)
        texto(lienzo, pequena, f'Factor {factor} × {factor}', (8, y - 13))
    fraccion = figuras.cobertura(15, 5, figura, 4)
    dentro = figuras.contiene((15, 5), *figura)
    conteo = figuras.contar(15, 5, figura, 4)
    mezcla = figuras.mezclar_conteo(AZUL, PANEL, conteo, 16)
    texto(lienzo, pequena, f'Cobertura: {fraccion:.0%}', (8, 104), mezcla)

    texto(ventana, pequena,
          'X o Escape: salir | Geometría propia; Pygame presenta los píxeles.',
          (16, 581))


def main(argumentos=None):
    """Abre la ventana; opcionalmente guarda un PNG y sale sin esperar.

    Args:
        argumentos: Lista de argumentos CLI o None para usar los del sistema.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captura', type=Path, metavar='ARCHIVO.png',
                        help='Guardar la escena y cerrar automáticamente.')
    opciones = parser.parse_args(argumentos)
    pygame.init()
    try:
        ventana = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption('Ejemplo de figuras.py — 800 × 600')
        dibujar_ejemplos(ventana)
        pygame.display.flip()
        if opciones.captura is not None:
            pygame.image.save(ventana, str(opciones.captura))
            return
        reloj = pygame.time.Clock()
        ejecutando = True
        while ejecutando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    ejecutando = False
                elif (evento.type == pygame.KEYDOWN
                      and evento.key == pygame.K_ESCAPE):
                    ejecutando = False
            reloj.tick(60)
    finally:
        pygame.quit()


if __name__ == '__main__':
    main()
