---
name: planta-arquitectonica
description: Genera en DXF (AutoCAD) una planta arquitectónica con muros achurados, puertas con abatimiento, ventanas, muebles, áreas por ambiente y cotas a ejes, a partir de una descripción de los ambientes. Úsala para viviendas, departamentos, locales, anteproyectos o tareas de arquitectura en Perú.
---

# Planta arquitectónica (arquitectura, Perú)

> Basado en [autocad-claude-skills](https://github.com/santmun/autocad-claude-skills) de Santiago Muñoz (licencia MIT). Adaptación a normativa y términos de Perú. Los resultados son orientativos: los firma y sella un profesional colegiado.

## Requisitos
`pip install ezdxf matplotlib shapely`

## Pasos
1. Entiende el programa: ambientes y medidas aproximadas, terreno, qué ambiente conecta con cuál. Si el usuario da algo
   vago ("casa de 2 dormitorios en 7 x 9"), propón una distribución y dila en una frase antes de dibujar.
2. Escribe un JSON como `ejemplos/casa_2_dormitorios.json`. Medidas en metros, a ejes de muro, con el origen en la esquina inferior izquierda:
   - `cuartos`: nombre, x, y, ancho, largo (rectángulos que se tocan; los muros se generan solos). Opcional `etiqueta_dx` y `etiqueta_dy`.
   - `puertas`: x, y (centro del vano sobre el eje del muro), `muro` "h" o "v", ancho, `abre` "+" o "-", `bisagra` "inicio" o "fin". `"tipo": "vano"` deja el hueco sin puerta.
   - `ventanas`: x, y (centro), `muro`, ancho.
   - `muebles`: tipo (cama, sofa, comedor, wc, lavabo, ducha, cocina, refrigeradora), x, y de la esquina inferior izquierda y `rot` en grados.
     (Los nombres antiguos regadera, cocineta y refri siguen funcionando.)
3. Ejecuta: `python scripts/generar.py datos.json planta.dxf --png vista.png`
4. Mira la vista previa: puertas que abran al ambiente correcto, muebles sin chocar. Corrige y repite.
5. Entrega el DXF (File > Open, luego `ZOOM` `E`) y reporta el área techada y el área libre.

## Nivel profesional (opcional)
- `terreno`: x, y, ancho, largo del lote (límite de propiedad, cotas, vereda). `calle`: nombre de la calle.
- Ambientes con `"exterior": true` (cochera, jardín, terraza, patio) no llevan muros. `piso`, `npt` por ambiente (por defecto `npt_interior`, 0.15).
- `cortes`: nombre, p1, p2 y `mira` "+"/"-" para dibujar los cortes A-A', B-B'.
- `membrete`: proyecto, ubicacion, propietario, plano, proyecto_por, fecha, escala, clave. `notas`: lista de notas.
- Se generan solos: ejes, cotas, claves de carpintería (P-1, V-1) con su tabla, cuadro de áreas (techada, terreno y área libre) y norte.

## Normativa peruana (Reglamento Nacional de Edificaciones, RNE)
El script NO valida el RNE: solo dibuja lo que se le pide. Antes de entregar, revisa el diseño contra el texto vigente en
https://ww3.vivienda.gob.pe/DGPRVU/docs/RNE/ (las normas se modifican con frecuencia; usa siempre el texto vigente).
- **A.010 Condiciones generales de diseño** (escaleras, art. 23, texto de la R.M. 191-2021-VIVIENDA): máximo 17 pasos entre descansos;
  descanso de 0.90 m mínimo en escalera lineal; paso mínimo 0.25 m en vivienda; contrapaso máximo 0.18 m.
- **A.120 Accesibilidad universal** (R.M. 075-2023-VIVIENDA, art. 6): rampa de ancho mínimo 1.00 m; pendiente 10 % hasta 0.30 m de desnivel
  y 8 % de 0.31 a 0.72 m; tramo máximo 9.00 m y luego descanso de 1.50 m.
- **A.020 Vivienda** y **A.130 Requisitos de seguridad**: VERIFICAR (hay modificaciones y proyectos en trámite; no se incluyen cifras aquí).
- Retiros, altura, área libre y coeficientes: no son del RNE sino del **certificado de parámetros urbanísticos** de la municipalidad. VERIFICAR siempre.
- Áreas mínimas de ambientes y dimensiones de puertas: VERIFICAR en A.010 / A.020 vigentes antes de fijar cifras.

## Capas
A-MUROS, A-MUROS-RELLENO, A-PUERTAS, A-VENTANAS, A-MOBILIARIO, A-COTAS, A-TEXTOS, A-CARPINTERIA, A-TERRENO, A-MARCO.
