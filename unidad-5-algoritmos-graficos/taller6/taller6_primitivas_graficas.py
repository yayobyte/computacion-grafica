"""
Taller 6 - Figuras con primitivas gráficas (Computación Gráfica, UTP).

Enunciado: "Elaborar las siguientes figuras usando primitivas gráficas".
Se eligen las dos figuras de la primera fila: el ROBOT y la TORRE CON CASA.

El programa abre una ventana de 800 × 600 con las dos figuras juntas: el robot
en la mitad izquierda y la torre en la derecha. Se cierra con la X o con Escape.

-------------------------------------------------------------------------------
PRIMITIVAS USADAS (todas de figuras.py, el código base del profesor)
-------------------------------------------------------------------------------
Primitiva              | Algoritmo                         | Dónde se usa
-----------------------+-----------------------------------+--------------------------------
bresenham              | Bresenham entero                  | dientes, barras de las manos, aristas
                       |                                   | y techo de la torre, suelo
rectangulo             | 4 segmentos de Bresenham          | cabeza, cuerpo, brazos, piernas,
                       |                                   | paredes de la casa
circunferencia         | punto medio + 8 simetrías         | antena, ojos, botones, hombros, muñecas
triangulo              | 3 segmentos de Bresenham          | triángulos del pecho, pies, frontón
contorno               | polígono cerrado                  | cornisa, ventanas inclinadas, techo de la casa
rasterizar_bezier      | Bézier cúbica (De Casteljau)      | ojos cerrados "◠" del robot
relleno                | scanline                          | silueta de la casa (oculta la torre detrás)

Ninguna figura usa pygame.draw: Pygame solo pinta los píxeles que calculan
estos algoritmos.

-------------------------------------------------------------------------------
DECISIONES Y SUPUESTOS
-------------------------------------------------------------------------------
- "1 unidad" en el enunciado es el valor de cada figura en la nota, no una
  medida. Las medidas se tomaron de la figura del enunciado ampliada 3 veces.
- Escala y traslación: cada figura se describe con esas medidas y se lleva a
  la ventana con  X = origenX + (x - centroX)·escala,  Y = origenY + (y - topeY)·escala
  (crearTransformacion). El robot se centra en x = 200 y la torre en x = 600,
  una en cada mitad; con escalas 0.60 y 0.58 ambas quedan sobre el mismo suelo.
- Simetría: el lado derecho del robot y las ventanas izquierdas de la torre
  se obtienen reflejando el otro lado:  x' = 2·eje − x.
- Grosor: las primitivas dan líneas de 1 píxel; cada punto se pinta como un
  bloque de 2 × 2 (dibujarConGrosor) para parecerse al trazo del enunciado.
- Líneas ocultas (algoritmo del pintor): la torre se dibuja completa, luego
  se rellena la silueta de la casa con el color de fondo (borra lo que queda
  detrás) y por último se dibuja la casa.

-------------------------------------------------------------------------------
CASOS DE PRUEBA
-------------------------------------------------------------------------------
Caso                                   | Resultado esperado
---------------------------------------+-------------------------------------------
Ejecutar el programa                   | una ventana con el robot y la torre juntos
Robot                                  | completo y simétrico respecto a x = 200
Torre                                  | la casa tapa la base de la torre
Ningún punto queda fuera de 800 × 600  | todos los puntos calculados se pintan
Las figuras no se cruzan               | robot en x < 400, torre en x ≥ 400
Cerrar con X o Escape                  | el programa termina

-------------------------------------------------------------------------------
CONCLUSIÓN
-------------------------------------------------------------------------------
Dos dibujos complejos se reducen a unas pocas primitivas (segmentos,
circunferencias, polígonos y una curva), más dos transformaciones
(escala-traslación y reflexión) y un relleno para ocultar lo que queda detrás.

Herramientas: Python 3, pygame-ce, figuras.py (código base del profesor).
Asistencia de IA: Claude Opus 5.5 (Anthropic).
"""

import pygame

import figuras

ANCHO_VENTANA = 800
ALTO_VENTANA = 600
FONDO = (255, 255, 255)
TINTA = (25, 25, 25)
GROSOR = 2  # lado, en píxeles, del bloque con que se pinta cada punto

ROBOT_EJE = 425  # eje de simetría vertical del robot (medidas del enunciado)
TORRE_EJE = 517  # arista central de la torre


# =============================================================================
# 1. LÓGICA: puntos de cada figura (no abre ventanas ni imprime)
# =============================================================================

def crearTransformacion(escala, centroX, topeY, origenX, origenY):
    """Devuelve p(x, y) y m(longitud), que llevan medidas del enunciado a píxeles.

    Escala alrededor de (centroX, topeY) y traslada ese punto a (origenX, origenY).
    round() devuelve enteros, que es lo que exigen las primitivas.
    """
    def p(x, y):
        return (round(origenX + (x - centroX) * escala),
                round(origenY + (y - topeY) * escala))

    def m(longitud):
        return max(1, round(longitud * escala))

    return p, m


def reflejar(x, eje):
    """Reflexión respecto a la recta vertical x = eje."""
    return 2 * eje - x


def rectanguloEn(p, x0, y0, x1, y1):
    return figuras.rectangulo(*p(x0, y0), *p(x1, y1))


def circunferenciaEn(p, m, cx, cy, r):
    return figuras.circunferencia(*p(cx, cy), m(r))


def lineaEn(p, x0, y0, x1, y1):
    return figuras.bresenham(*p(x0, y0), *p(x1, y1))


def triangulo(p, a, b, c):
    return figuras.triangulo(p(*a), p(*b), p(*c))


def poligono(p, vertices):
    return figuras.contorno([p(x, y) for x, y in vertices])


def ojoCerrado(p, cx, cy):
    """Ojo "◠": arco hecho con una Bézier cúbica de cuatro puntos de control."""
    controles = [p(cx - 13, cy + 4), p(cx - 8, cy - 12), p(cx + 8, cy - 12), p(cx + 13, cy + 4)]
    return figuras.rasterizar_bezier(controles, 30)


def ladoRobot(p, m, derecho):
    """Hombro, brazo, mano, pierna y pie de un lado del robot.

    Las medidas son las del lado izquierdo; el derecho se obtiene reflejando x.
    """
    def x(valor):
        return reflejar(valor, ROBOT_EJE) if derecho else valor

    return [
        rectanguloEn(p, x(210), 353, x(245), 377),       # unión hombro-cuerpo
        circunferenciaEn(p, m, x(175), 365, 40),          # hombro
        circunferenciaEn(p, m, x(175), 365, 17),          # centro del hombro
        rectanguloEn(p, x(156), 405, x(192), 422),       # unión hombro-brazo
        rectanguloEn(p, x(146), 422, x(198), 607),       # brazo
        rectanguloEn(p, x(160), 607, x(185), 628),       # unión brazo-muñeca
        circunferenciaEn(p, m, x(172), 650, 22),          # muñeca
        rectanguloEn(p, x(122), 645, x(140), 700),       # pinza exterior
        rectanguloEn(p, x(199), 645, x(217), 700),       # pinza interior
        lineaEn(p, x(140), 648, x(150), 648),             # barra muñeca-pinza
        lineaEn(p, x(194), 648, x(199), 648),
        rectanguloEn(p, x(307), 685, x(362), 820),       # pierna
        triangulo(p, (x(185), 890), (x(362), 820), (x(362), 890)),  # pie
    ]


def capasRobot(origenX=200, origenY=45, escala=0.60):
    """Capas (puntos, color) del robot, en orden de dibujo.

    Por defecto ocupa la mitad izquierda de la ventana, centrado en x = 200.
    """
    p, m = crearTransformacion(escala, ROBOT_EJE, 45, origenX, origenY)
    piezas = [
        circunferenciaEn(p, m, 425, 72, 22),              # antena: bola
        rectanguloEn(p, 418, 94, 432, 148),               # antena: palo
        rectanguloEn(p, 287, 148, 562, 298),              # cabeza
        rectanguloEn(p, 368, 253, 482, 284),              # boca
        rectanguloEn(p, 344, 298, 506, 325),              # cuello
        rectanguloEn(p, 245, 325, 605, 685),              # cuerpo
        rectanguloEn(p, 283, 380, 568, 478),              # panel del pecho
    ]
    for cx in (353, 497):                                 # ojos
        piezas += [circunferenciaEn(p, m, cx, 203, 33), ojoCerrado(p, cx, 203)]
    for x in (396, 425, 454):                             # dientes
        piezas.append(lineaEn(p, x, 253, x, 284))
    for cx in (334, 395, 455, 516):                       # triángulos del panel (simétricos en 425)
        piezas.append(triangulo(p, (cx - 22, 440), (cx, 407), (cx + 22, 440)))
    for cx in (363, 425, 487):                            # botones
        piezas.append(circunferenciaEn(p, m, cx, 615, 16))
    piezas += ladoRobot(p, m, derecho=False) + ladoRobot(p, m, derecho=True)
    return [(puntos, TINTA) for puntos in piezas]


# Ventanas de la cara derecha de la torre (4 vértices); las izquierdas se reflejan
VENTANAS_DERECHAS = [
    [(557, 345), (595, 352), (600, 453), (560, 447)],
    [(561, 541), (609, 548), (614, 645), (564, 640)],
    [(568, 743), (623, 748), (628, 846), (571, 840)],
]

# Silueta de la casa: frontón + techo + paredes (polígono simple)
SILUETA_CASA = [(125, 925), (125, 800), (180, 705), (400, 705), (455, 800), (455, 925)]


def capasTorre(origenX=600, origenY=45, escala=0.58):
    """Capas (puntos, color) de la torre con casa, en orden de dibujo.

    Por defecto ocupa la mitad derecha de la ventana, centrada en x = 600.
    Algoritmo del pintor: primero la torre completa, luego la silueta de la casa
    rellena con el color de fondo (borra la base de la torre) y encima la casa.
    """
    p, m = crearTransformacion(escala, 432, 50, origenX, origenY)
    torre = [
        lineaEn(p, 420, 265, 337, 924),                   # arista izquierda
        lineaEn(p, 615, 265, 697, 924),                   # arista derecha
        lineaEn(p, TORRE_EJE, 55, TORRE_EJE, 924),        # arista central
        lineaEn(p, 517, 55, 392, 240),                    # techo: lado izquierdo
        lineaEn(p, 517, 55, 642, 240),                    # techo: lado derecho (sin base:
                                                          # la cornisa cierra la pirámide)
        poligono(p, [(392, 240), (517, 208), (642, 240),  # cornisa
                     (615, 265), (517, 245), (420, 265)]),
    ]
    for ventana in VENTANAS_DERECHAS:
        torre.append(poligono(p, ventana))
        torre.append(poligono(p, [(reflejar(x, TORRE_EJE), y) for x, y in ventana]))

    casa = [
        rectanguloEn(p, 125, 800, 235, 925),                         # pared frontal
        triangulo(p, (125, 800), (180, 705), (235, 800)),            # frontón
        rectanguloEn(p, 235, 800, 455, 925),                         # pared lateral
        poligono(p, [(180, 705), (400, 705), (455, 800), (235, 800)]),  # techo
    ]
    borrado = figuras.relleno([p(x, y) for x, y in SILUETA_CASA])
    suelo = lineaEn(p, 115, 924, 750, 924)

    return ([(puntos, TINTA) for puntos in torre]
            + [(borrado, FONDO)]
            + [(puntos, TINTA) for puntos in casa]
            + [(suelo, TINTA)])


# =============================================================================
# 2. PRESENTACIÓN (Pygame solo pinta los píxeles calculados)
# =============================================================================

def dibujarConGrosor(superficie, puntos, color, grosor=GROSOR):
    """Pinta cada punto como un bloque grosor × grosor con pintar_pixel."""
    for x, y in puntos:
        for dx in range(grosor):
            for dy in range(grosor):
                figuras.pintar_pixel(superficie, x + dx, y + dy, color)


def dibujarCapas(superficie, capas):
    superficie.fill(FONDO)
    for puntos, color in capas:
        dibujarConGrosor(superficie, puntos, color, GROSOR if color == TINTA else 1)


def esperarCierre():
    """Mantiene la ventana abierta hasta la X o Escape."""
    reloj = pygame.time.Clock()
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT or (evento.type == pygame.KEYDOWN
                                              and evento.key == pygame.K_ESCAPE):
                return
        reloj.tick(30)


def mostrarFiguras(capas):
    """Abre la ventana de 800 × 600 con las figuras y espera a que se cierre."""
    pygame.init()
    try:
        ventana = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
        pygame.display.set_caption("Taller 6 · Robot y torre con casa")
        dibujarCapas(ventana, capas)
        pygame.display.flip()
        esperarCierre()
    finally:
        pygame.quit()


# =============================================================================
# 3. PROGRAMA PRINCIPAL
# =============================================================================

if __name__ == "__main__":
    print("Mostrando el robot y la torre con casa. Cierra la ventana con la X o Escape.")
    try:
        mostrarFiguras(capasRobot() + capasTorre())
    except KeyboardInterrupt:
        print("\nPrograma interrumpido.")
