"""
Interfaz del graficador: botones, barra de herramientas, paleta y lienzo.

Este módulo es la PRESENTACIÓN. Usa pygame para mostrar cosas en la ventana,
pero no calcula ninguna figura: los píxeles vienen de modelo.py y se pintan
con figuras.dibujar_pixeles (que usa Surface.set_at, píxel por píxel).

Ninguna figura usa pygame.draw. Incluso los íconos de los botones se dibujan
con los algoritmos de figuras.py. Para el "chrome" de la interfaz (fondo de
los paneles, marcos de los botones, muestras de color) se usa Surface.fill,
que rellena rectángulos y no es una primitiva de figuras.

Distribución de la ventana (800 × 600, como el boceto del enunciado):

    0      50                                        750    800
    +------+------------------------------------------+------+
    | barra|                                          |paleta|
    | de   |              LIENZO (700 × 576)          |  de  |
    | herra|                                          |colo- |
    | mien-|                                          | res  |
    | tas  +------------------------------------------+      |
    |      | barra de estado (700 × 24)               |      |
    +------+------------------------------------------+------+

Herramientas / Asistencia de IA: ver encabezado de graficador.py.
"""

import pygame

import figuras

# ---------------------------------------------------------------------------
# Medidas y colores de la interfaz
# ---------------------------------------------------------------------------

ANCHO_VENTANA = 800
ALTO_VENTANA = 600
ANCHO_PANEL = 50          # ancho de la barra izquierda y de la paleta derecha
ALTO_ESTADO = 24          # alto de la barra de estado bajo el lienzo
LADO_BOTON = 44           # botones y muestras de color son cuadrados de 44 px
MARGEN_BOTON = 3          # espacio entre el borde del panel y el botón

RECT_BARRA = pygame.Rect(0, 0, ANCHO_PANEL, ALTO_VENTANA)
RECT_PALETA = pygame.Rect(ANCHO_VENTANA - ANCHO_PANEL, 0, ANCHO_PANEL, ALTO_VENTANA)
RECT_LIENZO = pygame.Rect(ANCHO_PANEL, 0, ANCHO_VENTANA - 2 * ANCHO_PANEL,
                          ALTO_VENTANA - ALTO_ESTADO)
RECT_ESTADO = pygame.Rect(ANCHO_PANEL, RECT_LIENZO.bottom, RECT_LIENZO.width,
                          ALTO_ESTADO)

BLANCO = (255, 255, 255)
FONDO_PANEL = (200, 200, 200)
FONDO_BOTON = (235, 235, 235)
BOTON_ENCIMA = (215, 228, 245)      # mouse encima del botón
BOTON_ACTIVO = (170, 200, 240)      # herramienta seleccionada
MARCO = (60, 60, 60)
MARCO_ACTIVO = (20, 80, 200)
TINTA_ICONO = (20, 20, 20)
TEXTO_TECLA = (110, 110, 110)
FONDO_ESTADO = (45, 45, 50)
TEXTO_ESTADO = (235, 235, 235)
COLOR_GUIA = (170, 170, 170)        # polígono de control y líneas auxiliares
COLOR_LIMPIAR = (200, 40, 40)

# Los 8 colores del boceto del enunciado, de arriba hacia abajo.
COLORES = [
    ("amarillo", (255, 255, 0)),
    ("azul", (68, 114, 196)),
    ("rojo", (255, 0, 0)),
    ("verde", (0, 176, 80)),
    ("naranja", (255, 192, 0)),
    ("blanco", (255, 255, 255)),
    ("gris", (191, 191, 191)),
    ("negro", (0, 0, 0)),
]


# ---------------------------------------------------------------------------
# Utilidades de dibujo de la interfaz
# ---------------------------------------------------------------------------

def marco(superficie, rect, color, grosor=1):
    """Dibuja el borde de un rectángulo con cuatro Surface.fill delgados."""
    superficie.fill(color, (rect.left, rect.top, rect.width, grosor))
    superficie.fill(color, (rect.left, rect.bottom - grosor, rect.width, grosor))
    superficie.fill(color, (rect.left, rect.top, grosor, rect.height))
    superficie.fill(color, (rect.right - grosor, rect.top, grosor, rect.height))


def crearIconos(fuente):
    """Crea los íconos de los botones (44 × 44) con los algoritmos de figuras.

    Devuelve un diccionario {nombre de la figura: Surface}. Cada ícono es una
    versión en miniatura de la figura, calculada con el mismo algoritmo.
    """
    def nuevo():
        icono = pygame.Surface((LADO_BOTON, LADO_BOTON), pygame.SRCALPHA)
        return icono

    def conTexto(icono, texto):
        etiqueta = fuente.render(texto, True, TINTA_ICONO)
        icono.blit(etiqueta, ((LADO_BOTON - etiqueta.get_width()) // 2, 30))
        return icono

    iconos = {}

    icono = nuevo()
    figuras.dibujar_pixeles(icono, figuras.dda(8, 26, 36, 6), TINTA_ICONO)
    iconos["Línea DDA"] = conTexto(icono, "DDA")

    icono = nuevo()
    figuras.dibujar_pixeles(icono, figuras.bresenham(8, 26, 36, 6), TINTA_ICONO)
    iconos["Línea Bresenham"] = conTexto(icono, "BRE")

    icono = nuevo()
    controles = [(6, 32), (12, 0), (30, 44), (38, 10)]
    figuras.dibujar_pixeles(icono, figuras.rasterizar_bezier(controles, 24),
                            TINTA_ICONO)
    iconos["Curva Bézier"] = icono

    icono = nuevo()
    figuras.dibujar_pixeles(icono, figuras.rectangulo(10, 10, 34, 34), TINTA_ICONO)
    iconos["Rectángulo"] = icono

    icono = nuevo()
    relleno = figuras.relleno([(10, 10), (34, 10), (34, 34), (10, 34)])
    figuras.dibujar_pixeles(icono, relleno, (64, 64, 64))
    iconos["Rectángulo relleno"] = icono

    icono = nuevo()
    figuras.dibujar_pixeles(icono, figuras.circunferencia(22, 22, 13), TINTA_ICONO)
    iconos["Circunferencia"] = icono

    icono = nuevo()
    figuras.dibujar_pixeles(icono, figuras.elipse(22, 22, 16, 9), TINTA_ICONO)
    iconos["Elipse"] = icono

    icono = nuevo()
    figuras.dibujar_pixeles(icono, figuras.triangulo((10, 10), (10, 34), (34, 34)),
                            TINTA_ICONO)
    iconos["Triángulo rectángulo"] = icono

    icono = nuevo()
    figuras.dibujar_pixeles(icono, figuras.triangulo((22, 9), (9, 34), (35, 34)),
                            TINTA_ICONO)
    iconos["Triángulo"] = icono

    icono = nuevo()
    pentagono = [(22, 8), (36, 18), (31, 35), (13, 35), (8, 18)]
    figuras.dibujar_pixeles(icono, figuras.contorno(pentagono), TINTA_ICONO)
    iconos["Polígono"] = icono

    icono = nuevo()
    for x0, y0, x1, y1 in ((12, 8, 32, 28), (32, 8, 12, 28),
                           (13, 8, 33, 28), (33, 8, 13, 28)):
        figuras.dibujar_pixeles(icono, figuras.bresenham(x0, y0, x1, y1),
                                COLOR_LIMPIAR)
    iconos["Limpiar"] = conTexto(icono, "Limpiar")

    return iconos


# ---------------------------------------------------------------------------
# Botón
# ---------------------------------------------------------------------------

class Boton:
    """Botón cuadrado con ícono, tecla de atajo y descripción para la ayuda."""

    def __init__(self, rect, icono, clave, descripcion, tecla=""):
        """rect: posición en la ventana; clave: lo que devuelve al hacer clic."""
        self.rect = rect
        self.icono = icono
        self.clave = clave
        self.descripcion = descripcion
        self.tecla = tecla

    def contiene(self, posicion):
        """True si la posición (x, y) de la ventana cae sobre el botón."""
        return self.rect.collidepoint(posicion)

    def dibujar(self, superficie, fuente, activo=False, encima=False):
        """Pinta fondo, ícono, tecla de atajo y marco según su estado."""
        fondo = BOTON_ACTIVO if activo else BOTON_ENCIMA if encima else FONDO_BOTON
        superficie.fill(fondo, self.rect)
        superficie.blit(self.icono, self.rect.topleft)
        if self.tecla:
            etiqueta = fuente.render(self.tecla, True, TEXTO_TECLA)
            superficie.blit(etiqueta, (self.rect.right - etiqueta.get_width() - 2,
                                       self.rect.top + 1))
        if activo:
            marco(superficie, self.rect, MARCO_ACTIVO, 2)
        else:
            marco(superficie, self.rect, MARCO)


# ---------------------------------------------------------------------------
# Barra de herramientas (izquierda)
# ---------------------------------------------------------------------------

class BarraHerramientas:
    """Columna de botones: una herramienta por figura y el botón Limpiar."""

    CLAVE_LIMPIAR = "limpiar"

    def __init__(self, herramientas, iconos):
        """herramientas: lista (tecla, ClaseFigura) de modelo.HERRAMIENTAS."""
        self.botones = []
        paso = (ALTO_VENTANA - LADO_BOTON) // len(herramientas)
        for indice, (tecla, clase) in enumerate(herramientas):
            rect = pygame.Rect(MARGEN_BOTON, MARGEN_BOTON + indice * paso,
                               LADO_BOTON, LADO_BOTON)
            descripcion = f"{clase.NOMBRE} ({clase.ALGORITMO}) - tecla {tecla}"
            self.botones.append(Boton(rect, iconos[clase.NOMBRE], clase,
                                      descripcion, tecla))
        rect = pygame.Rect(MARGEN_BOTON, ALTO_VENTANA - LADO_BOTON - MARGEN_BOTON,
                           LADO_BOTON, LADO_BOTON)
        self.botones.append(Boton(rect, iconos["Limpiar"], self.CLAVE_LIMPIAR,
                                  "Limpiar el lienzo - tecla C"))

    def botonEn(self, posicion):
        """Botón bajo la posición dada, o None."""
        for boton in self.botones:
            if boton.contiene(posicion):
                return boton
        return None

    def dibujar(self, superficie, fuente, herramientaActual, posicionMouse):
        """Pinta el panel y resalta la herramienta activa y la que está bajo el mouse."""
        superficie.fill(FONDO_PANEL, RECT_BARRA)
        for boton in self.botones:
            boton.dibujar(superficie, fuente,
                          activo=boton.clave is herramientaActual,
                          encima=boton.contiene(posicionMouse))


# ---------------------------------------------------------------------------
# Paleta de colores (derecha)
# ---------------------------------------------------------------------------

class PaletaColores:
    """Columna de muestras de color; marca el color de la herramienta activa."""

    def __init__(self, colores=COLORES):
        """colores: lista (nombre, (r, g, b))."""
        self.muestras = []
        paso = (ALTO_VENTANA - 2 * MARGEN_BOTON) // len(colores)
        superior = (ALTO_VENTANA - paso * len(colores)) // 2
        for indice, (nombre, rgb) in enumerate(colores):
            rect = pygame.Rect(RECT_PALETA.left + MARGEN_BOTON + 3,
                               superior + indice * paso + (paso - LADO_BOTON + 6) // 2,
                               LADO_BOTON - 6, LADO_BOTON - 6)
            self.muestras.append((rect, nombre, rgb))

    def colorEn(self, posicion):
        """(nombre, rgb) de la muestra bajo la posición dada, o None."""
        for rect, nombre, rgb in self.muestras:
            if rect.collidepoint(posicion):
                return nombre, rgb
        return None

    def dibujar(self, superficie, colorActual):
        """Pinta las muestras; la del color actual lleva un marco azul grueso."""
        superficie.fill(FONDO_PANEL, RECT_PALETA)
        for rect, nombre, rgb in self.muestras:
            superficie.fill(rgb, rect)
            marco(superficie, rect, MARCO)
            if rgb == colorActual:
                marco(superficie, rect.inflate(8, 8), MARCO_ACTIVO, 3)


# ---------------------------------------------------------------------------
# Lienzo (centro)
# ---------------------------------------------------------------------------

class Lienzo:
    """Área de dibujo blanca.

    Tiene dos capas:
    - una superficie persistente donde quedan las figuras terminadas;
    - una vista previa que se pinta encima en cada cuadro (la figura que se
      está construyendo y sus guías) y que no modifica la capa persistente.
    Las coordenadas que maneja son locales: (0, 0) es la esquina superior
    izquierda del lienzo, no de la ventana.
    """

    def __init__(self, rect=RECT_LIENZO):
        """Crea la superficie blanca del tamaño del rectángulo del lienzo."""
        self.rect = rect
        self.superficie = pygame.Surface(rect.size)
        self.limpiar()

    def limpiar(self):
        """Deja el lienzo en blanco."""
        self.superficie.fill(BLANCO)

    def contiene(self, posicionVentana):
        """True si la posición de la ventana cae dentro del lienzo."""
        return self.rect.collidepoint(posicionVentana)

    def aLocal(self, posicionVentana):
        """Convierte coordenadas de la ventana a coordenadas del lienzo."""
        return (posicionVentana[0] - self.rect.left,
                posicionVentana[1] - self.rect.top)

    def pintar(self, pixeles, color):
        """Fija píxeles en la capa persistente; devuelve cuántos se pintaron."""
        return figuras.dibujar_pixeles(self.superficie, pixeles, color)

    def dibujar(self, ventana, vistaPrevia=None):
        """Copia el lienzo a la ventana y encima pinta la vista previa.

        vistaPrevia: (pixelesFigura, pixelesGuia, color) o None. Se pinta en
        una subsuperficie de la ventana, así dibujar_pixeles recorta lo que
        quede fuera del lienzo.
        """
        ventana.blit(self.superficie, self.rect.topleft)
        if vistaPrevia:
            pixelesFigura, pixelesGuia, color = vistaPrevia
            area = ventana.subsurface(self.rect)
            figuras.dibujar_pixeles(area, pixelesGuia, COLOR_GUIA)
            figuras.dibujar_pixeles(area, pixelesFigura, color)


# ---------------------------------------------------------------------------
# Barra de estado (debajo del lienzo)
# ---------------------------------------------------------------------------

class BarraEstado:
    """Franja inferior con la herramienta, el color y la ayuda del momento."""

    def dibujar(self, superficie, fuente, texto):
        """Pinta el fondo oscuro y el texto alineado a la izquierda."""
        superficie.fill(FONDO_ESTADO, RECT_ESTADO)
        etiqueta = fuente.render(texto, True, TEXTO_ESTADO)
        superficie.blit(etiqueta, (RECT_ESTADO.left + 8,
                                   RECT_ESTADO.centery - etiqueta.get_height() // 2))
