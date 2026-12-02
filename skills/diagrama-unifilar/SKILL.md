---
name: diagrama-unifilar
description: Calcula el cuadro de cargas de una instalación eléctrica residencial en Perú (corriente, interruptores, secciones en mm², caída de tensión, puesta a tierra) y dibuja en DXF (AutoCAD) el diagrama unifilar y la tabla. Úsala para proyectos eléctricos de viviendas o locales pequeños.
---

# Cuadro de cargas + diagrama unifilar (instalaciones eléctricas, Perú)

> Basado en [autocad-claude-skills](https://github.com/santmun/autocad-claude-skills) de Santiago Muñoz (licencia MIT). Adaptación a normativa y términos de Perú. Los resultados son orientativos: los firma y sella un profesional colegiado.

Pensado para Perú: monofásico 220 V (2 hilos) o trifásico 380/220 V (4 hilos), 60 Hz (CNE-Utilización, reglas 020-501 y 020-502).
Los resultados son orientativos: el proyecto lo firma un ingeniero colegiado (CIP). Todo valor marcado "criterio del skill" NO es exigencia del CNE.

## Requisitos
`pip install ezdxf matplotlib`

## Pasos
1. Pide la lista de circuitos: id, descripción, watts y longitud (tablero al punto más lejano, m). Si el usuario solo describe la vivienda,
   propón circuitos típicos (alumbrado, tomacorrientes, cocina, terma, bomba) en circuitos propios para cargas grandes, y dile qué supusiste.
2. Escribe un JSON como `ejemplos/casa_habitacion.json` con `suministro` ("monofasico" o "trifasico"), `fp`, `factor_demanda` y `longitud_alimentador`.
3. Ejecuta: `python scripts/generar.py datos.json unifilar.dxf --png vista.png`
4. Reporta carga instalada, máxima demanda, interruptor general, caída de tensión total y, en trifásico, el desbalance entre fases.
5. Entrega el DXF.

## Qué calcula
- I = W / (V · fp), con V = 220 V en cada circuito (fase-neutro).
- Interruptor = siguiente valor comercial ≥ 1.25 · I (criterio del skill). VERIFICAR valores comerciales con el fabricante.
- Sección de cobre en mm² por capacidad de corriente (CNE-U **Tabla 2**, PVC 70 °C, método B1, 2 conductores cargados) y por caída de tensión.
  Valores usados: 1.5 → 17.5 A, 2.5 → 24 A, 4 → 32 A, 6 → 41 A, 10 → 57 A, 16 → 76 A, 25 → 101 A, 35 → 125 A. Si el método de instalación real es otro, VERIFICAR en el CNE-U.
- Caída de tensión: e % = 2·ρ·L·I / (S·V), con ρ = 0.0209 Ω·mm²/m (supuesto del skill). Límites (CNE-U **050-102**): alimentador 2.5 %, derivado 2.5 %, total 4 %.
- Alimentador de vivienda (CNE-U **050-106(9)**): corriente mínima 15 A hasta 3 kW, 25 A hasta 5 kW, 40 A hasta 8 kW (monofásico); sección mínima 2.5 mm².
- Mínimo de circuitos derivados (CNE-U **050-402**): 2 hasta 5 kW y 3 de más de 5 hasta 8 kW. Más de 8 kW: VERIFICAR.
- Conductor de protección (CNE-U **Tabla 16**): hasta 20 A → 2.5 mm²; 30 A → 4; 40 y 60 A → 6; 100 A → 10; 200 A → 16.
- Interruptor diferencial de 30 mA como protección adicional (CNE-U **020-132**).
- Pozo a tierra: varilla de acero-cobre Ø 16 mm (cobre Ø 13 mm), profundidad ≥ 2.5 m (CNE-U **060-702**); resistencia ≤ 25 Ω (CNE-U **060-712**).
- Trifásico: reparte los circuitos entre R, S, T (balanceo greedy) y reporta el desbalance.

## Fuentes (texto oficial gratuito)
- CNE-Utilización (R.M. 037-2006-MEM/DM): https://cdn.www.gob.pe/uploads/document/file/898623/C%C3%B3digo_Nacional_de_Electricidad__Utilizaci%C3%B3n_.pdf
- Norma EM.010 Instalaciones Eléctricas Interiores del RNE (R.M. 083-2019-VIVIENDA): https://cdn.www.gob.pe/uploads/document/file/2686413/EM.010%20Instalaciones%20El%C3%A9ctricas%20Interiores.pdf
  (planos en formatos NTP, rótulo con nombre y número de CIP del ingeniero; el proyecto incluye memoria descriptiva, cálculos, especificaciones técnicas y planos).

## Pendiente de VERIFICAR
- Diámetro de tubería (el cuadro muestra "VERIF."): según el CNE-U y el tipo de tubería.
- Factores de demanda y cargas mínimas por ambiente (el `factor_demanda` del JSON es una entrada, no un valor del CNE).
- Tensión y punto de entrega: los define la concesionaria (por ejemplo ENSA en Lambayeque); pedir factibilidad de suministro.
- Textos del CNE-U pueden haber sido modificados: usar siempre el texto vigente del MINEM.
