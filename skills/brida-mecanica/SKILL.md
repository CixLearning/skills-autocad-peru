---
name: brida-mecanica
description: Genera en DXF (AutoCAD) el plano de fabricación de una brida (vista frontal con agujeros y corte A-A achurado) con cotas y cuadro de datos, a partir de sus dimensiones. Úsala para dibujo mecánico, tuberías, prácticas de dibujo industrial o planos de taller.
---

# Brida paramétrica (ingeniería mecánica)

> Basado en [autocad-claude-skills](https://github.com/santmun/autocad-claude-skills) de Santiago Muñoz (licencia MIT). Adaptación a normativa y términos de Perú. Los resultados son orientativos: los firma y sella un profesional colegiado.

## Requisitos
`pip install ezdxf matplotlib`

## Pasos
1. Pide el tamaño y la clase (por ejemplo 4" clase 150 RF) o las medidas en mm. Con tamaño y clase, usa las dimensiones de ASME B16.5
   y dile al usuario que las verifique contra la norma o el catálogo del fabricante.
2. Escribe un JSON como `ejemplos/brida_4in_150.json`: D_ext, D_agujeros (círculo de agujeros), n_agujeros, d_agujero, espesor,
   D_cara y h_cara (cara realzada), D_cuello, L_total y D_interior; más título, material y norma.
3. Ejecuta: `python scripts/generar.py datos.json brida.dxf --png vista.png`
4. Revisa el PNG y entrega el DXF.

## Qué dibuja
Vista frontal (diámetros, agujeros equiespaciados, ejes, cota y nota de agujeros), corte A-A con achurado ANSI31, cotas, y cuadro de datos con material y norma.
Para otras piezas de revolución (poleas, bujes, tapas) se puede adaptar el perfil de la función `half()`.

## Nivel profesional
- Agujeros a horcajadas de los ejes (desfasados 180°/n), como pide ASME B16.5.
- Acabado de cara (`acabado_cara`) y peso calculado con `densidad_g_cm3` (7.85 para acero al carbón). Compáralo con el catálogo.
- Tabla de tolerancias generales ISO 2768-m, sistema de proyección (`proyeccion`) y notas. `membrete` (clave M-01).

## Normas
- **ASME B16.5** (bridas de tubería) y **ISO 2768-m** (tolerancias generales) son normas internacionales: se usan igual en Perú, no se "peruanizan".
  Las medidas del ejemplo son las de la brida deslizante (slip-on) de 4" clase 150 RF; VERIFICAR contra la norma o el fabricante.
- Equivalente peruano (Norma Técnica Peruana, INACAL) de ASME B16.5 o ISO 2768: VERIFICAR si existe y su estado en https://www.gob.pe/inacal (no se afirma una NTP concreta).
- El proyecto debe cumplir además el código de la instalación (por ejemplo ASME B31.3 en tuberías de proceso): VERIFICAR según el caso.
