# Graficador interactivo: manual de uso y guía técnica

Proyecto 2 de Computación Gráfica (UTP). Es una aplicación en Python + pygame para dibujar figuras 2D con algoritmos de rasterización implementados a mano: DDA, Bresenham, punto medio, scanline y Bézier. Ninguna figura usa `pygame.draw`; cada píxel se calcula y se pinta con `Surface.set_at`.

---

## 1. Instalación y ejecución

Requisitos: Python 3 y pygame.

```bash
# desde la raíz del repositorio
.venv/bin/pip install pygame-ce        # o: pip install pygame
cd unidad-5-algoritmos-graficos/proyecto2
../../.venv/bin/python graficador.py
```

> **Python 3.14:** `pygame` 2.5.2 no se instala y `pygame` 2.6.1 tiene el módulo de fuentes roto. Use **`pygame-ce`**, que se sigue importando como `import pygame`. Se verificó con pygame-ce 2.5.8.

Los cuatro archivos `.py` deben estar en la misma carpeta.

---

## 2. Boceto de la interfaz

```
(0,0)
+------+--------------------------------------------------+------+
| [1]  |                                                  | ■ am |
| DDA  |                                                  |      |
| [2]  |                                                  | ■ az |
| BRE  |                                                  |      |
| [3] ∿|                                                  | ■ ro |
| [4] □|               LIENZO BLANCO                      |      |
| [5] ■|                 700 × 576                        | ■ ve |
| [6] ○|                                                  |      |
| [7] ⬭|                                                  | ■ na |
| [8] ◺|                                                  |      |
| [9] △|                                                  | ■ bl |
| [0] ⬠|                                                  |      |
|      +--------------------------------------------------+ ■ gr |
| [X]  | Herramienta [algoritmo] | color | ayuda          | ■ ne |
+------+--------------------------------------------------+------+
                                                        (800,600)
  barra de figuras          barra de estado            paleta
```

- **Izquierda:** 10 botones de figura (con su tecla en la esquina) y **Limpiar** abajo.
- **Centro:** lienzo blanco donde se dibuja.
- **Derecha:** los 8 colores del enunciado. Un marco azul indica el color de la herramienta activa.
- **Abajo:** barra de estado con la herramienta, su algoritmo, su color y qué hacer a continuación. Si pasa el mouse sobre un botón, muestra su descripción.

---

## 3. Controles

| Acción | Mouse | Teclado |
| --- | --- | --- |
| Elegir figura | clic en el botón | `1` … `9`, `0` |
| Elegir color (para la figura activa) | clic en la muestra | — |
| Dibujar figuras de arrastre | presionar, arrastrar y soltar | — |
| Marcar puntos (Bézier, polígono) | clic izquierdo | — |
| Cerrar polígono | clic derecho o clic sobre el primer vértice | `Enter` |
| Cancelar la figura a medias | clic derecho (salvo en el polígono) | `Esc` |
| Limpiar el lienzo | botón **Limpiar** | `C` |
| Salir | la **X** de la ventana | `Esc` (sin figura a medias) |

### Cómo se dibuja cada figura

| Tecla | Figura | Cómo se dibuja | Algoritmo |
| --- | --- | --- | --- |
| 1 | Línea DDA | arrastrar del punto inicial al final | DDA |
| 2 | Línea Bresenham | arrastrar del punto inicial al final | Bresenham |
| 3 | Curva Bézier | 4 clics: P0, P1, P2, P3. Se ve el polígono de control en gris | De Casteljau + Bresenham |
| 4 | Rectángulo | arrastrar de una esquina a la opuesta | 4 aristas Bresenham |
| 5 | Rectángulo relleno | igual que el rectángulo. El relleno aparece al soltar | Scanline |
| 6 | Circunferencia | presionar en el **centro** y arrastrar hasta el radio | Bresenham / punto medio |
| 7 | Elipse | arrastrar la caja que la contiene | Muestreo + Bresenham |
| 8 | Triángulo rectángulo | arrastrar la caja; el ángulo recto queda abajo a la izquierda | 3 aristas Bresenham |
| 9 | Triángulo | arrastrar la caja; el vértice queda arriba al centro | 3 aristas Bresenham |
| 0 | Polígono | un clic por vértice; se cierra con Enter, clic derecho o clic en el primer vértice (mínimo 3) | N aristas Bresenham |

**Colores por tipo de figura:** cada herramienta recuerda su color. Por ejemplo, si elige rojo con la línea DDA y azul con la circunferencia, las líneas DDA siguen saliendo rojas al volver a ellas. Todas las herramientas empiezan en negro. El **blanco** sirve como borrador.

Mientras arrastra o marca puntos, la figura se redibuja en cada cuadro (60 fps). Eso permite ver cómo responde el algoritmo antes de fijarla.

---

## 4. Arquitectura

```
graficador.py  ──usa──►  interfaz.py  ──pinta con──►  figuras.dibujar_pixeles
     │                                                      ▲
     └────usa────►  modelo.py  ──calcula con──►  figuras.py ┘
                  (sin pygame)              (algoritmos del profesor)
```

| Módulo | Contiene | Responsabilidad |
| --- | --- | --- |
| `figuras.py` | funciones `dda`, `bresenham`, `circunferencia`, `elipse`, `contorno`, `relleno`, `rasterizar_bezier`, `dibujar_pixeles`… | Algoritmos de rasterización (código base del profesor, sin modificar) |
| `modelo.py` | `Figura` y sus 10 subclases, `HERRAMIENTAS` | **Lógica:** convierte los puntos del usuario en píxeles. No importa pygame |
| `interfaz.py` | `Boton`, `BarraHerramientas`, `PaletaColores`, `Lienzo`, `BarraEstado`, `crearIconos` | **Presentación:** dibuja paneles, íconos, lienzo y vista previa |
| `graficador.py` | `Graficador` | Estado de la aplicación, eventos de mouse y teclado, bucle principal |

### Clase `Figura` (modelo.py)

Cada figura guarda su `color` y la lista `vertices` de puntos marcados:

- `agregarPunto(p)`: añade un punto del usuario.
- `estaCompleta()`: devuelve True con 2 puntos (arrastre), 4 (Bézier) o cuando el polígono se cierra.
- `pixeles()`: píxeles definitivos que se fijan en el lienzo.
- `pixelesVista(cursor)`: píxeles provisionales con el cursor como siguiente punto, más las líneas guía.
- `calcular(puntos)`: lo implementa cada subclase llamando al algoritmo de `figuras.py`.

Para **agregar una figura nueva** basta con crear una subclase con `NOMBRE`, `ALGORITMO`, `MODO`, `PUNTOS` y `calcular()`, añadirla a `HERRAMIENTAS` y crear su ícono en `crearIconos`. El bucle de eventos no cambia.

### Lienzo con dos capas (interfaz.py)

1. **Capa persistente** (`Lienzo.superficie`): ahí se pintan las figuras terminadas, una sola vez.
2. **Vista previa:** en cada cuadro se copia la capa persistente a la ventana y encima se pintan la figura en construcción y sus guías grises. Como no se escribe en la capa persistente, al mover el mouse no quedan rastros.

Las coordenadas del lienzo son locales: `(0, 0)` es su esquina superior izquierda. La vista previa se pinta en una `subsurface` del lienzo, así que lo que sale del área se recorta y no invade los paneles.

---

## 5. Guía de los algoritmos

### DDA (Analizador Diferencial Digital)
Se calculan `pasos = max(|dx|, |dy|)` y los incrementos `dx/pasos` y `dy/pasos`. En cada paso se suma el incremento (aritmética real) y se **redondea** al píxel más cercano. Es sencillo, pero usa números reales y redondeo en cada paso.

### Bresenham (línea)
Solo usa **enteros**. Avanza siempre un píxel en el eje mayor, y un término de error acumulado decide cuándo avanzar también en el eje menor. Funciona en los 8 octantes. Da el mismo trazo que DDA sin operaciones reales, por eso es el estándar en hardware.

### Bresenham / punto medio (circunferencia)
Calcula un solo octante, desde `(0, r)` hasta `x = y`, con la variable de decisión `d = 3 − 2r`:
- si `d < 0`: `d += 4x + 6` (el siguiente píxel queda en la misma fila);
- si no: `d += 4(x − y) + 10` y `y` baja una unidad.

Cada punto se refleja en los **8 octantes** por simetría.

### Elipse
Se toman muestras `(rx·cos t, ry·sin t)`, cuyo número crece con el radio mayor, y se unen con segmentos de Bresenham. Es una aproximación por muestreo, no el algoritmo de punto medio para elipses.

### Rectángulos, triángulos y polígonos
Son contornos cerrados: cada arista entre vértices consecutivos, incluida la que vuelve del último al primero, se traza con Bresenham.

### Relleno scanline
Para cada fila `y` del polígono se calculan los cruces con las aristas, se ordenan y se pintan los tramos entre cruces **por pares** (entrar, salir, entrar, salir…).

### Curva Bézier cúbica
Tiene 4 puntos de control P0…P3: la curva pasa por P0 y P3, mientras que P1 y P2 la "jalan". Se evalúa con **De Casteljau**: tres rondas de interpolaciones lineales con el mismo `t` hasta quedar con un solo punto, equivalente a los polinomios de Bernstein `(1−t)³P0 + 3(1−t)²t P1 + 3(1−t)t² P2 + t³P3`. Se toman `n + 1` valores de `t`, con `n` proporcional a la longitud del polígono de control, y los puntos se unen con Bresenham.

---

## 6. Solución de problemas

| Problema | Qué revisar |
| --- | --- |
| `ModuleNotFoundError: pygame` | Instale `pygame-ce` con el mismo Python que ejecuta el programa |
| `ModuleNotFoundError: figuras` / `modelo` | Ejecute desde la carpeta `proyecto2/`, con los 4 `.py` juntos |
| Error de fuentes con Python 3.14 | Cambie `pygame` por `pygame-ce` |
| La figura no aparece | Debe empezar dentro del lienzo blanco. La Bézier necesita 4 clics y el polígono hay que cerrarlo |
| El polígono no se cierra | Necesita al menos 3 vértices |

---

## 7. Guion sugerido para el video de demostración

1. **Presentación (≈30 s):** objetivo del proyecto y vista general de la ventana (barra, lienzo, paleta, barra de estado).
2. **Arquitectura (≈1 min):** mostrar los 4 módulos y explicar por qué `modelo.py` no importa pygame (lógica separada de la GUI).
3. **Líneas (≈1 min):** dibujar DDA y Bresenham con distintas pendientes y explicar la diferencia (reales con redondeo frente a enteros con error).
4. **Circunferencia y elipse (≈1 min):** arrastrar desde el centro y comentar las 8 simetrías.
5. **Formas cerradas (≈1 min):** rectángulo, rectángulo relleno (scanline), los dos triángulos y un polígono cerrado con Enter.
6. **Bézier (≈1 min):** marcar los 4 puntos, mostrar el polígono de control gris y explicar De Casteljau.
7. **Interacción (≈30 s):** colores por tipo de figura, cancelar con Esc, limpiar el lienzo.
8. **Cierre (≈30 s):** conclusiones y posibles mejoras.

---

**Herramientas:** Python 3.14, pygame-ce 2.5.8, `figuras.py` (código base del profesor).
**Asistencia de IA:** Claude Opus 5.5 (Anthropic) para el diseño, el código y esta documentación.
