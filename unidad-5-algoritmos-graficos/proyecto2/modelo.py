"""
Modelo del graficador: las figuras y cómo se convierten en píxeles.

Este módulo es la LÓGICA del proyecto. No importa pygame, no lee el mouse ni
pinta nada: recibe puntos (x, y) del lienzo y devuelve el conjunto de píxeles
que forman cada figura. Los píxeles los calculan los algoritmos de
figuras.py (biblioteca del profesor); aquí solo se decide QUÉ algoritmo usar
y CON QUÉ parámetros a partir de los clics del usuario.

Cómo se construye cada figura
-----------------------------
Toda figura guarda la lista de puntos que ha marcado el usuario (vertices).
- Figuras de ARRASTRE (líneas, rectángulos, circunferencia, elipse,
  triángulos): 2 puntos, donde se presiona y donde se suelta el botón.
- Curva BÉZIER: 4 puntos de control, uno por clic.
- POLÍGONO: N vértices, uno por clic, hasta que el usuario lo cierra.

Mientras la figura está incompleta, pixelesVista(cursor) usa la posición del
mouse como el siguiente punto, para que el usuario vea el trazo en tiempo real
(visualización inmediata).

Herramientas / Asistencia de IA: ver encabezado de graficador.py.
"""

from math import hypot

import figuras


# ---------------------------------------------------------------------------
# Clase base
# ---------------------------------------------------------------------------

class Figura:
    """Figura genérica: guarda color y vértices, y sabe pixelarse.

    Las subclases definen:
      NOMBRE     texto que se muestra en la interfaz
      ALGORITMO  algoritmo de figuras.py que se usa
      MODO       "arrastre" (presionar y soltar) o "clics" (un punto por clic)
      PUNTOS     cantidad de puntos que completan la figura (None = libre)
      calcular() cómo convertir una lista de puntos en píxeles
    """

    NOMBRE = "Figura"
    ALGORITMO = ""
    MODO = "arrastre"
    PUNTOS = 2

    def __init__(self, color):
        """Crea la figura vacía con un color RGB (r, g, b)."""
        self.color = color
        self.vertices = []

    def agregarPunto(self, punto):
        """Agrega un punto marcado por el usuario (coordenadas del lienzo)."""
        if not self.estaCompleta():
            self.vertices.append(punto)

    def estaCompleta(self):
        """True cuando ya tiene todos los puntos que necesita."""
        return self.PUNTOS is not None and len(self.vertices) >= self.PUNTOS

    def pixeles(self):
        """Píxeles definitivos de la figura terminada."""
        return self.calcular(self.vertices)

    def pixelesVista(self, cursor):
        """Píxeles provisionales usando el cursor como siguiente punto.

        Devuelve (pixelesFigura, pixelesGuia). La guía son líneas auxiliares
        (polígono de control, cierre del polígono) que no forman parte de la
        figura final.
        """
        return self.calcularVista(self.vertices + [cursor]), self.guia(cursor)

    def calcularVista(self, puntos):
        """Píxeles de la vista previa; por defecto, los mismos que calcular."""
        return self.calcular(puntos)

    def calcular(self, puntos):
        """Convierte puntos en píxeles. Cada subclase la implementa."""
        raise NotImplementedError

    def guia(self, cursor):
        """Píxeles de las líneas auxiliares; por defecto, ninguna."""
        return set()

    def descripcionEstado(self):
        """Texto de ayuda según lo que falta para completar la figura."""
        if self.MODO == "arrastre":
            return "Arrastre con el mouse y suelte para terminar"
        return f"Clic {len(self.vertices) + 1} de {self.PUNTOS}"


def caja(puntos):
    """Esquinas (x0, y0, x1, y1) del rectángulo entre los dos primeros puntos."""
    (x0, y0), (x1, y1) = puntos[0], puntos[1]
    return x0, y0, x1, y1


# ---------------------------------------------------------------------------
# Líneas
# ---------------------------------------------------------------------------

class LineaDDA(Figura):
    """Segmento con el Analizador Diferencial Digital (pasos reales y redondeo)."""

    NOMBRE = "Línea DDA"
    ALGORITMO = "DDA"

    def calcular(self, puntos):
        """Segmento entre el punto inicial y el final con figuras.dda."""
        return figuras.dda(*caja(puntos))


class LineaBresenham(Figura):
    """Segmento con Bresenham (solo enteros y un término de error)."""

    NOMBRE = "Línea Bresenham"
    ALGORITMO = "Bresenham"

    def calcular(self, puntos):
        """Segmento entre el punto inicial y el final con figuras.bresenham."""
        return figuras.bresenham(*caja(puntos))


# ---------------------------------------------------------------------------
# Curvas
# ---------------------------------------------------------------------------

class CircunferenciaBresenham(Figura):
    """Circunferencia: se presiona en el centro y se arrastra hasta el borde."""

    NOMBRE = "Circunferencia"
    ALGORITMO = "Bresenham (punto medio + 8 simetrías)"

    def calcular(self, puntos):
        """Radio = distancia del centro al cursor, redondeada a entero."""
        (cx, cy), (x, y) = puntos[0], puntos[1]
        radio = round(hypot(x - cx, y - cy))
        return figuras.circunferencia(cx, cy, radio)


class Elipse(Figura):
    """Elipse inscrita en el rectángulo que se arrastra."""

    NOMBRE = "Elipse"
    ALGORITMO = "Muestreo trigonométrico + Bresenham"

    def calcular(self, puntos):
        """Centro en la mitad de la caja; radios = mitad del ancho y del alto."""
        x0, y0, x1, y1 = caja(puntos)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        rx, ry = abs(x1 - x0) // 2, abs(y1 - y0) // 2
        return figuras.elipse(cx, cy, rx, ry)


class CurvaBezier(Figura):
    """Bézier cúbica con 4 puntos de control marcados con clics."""

    NOMBRE = "Curva Bézier"
    ALGORITMO = "Bézier cúbica (De Casteljau)"
    MODO = "clics"
    PUNTOS = 4

    def calcular(self, puntos):
        """Curva de 4 controles; si faltan, se repite el último (vista previa).

        El número de tramos n crece con la longitud del polígono de control,
        para que la curva se vea suave tanto si es pequeña como si es grande.
        """
        controles = list(puntos) + [puntos[-1]] * (4 - len(puntos))
        longitud = sum(hypot(b[0] - a[0], b[1] - a[1])
                       for a, b in zip(controles, controles[1:]))
        n = max(8, round(longitud / 4))
        return figuras.rasterizar_bezier(controles, n)

    def guia(self, cursor):
        """Polígono de control: une los puntos marcados y el cursor."""
        puntos = self.vertices + [cursor]
        return lineaAbierta(puntos)


# ---------------------------------------------------------------------------
# Formas cerradas
# ---------------------------------------------------------------------------

class Rectangulo(Figura):
    """Borde del rectángulo entre la esquina inicial y la final."""

    NOMBRE = "Rectángulo"
    ALGORITMO = "4 segmentos de Bresenham"

    def calcular(self, puntos):
        """Contorno de 4 aristas con figuras.rectangulo."""
        return figuras.rectangulo(*caja(puntos))


class RectanguloRelleno(Figura):
    """Rectángulo con el interior pintado por líneas de barrido (scanline)."""

    NOMBRE = "Rectángulo relleno"
    ALGORITMO = "Relleno scanline"

    def calcular(self, puntos):
        """Relleno por filas; si el área es nula, queda solo el borde."""
        x0, y0, x1, y1 = caja(puntos)
        if x0 == x1 or y0 == y1:
            return figuras.rectangulo(x0, y0, x1, y1)
        return figuras.relleno([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def calcularVista(self, puntos):
        """Mientras se arrastra se muestra solo el borde (más rápido)."""
        return figuras.rectangulo(*caja(puntos))


class TrianguloRectangulo(Figura):
    """Triángulo con el ángulo recto en la esquina inferior izquierda."""

    NOMBRE = "Triángulo rectángulo"
    ALGORITMO = "3 segmentos de Bresenham"

    def calcular(self, puntos):
        """Vértices: (x0, y0), (x0, y1) y (x1, y1) de la caja arrastrada."""
        x0, y0, x1, y1 = caja(puntos)
        return figuras.triangulo((x0, y0), (x0, y1), (x1, y1))


class TrianguloIsosceles(Figura):
    """Triángulo con el vértice superior en la mitad de la caja."""

    NOMBRE = "Triángulo"
    ALGORITMO = "3 segmentos de Bresenham"

    def calcular(self, puntos):
        """Vértices: centro del lado superior y las dos esquinas inferiores."""
        x0, y0, x1, y1 = caja(puntos)
        return figuras.triangulo(((x0 + x1) // 2, y0), (x0, y1), (x1, y1))


class Poligono(Figura):
    """Polígono de N vértices; se cierra con Enter, clic derecho o
    haciendo clic cerca del primer vértice."""

    NOMBRE = "Polígono"
    ALGORITMO = "N segmentos de Bresenham"
    MODO = "clics"
    PUNTOS = None
    DISTANCIA_CIERRE = 8  # píxeles alrededor del primer vértice que lo cierran

    def __init__(self, color):
        """Polígono vacío y abierto."""
        super().__init__(color)
        self.cerrado = False

    def estaCompleta(self):
        """El polígono termina solo cuando el usuario lo cierra."""
        return self.cerrado

    def agregarPunto(self, punto):
        """Agrega un vértice; si cae sobre el primero, cierra el polígono."""
        if self.cerrado:
            return
        if len(self.vertices) >= 3 and self.cercaDelInicio(punto):
            self.cerrar()
        else:
            self.vertices.append(punto)

    def cercaDelInicio(self, punto):
        """True si el punto está a menos de DISTANCIA_CIERRE del primer vértice."""
        x0, y0 = self.vertices[0]
        return hypot(punto[0] - x0, punto[1] - y0) <= self.DISTANCIA_CIERRE

    def puedeCerrarse(self):
        """Un polígono necesita al menos 3 vértices."""
        return len(self.vertices) >= 3

    def cerrar(self):
        """Cierra el polígono si tiene al menos 3 vértices; devuelve si lo hizo."""
        if self.puedeCerrarse():
            self.cerrado = True
        return self.cerrado

    def calcular(self, puntos):
        """Contorno cerrado con figuras.contorno."""
        return figuras.contorno(puntos)

    def calcularVista(self, puntos):
        """Mientras está abierto se dibuja como línea quebrada (sin cerrar)."""
        return lineaAbierta(puntos)

    def guia(self, cursor):
        """Línea auxiliar del cursor al primer vértice: muestra el cierre."""
        if len(self.vertices) < 2:
            return set()
        return set(figuras.bresenham(*cursor, *self.vertices[0]))

    def descripcionEstado(self):
        """Ayuda: cuántos vértices lleva y cómo se cierra."""
        if not self.puedeCerrarse():
            return f"Vértice {len(self.vertices) + 1} (mínimo 3)"
        return (f"{len(self.vertices)} vértices: Enter, clic derecho o clic "
                "en el primer vértice para cerrar")


def lineaAbierta(puntos):
    """Píxeles de la línea quebrada que une los puntos en orden (sin cerrar)."""
    pixeles = set()
    for a, b in zip(puntos, puntos[1:]):
        pixeles.update(figuras.bresenham(*a, *b))
    if len(puntos) == 1:
        pixeles.add(tuple(puntos[0]))
    return pixeles


# ---------------------------------------------------------------------------
# Catálogo de herramientas: lo usan la barra de botones y el teclado
# ---------------------------------------------------------------------------

# (tecla, clase de figura). El orden es el de la barra lateral.
HERRAMIENTAS = [
    ("1", LineaDDA),
    ("2", LineaBresenham),
    ("3", CurvaBezier),
    ("4", Rectangulo),
    ("5", RectanguloRelleno),
    ("6", CircunferenciaBresenham),
    ("7", Elipse),
    ("8", TrianguloRectangulo),
    ("9", TrianguloIsosceles),
    ("0", Poligono),
]
