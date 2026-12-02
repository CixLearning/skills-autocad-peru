---
name: cuadro-de-datos-tecnicos
description: Genera en DXF (AutoCAD) el polígono de un terreno y su cuadro de datos técnicos (vértice, lado, distancia, ángulo interno, coordenadas UTM, área y perímetro) a partir de coordenadas. Úsala para levantamientos topográficos, planos perimétricos, independización, saneamiento físico-legal o tareas de topografía en Perú.
---

# Cuadro de datos técnicos (topografía, Perú)

> Basado en [autocad-claude-skills](https://github.com/santmun/autocad-claude-skills) de Santiago Muñoz (licencia MIT). Adaptación a normativa y términos de Perú. Los resultados son orientativos: los firma y sella un profesional colegiado.

Convierte una lista de vértices (x = Este, y = Norte, en metros) en un plano listo para AutoCAD: polígono, vértices numerados,
distancia de cada lado, ángulos internos, área al centro, norte, límites y colindantes, y el cuadro de datos técnicos
(vértice, lado, rumbo, distancia, ángulo, norte, este) con área en m² y ha y perímetro.
En Perú este cuadro se llama "cuadro de datos técnicos" (término usado por SUNARP). No se usa "cuadro de construcción".

## Requisitos
`pip install ezdxf matplotlib`

## Pasos
1. Pide las coordenadas (libreta, Excel/CSV, título de propiedad o foto). Si solo hay rumbos y distancias, conviértelos a coordenadas.
2. Escribe un JSON como `ejemplos/terreno_lote.json` (título, propietario, vértices en orden de recorrido, colindantes por lado).
3. Ejecuta: `python scripts/generar.py datos.json terreno.dxf --png vista.png`
4. Revisa el PNG. Entrega el DXF (File > Open, luego `ZOOM` `E`).
5. Reporta el área y el perímetro que imprime el script.

## Sistema de coordenadas (Perú)
- Datum oficial: **SIRGAS-REGGEN** (Instituto Geográfico Nacional, R.J. 079-2006-IGN; texto: https://faolex.fao.org/docs/pdf/per63306.pdf).
  WGS84 se usa en la práctica (GPS) como elipsoide de referencia. Los planos antiguos pueden estar en PSAD56: indica siempre el datum.
- Proyección UTM, **zona 17, 18 o 19 Sur** según la ubicación del terreno (la costa norte, como Chiclayo, cae en la 17 Sur). VERIFICAR la zona de cada proyecto.
- El campo `sistema` del JSON se imprime en el plano (ejemplo: "UTM ZONA 17 SUR, SIRGAS-REGGEN (WGS84)").

## Registros Públicos (SUNARP)
La Resolución 296-2004-SUNARP/SN usa el término "cuadro de datos técnicos" para planos que se presentan al registro
(https://www.sunarp.gob.pe/ECR/archivos/Directivas%20Registrales/RESOLUCION%20296-2004-SUNARP-SN.pdf). El plano debe llevar la firma
de un profesional competente (ingeniero o arquitecto colegiado). Esta resolución puede haber sido reemplazada o modificada: VERIFICAR la directiva vigente
y los requisitos de la zona registral antes de presentar.

## Capas
T-POLIGONAL, T-VERTICES, T-DISTANCIAS, T-ANGULOS, T-CUADRICULA, T-COLINDANCIAS, T-CUADRO, T-TEXTOS, T-MARCO.

## Nivel profesional
Retícula de coordenadas UTM, ángulos internos, polígono achurado, colindantes por lado, escala gráfica, norte, notas y membrete (clave T-01).
El cuadro incluye la comprobación de la suma de ángulos internos, (n − 2) · 180°.
Campos opcionales: `sistema`, `colindancias` (una por lado, en el orden de los vértices), `membrete`, `notas`.
