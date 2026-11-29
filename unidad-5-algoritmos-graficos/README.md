# Unidad 5: Algoritmos Gráficos con Pygame

Esta unidad trabaja los algoritmos que convierten figuras geométricas en píxeles (**rasterización**): calcular a mano qué píxeles forman una línea, una circunferencia o un polígono, en lugar de pedírselo a una librería. Pygame solo se usa para mostrar el resultado en una ventana.

## Material del profesor

[`codigo-base/`](./codigo-base/) contiene la biblioteca `figuras.py` y sus ejemplos, tal como se entregaron (fuente: *Codigos_Unidad_4_Algoritmos_Graficos_Pygame*, capítulos 1 a 6).

| Archivo | Para qué sirve |
| --- | --- |
| `figuras.py` | Biblioteca de algoritmos: solo funciones, sin clases, solo biblioteca estándar |
| `ejemplo_sencillo.py` | Primera práctica: nueve figuras 2D en una ventana de 800 × 600 |
| `ejemplo.py` | Ejemplo completo: doce paneles con todas las familias de algoritmos |
| `Guia_uso_figuras.pdf` | Guía ilustrada de 12 páginas: llamadas, parámetros y actividades |
| `LEEME.md` | Instrucciones de inicio del profesor |

## Familias de algoritmos

| Tema | Funciones | Idea |
| --- | --- | --- |
| Líneas | `dda`, `bresenham` | DDA avanza con reales y redondea; Bresenham usa solo enteros y un término de error |
| Circunferencia | `circunferencia`, `pasos_circunferencia` | Punto medio de Bresenham en un octante + 8 simetrías |
| Elipse | `elipse` | Muestreo trigonométrico unido con Bresenham (no es punto medio) |
| Polígonos | `triangulo`, `rectangulo`, `contorno` | Bordes como segmentos de Bresenham |
| Relleno | `relleno`, `cruces_fila` | Scanline: por cada fila, cruces con las aristas rellenados por pares |
| Curvas | `bezier_bernstein`, `bezier_casteljau`, `rasterizar_bezier` | Bézier cúbica por polinomios de Bernstein o interpolaciones de De Casteljau |
| Mallas 3D | `rejilla`, `rejilla_parametrica`, `rotar_z`, `proyectar`, `pantalla` | Superficie → triángulos → rotación → proyección oblicua → píxel |
| Antialias | `capsula`, `rasterizar_capsula`, `cobertura` | Supermuestreo: fracción de subpíxeles dentro de la figura mezcla el color |
| Presentación | `pintar_pixel`, `dibujar_pixeles`, `dibujar_raster` | Pygame pinta los píxeles calculados |

Flujo de cada dibujo: **importar → calcular puntos → pintarlos → `pygame.display.flip()`**.

## Ejecutar

```bash
cd unidad-5-algoritmos-graficos/codigo-base
python ejemplo_sencillo.py
python ejemplo.py
python ejemplo.py --captura captura.png   # guarda la ventana y sale
```

### Pygame con Python 3.14

El material se verificó con Python 3.12 y `pygame==2.5.2`. El entorno `.venv` del repositorio usa **Python 3.14**, y ahí:

- `pygame==2.5.2` no se instala (no hay paquete para 3.14 y la compilación falla).
- `pygame 2.6.1` se instala, pero su módulo de fuentes falla y `ejemplo.py` no arranca.
- **`pygame-ce`** (edición comunitaria, compatible: se sigue usando `import pygame`) funciona. Con `pygame-ce 2.5.8` el ejemplo completo produce la misma imagen y los mismos datos de la guía (31 pasos de la circunferencia, 2 cruces en la fila 58, 98 caras).

```bash
.venv/bin/pip install pygame-ce
```

Navegación: [Inicio](../) | [← Unidad 4](../unidad-4/)
