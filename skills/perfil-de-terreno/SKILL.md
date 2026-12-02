---
name: perfil-de-terreno
description: Dibuja en DXF (AutoCAD) un perfil longitudinal de terreno con rasante de proyecto, pendientes, zonas de corte y relleno y la tabla de progresivas y elevaciones. Úsala para caminos, calles, drenajes, canales o tareas de vías en Perú.
---

# Perfil longitudinal con rasante (ingeniería civil, Perú)

> Basado en [autocad-claude-skills](https://github.com/santmun/autocad-claude-skills) de Santiago Muñoz (licencia MIT). Adaptación a normativa y términos de Perú. Los resultados son orientativos: los firma y sella un profesional colegiado.

## Requisitos
`pip install ezdxf matplotlib shapely`

## Pasos
1. Pide la progresiva (m) y la elevación de cada estación (nivelación, estación total o Excel). Pide la rasante como puntos de inflexión
   vertical (PIV): progresiva y elevación. Si no hay rasante, propón una y dile cuál propusiste (ver límites abajo).
2. Escribe un JSON como `ejemplos/camino_vecinal.json` (exageración vertical, escala horizontal, intervalo de la tabla).
3. Ejecuta: `python scripts/generar.py datos.json perfil.dxf --png vista.png`
4. Revisa el PNG. Reporta el área de corte y de relleno y los volúmenes que imprime el script.
5. Entrega el DXF (File > Open, luego `ZOOM` `E`).

## Qué dibuja
Retícula de elevaciones, terreno natural (naranja), rasante (rojo) con pendiente de cada tramo, achurado de corte (rojo) y relleno (verde),
y tabla: progresiva 0+000.00, elevación de terreno y de rasante, espesor de corte y de relleno.

## Nivel profesional
- Curvas verticales parabólicas: cada PIV interior puede llevar un tercer valor, la longitud de curva L: `[progresiva, elevación, L]`. Se rotulan PCV, PIV, PTV y K = L / |p2 − p1|.
- Subrasante: `espesor_pavimento` (m).
- Volúmenes por áreas medias con `seccion: {ancho_corona, talud_corte, talud_terraplen}` (taludes H:V; "terraplén" = relleno).
- `membrete` (clave PL-01), marco y notas.

## Normativa peruana: Manual de Carreteras DG-2018 (MTC)
Texto: https://portal.mtc.gob.pe/transportes/caminos/normas_carreteras/documentos/manuales/Manual.de.Carreteras.DG-2018.pdf
Aplica a carreteras. Para calles urbanas (Norma CE.010 del RNE) y canales, VERIFICAR la norma correspondiente.
- Pendiente mínima: del orden de **0.5 %** (sección 303.03.01).
- Pendientes máximas: **Tabla 303.01** del manual, según clasificación de la vía, velocidad y orografía. Referencia leída del texto (VERIFICAR en la tabla antes de usar):
  carreteras de tercera clase hasta 8 a 10 % según velocidad y orografía; hasta +1 % en casos excepcionales justificados;
  más de 10 % solo en tramos de 180 m o menos; promedio máximo de 6 % en tramos de 2,000 m; evitar más de 8 % en curvas de radio menor a 50 m.
- Longitud de curva vertical (parámetro K): **Tabla 303.02** (curvas convexas) y tablas siguientes (cóncavas). VERIFICAR los valores en el manual vigente; el script solo calcula K.
- El rango "0.5 % a 8 %" que el script sugería por defecto es solo orientativo, no una exigencia del manual.
- Taludes, ancho de calzada y de corona: VERIFICAR según la clasificación (por demanda y orografía) en el manual.
