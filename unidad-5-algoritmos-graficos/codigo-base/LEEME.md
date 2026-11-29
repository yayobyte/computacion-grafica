# Figuras: empieza aquí

Biblioteca didáctica para construir figuras con algoritmos propios de Python.
Está organizada en **funciones, sin clases propias**. Pygame presenta en pantalla
los píxeles que calculan los algoritmos.

Si es tu primer contacto con el material, sigue los pasos de la sección 2.
No necesitas leer todas las funciones antes de ejecutar el ejemplo.

## 1. Qué contiene el paquete

| Archivo | Para qué sirve |
| --- | --- |
| `figuras.py` | Biblioteca que importarás en tus programas. |
| `ejemplo_sencillo.py` | Primera práctica: solo llamadas y nueve figuras 2D en una ventana. |
| `ejemplo.py` | Ejemplo completo: ventana de **800 × 600**, con doce paneles. |
| `Guia_uso_figuras.pdf` | Guía ilustrada con llamadas, parámetros, retornos y explicaciones. |
| `requirements.txt` | Dependencia gráfica en la versión verificada. |
| `ejemplo_800x600.png` | Captura de la ventana del ejemplo. |
| `vista_previa.png` | Imagen de la demostración incorporada en la biblioteca. |
| `LEEME.md` | Estas instrucciones de inicio. |
| `verificar_ejemplo.py` y `verificar_figuras.py` | Comprobaciones opcionales. |
| `originales/` | ZIP fuente original, conservado para consulta y comparación. |
| `SHA256SUMS.txt` | Huellas de los archivos para comprobar su integridad. |

El ZIP de distribución reúne estos archivos en una sola carpeta llamada
`Figuras_Para_Estudiantes`. El material de `originales/` es una referencia:
**para dibujar utiliza la biblioteca `figuras.py` de la carpeta principal**.
No necesitas extraer el ZIP original para ejecutar el ejemplo.

## 2. Instalar y ejecutar en tres pasos

### Paso 1: extrae el ZIP

Extrae **todo el contenido**. Abre una terminal dentro de la carpeta
`Figuras_Para_Estudiantes`, donde están `ejemplo_sencillo.py`, `ejemplo.py` y `figuras.py`.
No ejecutes el programa directamente desde el ZIP.

### Paso 2: instala la dependencia

Necesitas Python instalado. El material se verificó con **Python 3.12 y
Pygame 2.5.2**. Instala la dependencia con el mismo Python que vas a utilizar:

```bash
python -m pip install -r requirements.txt
```

El cálculo de puntos de la biblioteca usa solo la biblioteca estándar de Python.
Pygame se necesita para mostrar los dibujos y ejecutar el ejemplo.

### Paso 3: empieza por el ejemplo sencillo

```bash
python ejemplo_sencillo.py
```

Aparecerá una ventana de **800 × 600** con las figuras distribuidas en tres
filas. No hay paneles ni funciones adicionales: cada bloque comentado llama
al algoritmo y pinta sus puntos. Empieza leyendo y cambiando esas llamadas.
Cierra con la **X** o con **Escape**.

Cuando quieras explorar más funciones, abre el ejemplo completo:

```bash
python ejemplo.py
```

Esta otra versión conserva sus doce paneles identificados, las mallas 3D y el
antialias. El PDF explica sus llamadas. También se cierra con X o Escape.

Para guardar una imagen del **ejemplo completo** y terminar automáticamente:

```bash
python ejemplo.py --captura mi_captura.png
```

Para continuar aprendiendo, abre `Guia_uso_figuras.pdf`. Allí se explica cada
familia de algoritmos junto con imágenes y las llamadas usadas en el ejemplo.

## 3. Cómo utilizar la biblioteca en tu propio programa

Copia `figuras.py` junto a tu nuevo programa; por ejemplo, `mi_dibujo.py`.
**Importar la biblioteca no abre una ventana.** Tu programa crea la ventana,
llama los algoritmos, pinta los píxeles y atiende los eventos de cierre.

Este ejemplo es completo: guárdalo como `mi_dibujo.py` y ejecútalo con
`python mi_dibujo.py`.

```python
import pygame
import figuras

pygame.init()
try:
    ventana = pygame.display.set_mode((800, 600))
    ventana.fill((255, 255, 255))

    puntos = figuras.bresenham(40, 50, 300, 200)
    figuras.dibujar_pixeles(ventana, puntos, (20, 95, 190))

    circulo = figuras.circunferencia(450, 280, 70)
    figuras.dibujar_pixeles(ventana, circulo, (210, 65, 70))
    pygame.display.flip()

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
finally:
    pygame.quit()
```

La secuencia de trabajo es:

1. **Importar:** `import figuras`.
2. **Calcular:** una función como `bresenham(...)` devuelve los puntos.
3. **Pintar:** `dibujar_pixeles(...)` recibe superficie, puntos y color.
4. **Presentar:** `pygame.display.flip()` actualiza lo que muestra la ventana.

## 4. Qué algoritmos puedes llamar

| Quieres dibujar o estudiar | Funciones principales |
| --- | --- |
| Segmentos | `dda`, `bresenham` |
| Circunferencia | `circunferencia`, `pasos_circunferencia` |
| Elipse | `elipse`, `muestras_elipse` |
| Bordes de figuras | `triangulo`, `rectangulo`, `contorno` |
| Interior de un polígono | `relleno` |
| Curvas Bézier cúbicas | `bezier_bernstein`, `bezier_casteljau`, `rasterizar_bezier` |
| Construcción de Bézier | `niveles_casteljau`, `muestrear`, `tangentes` |
| Mallas 3D | `rejilla`, `rejilla_parametrica`, `dibujar_malla` |
| Transformaciones y proyección | `rotar_z`, `proyectar`, `pantalla` |
| Segmentos gruesos y antialias | `capsula`, `rasterizar_capsula`, `cobertura` |
| Pintar los resultados | `pintar_pixel`, `dibujar_pixeles`, `dibujar_raster` |

**Dónde consultar los argumentos:** el PDF explica firmas, parámetros y retornos.
También puedes consultar una función desde Python:

```python
import figuras
help(figuras.circunferencia)
```

En `ejemplo_sencillo.py`, cada bloque muestra una llamada y dónde queda la
figura. En `ejemplo.py` se amplían esas llamadas con paneles y más algoritmos.
Los validadores y otras funciones auxiliares ya se utilizan dentro de los
algoritmos; no hace falta llamarlos por separado para dibujar una figura.

### Nombres equivalentes

| Alias disponible | Es la misma función que |
| --- | --- |
| `linea_dda` / `linea_bresenham` | `dda` / `bresenham` |
| `poligono` / `rellenar_poligono` | `contorno` / `relleno` |
| `bezier` / `rasterizar` | `rasterizar_bezier` |
| `rasterizar_antialias` | `rasterizar_capsula` |
| `dibujar_malla` / `pintar_pixeles` | `dibujar` / `dibujar_pixeles` |

**Importante:** `rasterizar` es el alias para Bézier. Para la cápsula con
antialias utiliza `rasterizar_capsula` o `rasterizar_antialias`.

## 5. Convenciones que debes tener presentes

- **Coordenadas:** origen arriba a la izquierda; x crece a la derecha e y hacia
  abajo. En `ejemplo.py`, cada panel usa su propio origen local.
- **Colores:** tuplas RGB con tres enteros entre 0 y 255.
- **Líneas y contornos:** coordenadas enteras; se rechazan booleanos. Los radios
  de circunferencia y elipse son enteros no negativos.
- **Resultados:** líneas y raster Bézier devuelven listas ordenadas; contornos y
  relleno devuelven conjuntos de puntos sin orden.
- **Borde y relleno:** circunferencia, elipse, triángulo y rectángulo generan el
  borde. `relleno` trabaja con polígonos simples, sin agujeros, con al menos tres
  vértices y área no nula; evita autointersecciones.
- **Aproximaciones:** la elipse usa muestreo trigonométrico unido por Bresenham;
  no es un algoritmo de punto medio. Bézier se aproxima con segmentos.
- **Mallas:** se dibujan todas las aristas, sin ocultación ni relleno de caras.
- **Antialias:** factor entero de 1 a 16; cuanto mayor sea, más cálculo requiere.
  Empieza por regiones pequeñas. La mezcla RGB no incluye corrección gamma.

## 6. Si algo no funciona

| Problema | Qué revisar |
| --- | --- |
| No encuentra `figuras` | Guarda `figuras.py` junto al programa y comprueba desde qué carpeta lo ejecutas. |
| No encuentra `pygame` | Repite la instalación con el mismo intérprete que ejecuta el ejemplo. |
| La figura no aparece | Revisa coordenadas, color, límites del lienzo y `pygame.display.flip()`. |
| La ventana se cierra inmediatamente | Usa el bucle de eventos del ejemplo. `--captura` sale automáticamente por diseño. |
| Aparece `TypeError` o `ValueError` | Comprueba tipos, radios, controles y límites de los parámetros. |
| El raster tarda mucho | Reduce su tamaño o el factor de submuestreo. |

Evita llamar a tu programa `figuras.py` o `pygame.py`: esos nombres ocultarían
los módulos que intentas importar.

## 7. Comprobaciones opcionales

No necesitas ejecutar estas pruebas para utilizar el material. Desde la carpeta
principal del paquete puedes comprobar el ejemplo y comparar la biblioteca con
los algoritmos fuente:

```bash
python verificar_ejemplo.py
python verificar_figuras.py originales/Codigos_Unidad_4_Algoritmos_Graficos_Pygame.zip
```

El primer comando guarda o actualiza `ejemplo_800x600.png`. El segundo necesita
el ZIP fuente indicado y actualiza `vista_previa.png`. Ambos usan superficies de
prueba sin abrir ventanas visibles. Las pruebas verifican comportamiento del
software; no convierten las curvas muestreadas en trazados exactos.

## 8. Ruta sugerida de aprendizaje

1. Ejecuta `ejemplo_sencillo.py` y relaciona cada dibujo con su llamada.
2. Lee las páginas 2 y 3 del PDF y ejecuta tu primer dibujo.
3. Abre `ejemplo.py` y busca la familia que necesites en las páginas 4 a 8.
4. Cambia coordenadas, colores y parámetros; observa el resultado.
5. Consulta las páginas 9 a 12 para referencias, auxiliares y dudas.

El ZIP original se conserva únicamente como material de consulta y para las
comparaciones automatizadas. Puede contener demos y clases del proyecto fuente;
la biblioteca preparada para este curso es la versión procedural de la carpeta
principal.
