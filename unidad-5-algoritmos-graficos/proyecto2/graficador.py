"""
Proyecto 2 - Graficador interactivo en Python (Computación Gráfica, UTP).

Aplicación pygame de 800 × 600 para dibujar figuras 2D con algoritmos de
rasterización implementados a mano (sin pygame.draw). A la izquierda está la
barra de figuras, en el centro el lienzo blanco y a la derecha la paleta de
colores, como en el boceto del enunciado. Ejecutar:

    python graficador.py

El manual de uso y la guía técnica están en MANUAL.md.

-------------------------------------------------------------------------------
MÓDULOS (lógica separada de la interfaz)
-------------------------------------------------------------------------------
Módulo         | Responsabilidad                                   | ¿pygame?
---------------+---------------------------------------------------+---------
figuras.py     | Algoritmos de rasterización (código base del      | solo para
               | profesor, sin modificar)                          | set_at
modelo.py      | Clases de figuras: de los clics del usuario a     | no
               | píxeles, eligiendo el algoritmo de figuras.py     |
interfaz.py    | Botones, barra de herramientas, paleta, lienzo y  | sí
               | barra de estado                                   |
graficador.py  | Estado de la aplicación, eventos y bucle principal| sí

-------------------------------------------------------------------------------
REQUISITOS DEL ENUNCIADO Y CÓMO SE CUMPLEN
-------------------------------------------------------------------------------
Requisito                               | Implementación
----------------------------------------+---------------------------------------
Ventana con área de dibujo y panel      | Lienzo 700 × 576, barra izquierda,
de control                              | paleta derecha y barra de estado
Selección de figuras (botones/teclado)  | 10 botones o teclas 1-9 y 0
Líneas DDA y Bresenham                  | LineaDDA, LineaBresenham
Circunferencia Bresenham                | CircunferenciaBresenham
Bézier cúbica con 4 puntos de control   | CurvaBezier (4 clics)
Triángulos, rectángulos, polígonos,     | TrianguloRectangulo, TrianguloIsosceles,
elipses                                 | Rectangulo, RectanguloRelleno,
                                        | Poligono, Elipse
Visualización inmediata                 | Vista previa en cada cuadro mientras
                                        | se arrastra o se marcan puntos
Color configurable por tipo de figura   | Cada herramienta recuerda su color
Limpiar / reiniciar lienzo              | Botón Limpiar o tecla C
Sin pygame.draw                         | Todo se pinta con figuras.dibujar_pixeles

-------------------------------------------------------------------------------
ALGORITMO DE CADA FIGURA (todos en figuras.py)
-------------------------------------------------------------------------------
Figura               | Función                   | Idea
---------------------+---------------------------+------------------------------
Línea DDA            | dda                       | pasos = max(|dx|, |dy|); avanza
                     |                           | con incrementos reales y redondea
Línea Bresenham      | bresenham                 | solo enteros; término de error
                     |                           | decide cuándo avanzar en el eje menor
Circunferencia       | circunferencia            | punto medio en un octante,
                     |                           | d = 3 - 2r, y 8 simetrías
Elipse               | elipse                    | muestras (rx·cos t, ry·sin t)
                     |                           | unidas con Bresenham
Rectángulo/triángulo | rectangulo / triangulo    | aristas con Bresenham
Polígono             | contorno                  | N aristas con Bresenham, cerrado
Rectángulo relleno   | relleno                   | scanline: cruces por fila,
                     |                           | rellenados por pares
Curva Bézier         | rasterizar_bezier         | De Casteljau en n+1 valores de t,
                     |                           | unidos con Bresenham

-------------------------------------------------------------------------------
SUPUESTOS Y DECISIONES
-------------------------------------------------------------------------------
- "Asignación de colores por tipo de figura": cada herramienta guarda su propio
  color. Al elegir un color en la paleta se asigna a la herramienta activa; al
  cambiar de herramienta, la paleta muestra el color de esa herramienta.
- Circunferencia: se presiona en el centro y se arrastra hasta el radio.
  Elipse y triángulos: se inscriben en la caja que se arrastra.
- El rectángulo relleno muestra solo el borde mientras se arrastra (el relleno
  scanline se calcula una vez al soltar) para mantener la fluidez.
- Las figuras se pintan sobre una capa persistente; la vista previa se pinta
  encima en cada cuadro sin modificarla.
- Las coordenadas del lienzo son locales: (0, 0) es su esquina superior
  izquierda. Lo que queda fuera del lienzo se recorta.
- El color blanco sirve como borrador.

-------------------------------------------------------------------------------
CASOS DE PRUEBA (manuales)
-------------------------------------------------------------------------------
Caso                                         | Resultado esperado
---------------------------------------------+---------------------------------
Ejecutar el programa                         | ventana 800 × 600 con barra,
                                             | lienzo blanco y paleta
Tecla 1, arrastrar en el lienzo              | línea DDA que sigue al mouse y
                                             | queda al soltar
Tecla 2, arrastrar                           | línea Bresenham
Línea horizontal, vertical y diagonal        | trazo continuo, sin huecos
Tecla 6, arrastrar desde un punto            | circunferencia centrada en él
Tecla 7, arrastrar una caja alargada         | elipse inscrita en la caja
Teclas 4, 5, 8, 9                            | rectángulo, rectángulo relleno,
                                             | triángulo rectángulo e isósceles
Tecla 3 y 4 clics                            | polígono de control gris y curva
                                             | que se completa en el 4.º clic
Tecla 0, 5 clics y Enter                     | pentágono cerrado
Polígono con 2 vértices y Enter              | no se cierra (mínimo 3)
Clic en un color con la línea activa         | las líneas siguientes salen en
                                             | ese color; las demás figuras no
Botón Limpiar o tecla C                      | lienzo en blanco
Esc con una figura a medias                  | se cancela la figura
Esc sin figura a medias, o la X              | el programa termina
Arrastrar hasta fuera del lienzo             | la figura se recorta en el borde,
                                             | no pinta sobre los paneles

-------------------------------------------------------------------------------
CONCLUSIÓN
-------------------------------------------------------------------------------
Todas las figuras se reducen a calcular un conjunto de píxeles y pintarlos uno
a uno. Separar el cálculo (modelo.py + figuras.py) de la presentación
(interfaz.py) permite cambiar un algoritmo sin tocar la interfaz, y la vista
previa en tiempo real muestra cómo cada algoritmo responde a los puntos que
marca el usuario.

Herramientas: Python 3.14, pygame-ce 2.5.8, figuras.py (código base del
profesor).
Asistencia de IA: Claude Opus 5.5 (Anthropic), usado para diseñar la
arquitectura, escribir el código y la documentación.
"""

import pygame

import modelo
from interfaz import (ALTO_VENTANA, ANCHO_VENTANA, COLORES, BarraEstado,
                      BarraHerramientas, Lienzo, PaletaColores, crearIconos)

TITULO = "Graficador interactivo - Computación Gráfica"
FPS = 60
COLOR_INICIAL = (0, 0, 0)  # todas las herramientas empiezan en negro

# Teclas 1-9 y 0 -> clase de figura (tomadas del catálogo del modelo)
TECLAS = {getattr(pygame, f"K_{tecla}"): clase for tecla, clase in modelo.HERRAMIENTAS}
NOMBRES_COLOR = {rgb: nombre for nombre, rgb in COLORES}


class Graficador:
    """Aplicación: guarda el estado, atiende eventos y dibuja cada cuadro."""

    def __init__(self):
        """Crea la ventana, los paneles y el estado inicial."""
        pygame.init()
        pygame.display.set_caption(TITULO)
        self.ventana = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
        self.fuente = pygame.font.Font(None, 18)
        self.fuenteIcono = pygame.font.Font(None, 15)
        self.reloj = pygame.time.Clock()

        self.barra = BarraHerramientas(modelo.HERRAMIENTAS,
                                       crearIconos(self.fuenteIcono))
        self.paleta = PaletaColores()
        self.lienzo = Lienzo()
        self.estado = BarraEstado()

        self.herramienta = modelo.HERRAMIENTAS[0][1]
        self.colores = {clase: COLOR_INICIAL for _, clase in modelo.HERRAMIENTAS}
        self.enCurso = None          # figura que se está construyendo
        self.figurasHechas = []      # figuras terminadas (en orden)
        self.activo = True

    # -- acciones ------------------------------------------------------------

    def seleccionarHerramienta(self, clase):
        """Cambia de figura; cancela la que estuviera a medias."""
        self.herramienta = clase
        self.enCurso = None

    def seleccionarColor(self, rgb):
        """Asigna el color a la herramienta activa (color por tipo de figura)."""
        self.colores[self.herramienta] = rgb
        if self.enCurso:
            self.enCurso.color = rgb

    def limpiarLienzo(self):
        """Borra todas las figuras y cancela la que estuviera a medias."""
        self.lienzo.limpiar()
        self.figurasHechas.clear()
        self.enCurso = None

    def terminarFigura(self):
        """Pinta la figura en curso en el lienzo y la guarda."""
        self.lienzo.pintar(self.enCurso.pixeles(), self.enCurso.color)
        self.figurasHechas.append(self.enCurso)
        self.enCurso = None

    def cancelarOSalir(self):
        """Esc: cancela la figura a medias; si no hay ninguna, sale."""
        if self.enCurso:
            self.enCurso = None
        else:
            self.activo = False

    # -- eventos -------------------------------------------------------------

    def procesarEvento(self, evento):
        """Despacha un evento de pygame a la acción que corresponde."""
        if evento.type == pygame.QUIT:
            self.activo = False
        elif evento.type == pygame.KEYDOWN:
            self.procesarTecla(evento.key)
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                self.clicIzquierdo(evento.pos)
            elif evento.button == 3:
                self.clicDerecho()
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.soltarIzquierdo(evento.pos)

    def procesarTecla(self, tecla):
        """Atajos de teclado: 1-9/0 figuras, C limpiar, Enter cerrar, Esc."""
        if tecla in TECLAS:
            self.seleccionarHerramienta(TECLAS[tecla])
        elif tecla == pygame.K_c:
            self.limpiarLienzo()
        elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.cerrarPoligono()
        elif tecla == pygame.K_ESCAPE:
            self.cancelarOSalir()

    def clicIzquierdo(self, posicion):
        """Clic en un botón, en la paleta o en el lienzo."""
        boton = self.barra.botonEn(posicion)
        if boton:
            if boton.clave == BarraHerramientas.CLAVE_LIMPIAR:
                self.limpiarLienzo()
            else:
                self.seleccionarHerramienta(boton.clave)
            return
        color = self.paleta.colorEn(posicion)
        if color:
            self.seleccionarColor(color[1])
            return
        if not self.lienzo.contiene(posicion):
            return

        punto = self.lienzo.aLocal(posicion)
        if self.enCurso is None:
            self.enCurso = self.herramienta(self.colores[self.herramienta])
        self.enCurso.agregarPunto(punto)
        if self.enCurso.estaCompleta():   # 4.º clic de Bézier o cierre del polígono
            self.terminarFigura()

    def soltarIzquierdo(self, posicion):
        """Al soltar, las figuras de arrastre reciben su segundo punto."""
        if self.enCurso and self.enCurso.MODO == "arrastre":
            self.enCurso.agregarPunto(self.lienzo.aLocal(posicion))
            self.terminarFigura()

    def clicDerecho(self):
        """Clic derecho: cierra el polígono o cancela otra figura a medias."""
        if isinstance(self.enCurso, modelo.Poligono):
            self.cerrarPoligono()
        else:
            self.enCurso = None

    def cerrarPoligono(self):
        """Cierra el polígono en curso si ya tiene al menos 3 vértices."""
        if isinstance(self.enCurso, modelo.Poligono) and self.enCurso.cerrar():
            self.terminarFigura()

    # -- dibujo --------------------------------------------------------------

    def textoEstado(self, posicionMouse):
        """Texto de la barra de estado: ayuda del botón bajo el mouse o
        herramienta, color y qué falta para terminar la figura."""
        boton = self.barra.botonEn(posicionMouse)
        if boton:
            return boton.descripcion
        color = self.paleta.colorEn(posicionMouse)
        if color:
            return f"Color {color[0]} para {self.herramienta.NOMBRE}"
        color = NOMBRES_COLOR.get(self.colores[self.herramienta], "")
        if self.enCurso:
            ayuda = self.enCurso.descripcionEstado() + " | Esc: cancelar"
        elif self.herramienta.MODO == "arrastre":
            ayuda = "Presione y arrastre en el lienzo"
        else:
            ayuda = "Haga clic en el lienzo para marcar puntos"
        return (f"{self.herramienta.NOMBRE} [{self.herramienta.ALGORITMO}] | "
                f"color {color} | {ayuda}")

    def dibujar(self):
        """Dibuja un cuadro completo: paneles, lienzo con vista previa y estado."""
        posicionMouse = pygame.mouse.get_pos()
        vista = None
        if self.enCurso:
            cursor = self.lienzo.aLocal(posicionMouse)
            pixeles, guia = self.enCurso.pixelesVista(cursor)
            vista = (pixeles, guia, self.enCurso.color)

        self.barra.dibujar(self.ventana, self.fuenteIcono, self.herramienta,
                           posicionMouse)
        self.paleta.dibujar(self.ventana, self.colores[self.herramienta])
        self.lienzo.dibujar(self.ventana, vista)
        self.estado.dibujar(self.ventana, self.fuente,
                            self.textoEstado(posicionMouse))
        pygame.display.flip()

    # -- bucle principal -----------------------------------------------------

    def ejecutar(self):
        """Bucle de eventos a 60 cuadros por segundo hasta cerrar la ventana."""
        try:
            while self.activo:
                for evento in pygame.event.get():
                    self.procesarEvento(evento)
                self.dibujar()
                self.reloj.tick(FPS)
        finally:
            pygame.quit()


if __name__ == "__main__":
    try:
        Graficador().ejecutar()
    except KeyboardInterrupt:
        print("\nPrograma interrumpido por el usuario.")
