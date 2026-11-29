"""Biblioteca didáctica de algoritmos gráficos, sin clases propias.

Copie SOLO este archivo junto a su programa y use ``import figuras``.
Los algoritmos no requieren Pygame. Para mostrar resultados instale pygame.
Coordenadas 2D enteras en píxeles: origen arriba a la izquierda, y hacia abajo.
DDA/Bresenham devuelven listas ordenadas; contornos y rellenos, conjuntos.
Bézier usa cuatro controles reales finitos; su raster es una aproximación.
La elipse usa muestreo trigonométrico unido por Bresenham, no punto medio.
Relleno: polígonos simples, sin agujeros; no detecta autointersecciones.
Mallas: vértices, aristas y caras triangulares; wireframe sin ocultación.
Antialias: cápsula de ancho positivo, factor entero entre 1 y 16.

Ejemplo (en una ventana Pygame creada por el estudiante)::

    import figuras
    puntos = figuras.bresenham(20, 20, 200, 100)
    figuras.dibujar_pixeles(ventana, puntos, (255, 0, 0))
    figuras.dibujar_pixeles(ventana, figuras.circunferencia(150, 150, 40),
                           (0, 180, 255))

``python figuras.py`` ejecuta una demostración opcional.
Importar no abre ventanas.
Fuente: Codigos_Unidad_4_Algoritmos_Graficos_Pygame, capítulos 1 a 6.
"""

from fractions import Fraction
from math import ceil, cos, floor, isfinite, pi, sin
from numbers import Real


# Capitulo_02/algoritmos.py


def redondear(valor):
    """Entero mas cercano; si hay empate, elegir hacia +infinito."""
    return floor(valor + 0.5)


def dda(x0, y0, x1, y1):
    """DDA por muestras: incluye ambos extremos y acepta un punto."""
    validar_enteros(x0, y0, x1, y1)
    dx = x1 - x0
    dy = y1 - y0
    pasos = max(abs(dx), abs(dy))
    if pasos == 0:
        return [(x0, y0)]
    puntos = []
    for k in range(pasos + 1):
        x = x0 + (k * dx) / pasos
        y = y0 + (k * dy) / pasos
        puntos.append((redondear(x), redondear(y)))
    puntos[0] = (x0, y0)
    puntos[-1] = (x1, y1)
    return puntos


def bresenham(x0, y0, x1, y1):
    """Bresenham entero para los ocho octantes y el punto."""
    validar_enteros(x0, y0, x1, y1)
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    error = dx + dy
    puntos = []
    while True:
        puntos.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        doble = 2 * error
        if doble >= dy:
            error += dy
            x0 += sx
        if doble <= dx:
            error += dx
            y0 += sy
    return puntos


# Capitulo_03/algoritmos.py


def validar_enteros(*valores):
    """Comprueba coordenadas enteras; rechaza booleanos con TypeError."""
    if any(type(v) is not int for v in valores):
        raise TypeError('Se requieren enteros, no booleanos.')


def segmento(a, b):
    """Orientacion canonica: mismos empates al invertir la arista."""
    a, b = sorted((a, b))
    return set(bresenham(*a, *b))


def ocho(cx, cy, x, y):
    """Devuelve el conjunto de ocho simetrías respecto al centro (cx, cy)."""
    return {(cx + a, cy + b) for a, b in (
        (x, y), (y, x), (-x, y), (-y, x),
        (x, -y), (y, -x), (-x, -y), (-y, -x))}


def pasos_circunferencia(r):
    """Devuelve estados (x, y, decisión) de Bresenham para radio entero."""
    validar_enteros(r)
    if r < 0:
        raise ValueError('El radio no puede ser negativo.')
    x, y, d = 0, r, 3 - 2 * r
    pasos = []
    while x <= y:
        pasos.append((x, y, d))
        if d < 0:
            d += 4 * x + 6
        else:
            d += 4 * (x - y) + 10
            y -= 1
        x += 1
    return pasos


def circunferencia(cx, cy, r):
    """Devuelve píxeles del borde circular de centro entero y radio >= 0."""
    validar_enteros(cx, cy, r)
    puntos = set()
    for x, y, d in pasos_circunferencia(r):
        puntos.update(ocho(cx, cy, x, y))
    return puntos


def muestras_elipse(rx, ry):
    """Radios positivos; muestreo, no exactitud de curva implicita."""
    validar_enteros(rx, ry)
    if rx <= 0 or ry <= 0:
        raise ValueError('El muestreo exige radios positivos.')
    n = 4 * ceil(pi * max(rx, ry) / 2)
    return [(redondear(rx * cos(2 * pi * k / n)),
             redondear(ry * sin(2 * pi * k / n)))
            for k in range(n)]


def elipse(cx, cy, rx, ry):
    """Devuelve borde elíptico muestreado; radios nulos producen segmentos."""
    validar_enteros(cx, cy, rx, ry)
    if rx < 0 or ry < 0:
        raise ValueError('Los radios no pueden ser negativos.')
    if rx == 0 or ry == 0:
        return segmento((cx - rx, cy - ry), (cx + rx, cy + ry))
    muestras = muestras_elipse(rx, ry)
    locales = contorno(muestras)
    return {(cx + x, cy + y) for x, y in locales}


def vertices_enteros(vertices):
    """Valida una secuencia no vacía de pares enteros y devuelve una lista."""
    vertices = [tuple(p) for p in vertices]
    if not vertices or any(len(p) != 2 for p in vertices):
        raise ValueError('Se requiere al menos un par (x, y).')
    for x, y in vertices:
        validar_enteros(x, y)
    return vertices


def contorno(vertices):
    """Devuelve el conjunto de píxeles de las aristas del polígono cerrado."""
    vertices = vertices_enteros(vertices)
    puntos = set()
    for a, b in zip(vertices, vertices[1:] + vertices[:1]):
        puntos.update(segmento(a, b))
    return puntos


def triangulo(a, b, c):
    """Devuelve el borde del triángulo con vértices enteros a, b y c."""
    return contorno([a, b, c])


def rectangulo(x0, y0, x1, y1):
    """Devuelve el borde del rectángulo definido por esquinas opuestas."""
    return contorno([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def cruces_fila(vertices, y):
    """Precondicion: vertices de poligono simple, sin agujeros."""
    cruces = []
    for (x0, y0), (x1, y1) in zip(
            vertices, vertices[1:] + vertices[:1]):
        if y0 == y1:
            continue
        if min(y0, y1) <= y < max(y0, y1):
            x = Fraction(x0) + Fraction((y - y0) * (x1 - x0),
                                        y1 - y0)
            cruces.append(x)
    return sorted(cruces)


def relleno(vertices):
    """Interior semiabierto union borde rasterizado: no antialiasing.

    Dominio: poligono simple, >=3 vertices, area no nula, sin agujeros.
    No se detectan autointersecciones: comprobar esa precondicion.
    """
    vertices = vertices_enteros(vertices)
    area2 = sum(a[0] * b[1] - b[0] * a[1]
                for a, b in zip(vertices, vertices[1:] + vertices[:1]))
    if len(vertices) < 3 or area2 == 0:
        raise ValueError('Se requieren >=3 vertices y area no nula.')
    puntos = contorno(vertices)
    for y in range(min(p[1] for p in vertices),
                   max(p[1] for p in vertices)):
        cruces = cruces_fila(vertices, y)
        if len(cruces) % 2:
            raise ValueError('Numero impar de cruces: entrada invalida.')
        for izquierda, derecha in zip(cruces[::2], cruces[1::2]):
            for x in range(ceil(izquierda), ceil(derecha)):
                puntos.add((x, y))
    return puntos


# Capitulo_04/algoritmos.py


def numero_finito(valor):
    """Indica si valor es un real finito, excluyendo booleanos."""
    return (isinstance(valor, Real) and not isinstance(valor, bool)
            and isfinite(valor))


def validar_punto(punto):
    """Devuelve un par real finito; lanza ValueError si no es válido."""
    if len(punto) != 2 or not all(numero_finito(v) for v in punto):
        raise ValueError("Cada punto requiere dos coordenadas finitas")
    return tuple(punto)


def validar_controles(controles):
    """Valida y devuelve los cuatro controles 2D de una Bézier cúbica."""
    if len(controles) != 4:
        raise ValueError("Una cubica requiere cuatro controles")
    return tuple(validar_punto(p) for p in controles)


def validar_t(t):
    """Exige parámetro real finito en [0, 1]; lanza ValueError fuera de él."""
    if not numero_finito(t) or not 0 <= t <= 1:
        raise ValueError("t debe ser finito y estar entre 0 y 1")


def interpolar(a, b, t):
    """Combinacion convexa; conserva aritmetica racional si se recibe."""
    a, b = validar_punto(a), validar_punto(b)
    validar_t(t)
    return tuple((1 - t) * x + t * y for x, y in zip(a, b))


def niveles_casteljau(controles, t):
    """Devuelve niveles de 4, 3, 2 y 1 puntos, respectivamente."""
    validar_t(t)
    niveles = [validar_controles(controles)]
    for _ in range(3):
        previo = niveles[-1]
        nivel = tuple(interpolar(a, b, t)
                      for a, b in zip(previo, previo[1:]))
        niveles.append(nivel)
    return niveles


def bezier_casteljau(controles, t):
    """Evalúa una Bézier cúbica en t y devuelve su par (x, y)."""
    return niveles_casteljau(controles, t)[-1][0]


def bezier_bernstein(controles, t):
    """Evalúa una Bézier cúbica con los cuatro polinomios de Bernstein."""
    controles = validar_controles(controles)
    validar_t(t)
    u = 1 - t
    pesos = (u ** 3, 3 * u ** 2 * t, 3 * u * t ** 2, t ** 3)
    return tuple(sum(w * p[eje] for w, p in zip(pesos, controles))
                 for eje in range(2))


def muestrear(controles, n):
    """n intervalos uniformes en t: n+1 muestras, no en longitud."""
    controles = validar_controles(controles)
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n debe ser un entero mayor o igual a 1")
    muestras = [bezier_casteljau(controles, k / n)
                for k in range(n + 1)]
    muestras[0], muestras[-1] = controles[0], controles[-1]
    return muestras


def rasterizar_bezier(controles, n):
    """Aproximacion poligonal conectada; no es la curva exacta."""
    muestras = muestrear(controles, n)
    vertices = [tuple(redondear(v) for v in p) for p in muestras]
    pixeles = []
    for a, b in zip(vertices, vertices[1:]):
        tramo = bresenham(*a, *b)
        pixeles.extend(tramo if not pixeles else tramo[1:])
    return pixeles


def tangentes(controles):
    """Derivadas en 0 y 1; pueden ser el vector cero."""
    p0, p1, p2, p3 = validar_controles(controles)
    return (tuple(3 * (b - a) for a, b in zip(p0, p1)),
            tuple(3 * (b - a) for a, b in zip(p2, p3)))


# Capitulo_05/algoritmos.py


def real_finito(x):
    """Convierte un real finito a float; rechaza booleanos y no finitos."""
    if isinstance(x, bool) or not isinstance(x, Real) or not isfinite(x):
        raise ValueError("Se requiere un numero real finito")
    return float(x)


def rejilla_parametrica(S, nx, ny, limites=(-1, 1, -1, 1)):
    """V,E,F de S(u,v); conectividad no garantiza regularidad de S."""
    for n in (nx, ny):
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError("Los intervalos deben ser enteros positivos")
    if len(limites) != 4:
        raise ValueError("Se requieren xmin, xmax, ymin, ymax")
    xmin, xmax, ymin, ymax = map(real_finito, limites)
    if not xmin < xmax or not ymin < ymax:
        raise ValueError("Los intervalos deben ser crecientes")
    vertices = []
    for j in range(ny + 1):
        y = ymin + (ymax - ymin) * j / ny
        for i in range(nx + 1):
            x = xmin + (xmax - xmin) * i / nx
            punto = S(real_finito(x), real_finito(y))
            if len(punto) != 3:
                raise ValueError("S debe devolver tres coordenadas")
            vertices.append(tuple(map(real_finito, punto)))
    caras = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            b, c = a + 1, a + nx + 1
            d = c + 1
            caras.extend(((a, b, d), (a, d, c)))
    aristas = set()
    for a, b, c in caras:
        for p, q in ((a, b), (b, c), (c, a)):
            aristas.add((min(p, q), max(p, q)))
    return vertices, sorted(aristas), caras


def rejilla(f, nx, ny, limites=(-1, 1, -1, 1)):
    """Grafica z=f(x,y), orientacion +z, diagonal a-d."""
    return rejilla_parametrica(lambda x, y: (x, y, f(x, y)),
                               nx, ny, limites)


def rotar_z(punto, theta):
    """Transformacion del modelo: Rz(theta); theta en radianes."""
    if len(punto) != 3:
        raise ValueError("Se requieren tres coordenadas")
    x, y, z = map(real_finito, punto)
    t = real_finito(theta)
    c, s = cos(t), sin(t)
    return (real_finito(c*x - s*y), real_finito(s*x + c*y), z)


def proyectar(punto, oblicua=True):
    """Vista fija (X,Y,D)=(x,z,y); plano oblicuo u ortografico."""
    if len(punto) != 3:
        raise ValueError("Se requieren tres coordenadas")
    x, y, z = map(real_finito, punto)
    if not isinstance(oblicua, bool):
        raise ValueError("oblicua debe ser bool")
    if not oblicua:
        return x, z
    return real_finito(x + y/2), real_finito(z + y/4)


def pantalla(punto, centro=(320, 220), escala=150):
    """Plano -> pixel; y invertida y empate de redondeo hacia +infinito."""
    if len(punto) != 2 or len(centro) != 2:
        raise ValueError("Se requieren pares de coordenadas")
    x, y = map(real_finito, punto)
    cx, cy = map(real_finito, centro)
    s = real_finito(escala)
    if s <= 0:
        raise ValueError("La escala debe ser positiva")
    return (redondear(real_finito(cx + s*x)),
            redondear(real_finito(cy - s*y)))


def dibujar(superficie, vertices, aristas, theta=0, escala=150,
            oblicua=True):
    """Wireframe: todas las aristas, incluso las que quedarian ocultas."""
    ancho, alto = superficie.get_size()
    centro = (ancho/2, alto/2)
    puntos = [pantalla(proyectar(rotar_z(p, theta), oblicua),
                       centro, escala)
              for p in vertices]
    for a, b in aristas:
        for x, y in bresenham(*puntos[a], *puntos[b]):
            if 0 <= x < ancho and 0 <= y < alto:
                superficie.set_at((x, y), (38, 210, 196))
    return puntos


# Capitulo_06/geometria.py


LIMITE = 1_000_000


def real(valor):
    """Convierte un real a float dentro de ±LIMITE; lanza ValueError."""
    if isinstance(valor, bool) or not isinstance(valor, Real):
        raise ValueError('Se requiere un real finito.')
    if not isfinite(valor) or abs(valor) > LIMITE:
        raise ValueError('Real fuera del dominio ±1e6.')
    return float(valor)


def punto(p):
    """Valida y devuelve un par real con coordenadas dentro de ±LIMITE."""
    try:
        if len(p) != 2:
            raise ValueError('Punto de dos componentes.')
        return real(p[0]), real(p[1])
    except TypeError as exc:
        raise ValueError('Punto de dos componentes.') from exc


def capsula(a, b, ancho):
    """Devuelve (a, b, ancho) validado; ancho real estrictamente positivo."""
    a, b, ancho = punto(a), punto(b), real(ancho)
    if ancho <= 0:
        raise ValueError('Ancho estrictamente positivo.')
    return a, b, ancho


def dentro_validado(x, y, figura):
    """Interna: figura y muestra ya validadas por el llamador."""
    a, b, ancho = figura
    dx, dy = b[0] - a[0], b[1] - a[1]
    longitud2 = dx * dx + dy * dy
    t = 0.0
    if longitud2:
        t = ((x - a[0]) * dx + (y - a[1]) * dy) / longitud2
        t = max(0.0, min(1.0, t))
    ex = x - (a[0] + t * dx)
    ey = y - (a[1] + t * dy)
    return ex * ex + ey * ey <= (ancho / 2) ** 2


def contiene(p, a, b, ancho):
    """Indica si el punto p está dentro o en el borde de la cápsula."""
    x, y = punto(p)
    return dentro_validado(x, y, capsula(a, b, ancho))


# Capitulo_06/raster.py


def entero(valor, minimo, maximo):
    """Devuelve un entero en [minimo, maximo]; rechaza otros valores."""
    if type(valor) is not int or not minimo <= valor <= maximo:
        raise ValueError('Entero fuera del intervalo permitido.')
    return valor


def muestras(x, y, factor):
    """Devuelve factor² centros de subpíxeles del píxel entero (x, y)."""
    entero(x, -999_999, 999_999)
    entero(y, -999_999, 999_999)
    entero(factor, 1, 16)
    return [(x - 0.5 + (i + 0.5) / factor,
             y - 0.5 + (j + 0.5) / factor)
            for j in range(factor) for i in range(factor)]


def contar(x, y, figura, factor):
    """Cuenta submuestras interiores de una cápsula en el píxel (x, y)."""
    figura = capsula(*figura)
    return sum(dentro_validado(sx, sy, figura)
               for sx, sy in muestras(x, y, factor))


def cobertura(x, y, figura, factor):
    """Devuelve la fracción de submuestras interiores, entre cero y uno."""
    return contar(x, y, figura, factor) / factor ** 2


def color(rgb):
    """Valida y devuelve una tupla RGB de enteros en [0, 255]."""
    try:
        if len(rgb) != 3:
            raise ValueError('RGB de tres componentes.')
        return tuple(entero(v, 0, 255) for v in rgb)
    except TypeError as exc:
        raise ValueError('RGB de tres componentes.') from exc


def mezclar_conteo(frente, fondo, k, n):
    """Mezcla exacta racional k/n, empate hacia arriba sin error float."""
    frente, fondo = color(frente), color(fondo)
    entero(n, 1, 256)
    entero(k, 0, n)
    return tuple((2 * (k * f + (n - k) * b) + n) // (2 * n)
                 for f, b in zip(frente, fondo))


def rasterizar_capsula(tamano, figura, factor, frente, fondo):
    """Lista por filas (x,y,RGB,k): recorte al framebuffer, no al modelo."""
    ancho, alto = tamano
    entero(ancho, 1, 2048)
    entero(alto, 1, 2048)
    entero(factor, 1, 16)
    figura = capsula(*figura)
    frente, fondo = color(frente), color(fondo)
    pixeles = []
    for y in range(alto):
        for x in range(ancho):
            k = contar(x, y, figura, factor)
            rgb = mezclar_conteo(frente, fondo, k, factor ** 2)
            pixeles.append((x, y, rgb, k))
    return pixeles


# Presentación: Pygame recibe píxeles calculados por nuestros algoritmos.
def pintar_pixel(superficie, x, y, color):
    """Pinta un píxel entero dentro de la superficie; devuelve bool."""
    if type(x) is not int or type(y) is not int:
        return False
    ancho, alto = superficie.get_size()
    if not (0 <= x < ancho and 0 <= y < alto):
        return False
    superficie.set_at((x, y), color)
    return True


def a_pantalla(x, y, ox, oy):
    """Coordenadas cartesianas -> píxel respecto al origen (ox, oy)."""
    return ox + x, oy - y


def dibujar_pixeles(superficie, puntos, color):
    """Pinta pares (x,y), recorta a la superficie y devuelve conteo pintado."""
    cantidad = 0
    for x, y in puntos:
        cantidad += pintar_pixel(superficie, x, y, color)
    return cantidad


def dibujar_raster(superficie, pixeles):
    """Pinta las filas (x,y,RGB,k) de rasterizar_capsula; devuelve conteo."""
    cantidad = 0
    for x, y, rgb, k in pixeles:
        cantidad += pintar_pixel(superficie, x, y, rgb)
    return cantidad


# Nombres explícitos y alias para facilitar la migración del material.
linea_dda = dda
linea_bresenham = bresenham
poligono = contorno
rellenar_poligono = relleno
bezier = rasterizar_bezier
rasterizar = rasterizar_bezier
rasterizar_antialias = rasterizar_capsula
dibujar_malla = dibujar
pintar_pixeles = dibujar_pixeles


def escena_ejemplo(superficie):
    """Compone ejemplos 2D, Bézier, wireframe y cápsula suavizada."""
    superficie.fill((245, 247, 250))
    azul, rojo, verde = (24, 92, 174), (200, 55, 65), (15, 140, 100)
    dibujar_pixeles(superficie, dda(20, 25, 200, 70), azul)
    dibujar_pixeles(superficie, bresenham(20, 70, 200, 25), rojo)
    dibujar_pixeles(superficie, circunferencia(80, 155, 48), azul)
    dibujar_pixeles(superficie, elipse(220, 155, 65, 35), verde)
    dibujar_pixeles(superficie, triangulo(
        (320, 100), (290, 200), (390, 190)), rojo)
    dibujar_pixeles(superficie, rectangulo(420, 110, 560, 190), azul)
    dibujar_pixeles(superficie, relleno([(30, 260), (100, 230), (140, 280),
                                         (80, 310), (25, 290)]), verde)
    controles = ((180, 310), (200, 210), (320, 370), (370, 260))
    dibujar_pixeles(superficie, rasterizar_bezier(controles, 100), rojo)
    # Panel local para la malla 3D.
    panel = superficie.subsurface((390, 225, 200, 120))
    vertices, aristas, caras = rejilla(lambda x, y: (x*x-y*y)/3, 6, 6)
    dibujar_malla(panel, vertices, aristas, theta=0.35, escala=48)
    raster = rasterizar_capsula((180, 36), capsula((12, 8), (165, 26), 7),
                                4, azul, (245, 247, 250))
    dibujar_raster(superficie.subsurface((20, 365, 180, 36)), raster)


def demo():
    """Ventana opcional. Cerrar con la X o Escape. Requiere pygame."""
    import pygame
    pygame.init()
    try:
        ventana = pygame.display.set_mode((620, 430))
        pygame.display.set_caption(
            'Figuras: algoritmos propios, funciones sin clases')
        escena_ejemplo(ventana)
        reloj = pygame.time.Clock()
        ejecutando = True
        while ejecutando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    ejecutando = False
                elif (evento.type == pygame.KEYDOWN
                      and evento.key == pygame.K_ESCAPE):
                    ejecutando = False
            pygame.display.flip()
            reloj.tick(60)
    finally:
        pygame.quit()


if __name__ == '__main__':
    demo()
