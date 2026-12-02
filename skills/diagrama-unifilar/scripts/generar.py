"""Proyecto eléctrico residencial (Perú): cuadro de cargas, protecciones, conductores en mm², caída de tensión,
conductor de protección (puesta a tierra), diagrama unifilar con pozo a tierra, simbología, notas y rótulo.

Suministro: monofásico 220 V (2 hilos) o trifásico 380/220 V (4 hilos), 60 Hz (CNE-Utilización, Regla 020-501/502).
Todos los circuitos derivados se dibujan a 220 V entre fase y neutro.

Uso:  python generar.py datos.json salida.dxf [--png vista.png]
JSON: {"titulo", "suministro": "monofasico" | "trifasico", "fp": 0.9, "factor_demanda": 0.8, "longitud_alimentador": 12,
       "circuitos": [{"id": "C1", "descripcion": "Alumbrado 1er piso", "watts": 960, "longitud_m": 18}, ...],
       "membrete": {...}, "notas": [...]}

Fuentes de los valores (texto oficial gratuito, MINEM / MVCS):
- CNE-Utilización, R.M. 037-2006-MEM/DM: https://cdn.www.gob.pe/uploads/document/file/898623/C%C3%B3digo_Nacional_de_Electricidad__Utilizaci%C3%B3n_.pdf
  Regla 050-102 (caída de tensión: alimentador 2,5 %; derivado 2,5 %; total 4 %), Regla 050-106(9) (corrientes mínimas de alimentador en vivienda),
  Regla 050-402 (mínimo de circuitos), Regla 020-132 (diferencial de 30 mA), Reglas 060-702 y 060-712 (electrodo de varilla; R <= 25 ohm),
  Tabla 2 (capacidad de corriente, cobre PVC 70 C, método B1, 2 conductores cargados), Tabla 16 (sección mínima del conductor de protección).
- Norma EM.010 del RNE (R.M. 083-2019-VIVIENDA): contenido del proyecto y rótulo del plano.
Los criterios marcados "criterio del skill" NO son exigencias del CNE. Todo resultado es orientativo y debe validarlo un ingeniero colegiado.
"""
import json, sys
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA

# Interruptores termomagnéticos: valores comerciales usuales. VERIFICAR disponibilidad con el fabricante.
BREAKERS = [10, 16, 20, 25, 32, 40, 50, 63, 80, 100, 125]
# Secciones de cobre en mm2 y capacidad de corriente en A: CNE-U Tabla 2, método B1, PVC 70 C, 2 conductores cargados.
SECC = [1.5, 2.5, 4, 6, 10, 16, 25, 35]
AMP_B1 = {1.5: 17.5, 2.5: 24, 4: 32, 6: 41, 10: 57, 16: 76, 25: 101, 35: 125}
SECC_MIN_CIRCUITO = 2.5      # criterio del skill (el CNE-U fija 2,5 mm2 mínimo para alimentadores en vivienda, Regla 050-106(9)); VERIFICAR para circuitos
RHO = 0.0209                 # ohm·mm2/m, cobre a ~70 C (supuesto del skill)
V = 220                      # V fase-neutro
# CNE-U Tabla 16: sección mínima del conductor de protección según la capacidad del dispositivo de sobrecorriente
TABLA16 = [(20, 2.5), (30, 4), (40, 6), (60, 6), (100, 10), (200, 16)]
LIM_ALIM, LIM_DER, LIM_TOTAL = 2.5, 2.5, 4.0   # CNE-U Regla 050-102

def fmt(x):
    return f"{x:g}"

def breaker(i):
    return next(b for b in BREAKERS if b >= i * 1.25)      # 1,25 · I: criterio del skill

def seccion_para(In, e_fun, emax, smin=SECC_MIN_CIRCUITO):
    """Menor sección con capacidad >= In (interruptor) y caída de tensión <= emax."""
    for s in SECC:
        if s >= smin and AMP_B1[s] >= In and e_fun(s) <= emax:
            return s
    return SECC[-1]

def caida(L, I, S):
    return 100 * 2 * RHO * L * I / (S * V)      # monofásico fase-neutro

def tierra(itm):
    return next(s for a, s in TABLA16 if itm <= a)

def membrete(msp, txt, X1, Y0, h, M, plano, lay):
    W, H = 46 * h, 10 * h; x0 = X1 - W
    L = lambda a, b, **k: msp.add_line(a, b, dxfattribs={"layer": lay, **k})
    for y in (Y0, Y0 + H): L((x0, y), (X1, y), lineweight=50)
    L((x0, Y0), (x0, Y0 + H), lineweight=50)
    c1, c2 = x0 + 0.58 * W, x0 + 0.8 * W
    L((c1, Y0), (c1, Y0 + H)); L((c2, Y0), (c2, Y0 + H))
    rows = [("PROYECTO", M.get("proyecto", "-")), ("PLANO", M.get("plano", plano)),
            ("UBICACIÓN", M.get("ubicacion", "-")), ("PROPIETARIO", M.get("propietario", "-"))]
    for i, (k, v) in enumerate(rows):
        y = Y0 + H - (i + 1) * H / 4
        if i: L((x0, y + H / 4), (c1, y + H / 4), color=8)
        txt(k, (x0 + h * 0.6, y + H / 4 - h * 0.9), h * 0.55, TA.MIDDLE_LEFT, color=8)
        txt(v, (x0 + h * 0.6, y + h * 0.9), h * (1.0 if i < 2 else 0.85), TA.MIDDLE_LEFT)
    for i, (k, v) in enumerate([("ING. RESPONSABLE (CIP)", M.get("proyecto_por", "-")), ("REVISÓ", M.get("reviso", "-")), ("FECHA", M.get("fecha", "-"))]):
        y = Y0 + H - (i + 1) * H / 3
        if i: L((c1, y + H / 3), (c2, y + H / 3), color=8)
        txt(k, (c1 + h * 0.5, y + H / 3 - h * 0.9), h * 0.55, TA.MIDDLE_LEFT, color=8)
        txt(v, (c1 + h * 0.5, y + h * 1.1), h * 0.65, TA.MIDDLE_LEFT)
    L((c2, Y0 + H / 2), (X1, Y0 + H / 2), color=8)
    txt("ESCALA", (c2 + h * 0.5, Y0 + H - h * 0.9), h * 0.55, TA.MIDDLE_LEFT, color=8)
    txt(M.get("escala", "S/E"), (c2 + h * 0.5, Y0 + H * 0.68), h * 1.1, TA.MIDDLE_LEFT)
    txt("CLAVE", (c2 + h * 0.5, Y0 + H / 2 - h * 0.9), h * 0.55, TA.MIDDLE_LEFT, color=8)
    txt(M.get("clave", "IE-01"), (c2 + h * 0.5, Y0 + H * 0.2), h * 1.8, TA.MIDDLE_LEFT, color=4)

def main(src, out, png=None):
    d = json.load(open(src, encoding="utf-8")); fp = d.get("fp", 0.9)
    tri = d.get("suministro", "monofasico") == "trifasico"
    FASES = ["R", "S", "T"] if tri else ["L"]
    C = d["circuitos"]
    fd = d.get("factor_demanda", 1.0)
    total = sum(c["watts"] for c in C)
    # alimentador (CNE-U 050-106(9) para vivienda: corriente mínima 15 A hasta 3 kW, 25 A hasta 5 kW, 40 A hasta 8 kW)
    Pdem = total * fd
    if tri:
        Idis = Pdem / (3 * V * fp)
    else:
        Idis = Pdem / (V * fp)
    Imin = 15 if Pdem <= 3000 else 25 if Pdem <= 5000 else 40 if Pdem <= 8000 else 0
    if tri and Imin: Imin = 15 if Pdem <= 8000 else 0
    Ialim = max(Idis, Imin)
    main_int = breaker(Ialim)
    La = d.get("longitud_alimentador", 10)
    Ia_caida = Idis if not tri else Idis
    def ea_fun(S):
        return caida(La, Ia_caida, S) if not tri else 100 * (3 ** 0.5) * RHO * La * Ia_caida / (S * 380)
    sec_a = seccion_para(main_int, ea_fun, LIM_ALIM, smin=2.5)
    e_a = ea_fun(sec_a); pe_a = tierra(main_int)
    emax_der = min(LIM_DER, LIM_TOTAL - e_a)
    for c in C:
        c["volts"] = V
        c["I"] = c["watts"] / (V * fp)
        c["int"] = breaker(c["I"]); c["polos"] = 1
        L = c.get("longitud_m", 15)
        c["sec"] = seccion_para(c["int"], lambda S: caida(L, c["I"], S), emax_der)
        c["L"] = L; c["e"] = caida(L, c["I"], c["sec"]); c["pe"] = tierra(c["int"])
        c["tubo"] = c.get("tubo", "VERIF.")
    # reparto entre fases (monofásico: una sola fase)
    carga = {f: 0 for f in FASES}
    for c in sorted(C, key=lambda c: -c["watts"]):
        f = min(carga, key=carga.get); c["fase"] = f; carga[f] += c["watts"]
    load = carga
    desb = (max(load.values()) - min(load.values())) / max(load.values()) * 100 if tri and max(load.values()) else 0.0
    Imax = Ialim
    Etot = max(c["e"] for c in C) + e_a
    # CNE-U 050-402: mínimo de circuitos derivados en unidades de vivienda
    min_circ = 2 if Pdem <= 5000 else 3 if Pdem <= 8000 else None

    doc = ezdxf.new("R2018", setup=True); msp = doc.modelspace()
    for n, col, lt in (("E-BUS", 1, "CONTINUOUS"), ("E-CIRCUITOS", 4, "CONTINUOUS"), ("E-SIMBOLOS", 2, "CONTINUOUS"),
                       ("E-TIERRA", 3, "CONTINUOUS"), ("E-TEXTOS", 7, "CONTINUOUS"), ("E-TABLA", 3, "CONTINUOUS"),
                       ("E-MARCO", 7, "CONTINUOUS")):
        doc.layers.add(n, color=col, linetype=lt)
    doc.styles.add("ELEC", font="arial.ttf")
    h = 2.5
    def txt(s, p, hh=h, al=TA.MIDDLE_LEFT, lay="E-TEXTOS", color=256):
        msp.add_text(s, height=hh, dxfattribs={"layer": lay, "style": "ELEC", "color": color}).set_placement(p, align=al)
    L = lambda a, b, lay="E-CIRCUITOS", lw=25, **k: msp.add_line(a, b, dxfattribs={"layer": lay, "lineweight": lw, **k})

    def interruptor(x, y, label):
        L((x, y), (x + 4, y)); msp.add_circle((x + 4.6, y), 0.6, dxfattribs={"layer": "E-SIMBOLOS"})
        msp.add_arc((x + 7, y), 2.4, 20, 160, dxfattribs={"layer": "E-SIMBOLOS"})
        msp.add_circle((x + 9.4, y), 0.6, dxfattribs={"layer": "E-SIMBOLOS"}); L((x + 10, y), (x + 14, y))
        txt(label, (x + 7, y + 3.4), h * 0.75, TA.BOTTOM_CENTER)
    def tierra_sym(x, y, lay="E-TIERRA"):
        for k, w in enumerate((3, 2, 1)):
            L((x - w, y - k * 0.9), (x + w, y - k * 0.9), lay, 35)

    # ---- acometida, medidor, principal, diferencial, pozo a tierra
    bx, top = 40, 0
    sumin = "TRIFÁSICO 380/220 V · 4H" if tri else "MONOFÁSICO 220 V · 2H"
    txt(f"ACOMETIDA {sumin} · 60 Hz", (bx, top + 22), h, TA.MIDDLE_CENTER)
    L((bx, top + 19), (bx, top + 14), "E-BUS", 50)
    msp.add_circle((bx, top + 10), 4, dxfattribs={"layer": "E-SIMBOLOS"}); txt("M", (bx, top + 10), h * 1.3, TA.MIDDLE_CENTER)
    txt("MEDIDOR (CONCESIONARIA)", (bx + 6, top + 10), h * 0.8)
    L((bx, top + 6), (bx, top + 2), "E-BUS", 50)
    msp.add_arc((bx, top - 1), 3, 110, 250, dxfattribs={"layer": "E-SIMBOLOS"})
    L((bx, top - 4), (bx, top - 8), "E-BUS", 50)
    pol = "4P" if tri else "2P"
    txt(f"INT. GENERAL {pol}-{main_int} A  +  INT. DIFERENCIAL ≤ 30 mA", (bx + 5, top - 0.5), h * 0.9)
    fil = "3-" + fmt(sec_a) + " + 1-" + fmt(sec_a) + "N" if tri else "1-" + fmt(sec_a) + " + 1-" + fmt(sec_a) + "N"
    txt(f"ALIMENTADOR {fil} + 1-{fmt(pe_a)}PE mm² Cu · e = {e_a:.2f} %", (bx + 5, top - 4.2), h * 0.7)
    # pozo a tierra (CNE-U Reglas 060-702 y 060-712)
    L((bx - 4, top + 10), (bx - 24, top + 10), "E-TIERRA"); L((bx - 24, top + 10), (bx - 24, top + 4), "E-TIERRA")
    tierra_sym(bx - 24, top + 4)
    txt("POZO A TIERRA: VARILLA Ø16 mm (5/8\") Cu o acero-cobre", (bx - 24, top + 0.5), h * 0.6, TA.TOP_CENTER)
    txt("R ≤ 25 Ω (CNE-U 060-712)", (bx - 24, top - 1.8), h * 0.6, TA.TOP_CENTER)
    # tablero
    n = len(C); yb0 = top - 12; yb1 = yb0 - n * 9
    msp.add_lwpolyline([(bx - 6 - 2 * len(FASES), yb0 + 3), (bx + 106, yb0 + 3), (bx + 106, yb1 - 3), (bx - 6 - 2 * len(FASES), yb1 - 3)], close=True,
                       dxfattribs={"layer": "E-MARCO", "linetype": "DASHED"})
    txt(f"TABLERO GENERAL · {n} CIRCUITOS · BARRA DE TIERRA", (bx - 5, yb1 - 6.5), h * 0.8)
    L((bx, top - 8), (bx, yb0 + 3), "E-BUS", 50)
    xfase = {f: bx + 2 * (i - (len(FASES) - 1) / 2) * 1.0 for i, f in enumerate(FASES)}
    xtierra = bx - 3 - 2 * len(FASES)
    for f in FASES:
        L((xfase[f], yb0), (xfase[f], yb1), "E-BUS", 70)
        txt(f, (xfase[f], yb0 + 1.6), h * 0.75, TA.BOTTOM_CENTER)
    L((xtierra, yb0), (xtierra, yb1), "E-TIERRA", 50)
    txt("T", (xtierra, yb0 + 1.6), h * 0.75, TA.BOTTOM_CENTER, "E-TIERRA")
    for k, c in enumerate(C):
        y = yb0 - 4 - k * 9
        xs = xfase[c["fase"]]
        msp.add_circle((xs, y), 0.6, dxfattribs={"layer": "E-BUS"})
        L((xs, y), (bx + 4 + len(FASES), y))
        interruptor(bx + 4 + len(FASES), y, f"1P-{c['int']}A")
        txt(f"{c['id']}  {c['descripcion']}", (bx + 22, y + 1.5), h * 0.85)
        txt(f"{c['watts']:.0f} W · 220 V · 1-{fmt(c['sec'])} + 1-{fmt(c['sec'])}N + 1-{fmt(c['pe'])}PE mm² · {c['L']:.0f} m · e={c['e']:.2f}%",
            (bx + 22, y - 2), h * 0.62)

    # ---- cuadro de cargas
    cols = [("CIRC.", 8), ("DESCRIPCIÓN", 30), ("W", 9), ("FASE", 8), ("V", 6), ("I (A)", 8),
            ("PROT.", 10), ("L (m)", 7), ("SECC. mm²", 10), ("PE mm²", 8), ("e %", 7), ("TUBO", 9)]
    X0 = bx + 118; Y0 = top + 16; rh = 5.0
    Wt = sum(w for _, w in cols)
    rows = []
    for c in C:
        rows.append([c["id"], c["descripcion"], f"{c['watts']:,.0f}", c["fase"], "220", f"{c['I']:.1f}", f"1P-{c['int']}",
                     f"{c['L']:.0f}", fmt(c["sec"]), fmt(c["pe"]), f"{c['e']:.2f}", str(c["tubo"])])
    rows.append(["", "TOTAL / ALIMENTADOR", f"{total:,.0f}", "+".join(FASES), "", f"{Imax:.1f}",
                 f"{pol}-{main_int}", f"{La:.0f}", fmt(sec_a), fmt(pe_a), f"{e_a:.2f}", "VERIF."])
    txt(d.get("titulo", "CUADRO DE CARGAS"), (X0, Y0 + 12), h * 1.25, TA.BOTTOM_LEFT)
    txt("CUADRO DE CARGAS", (X0, Y0 + 3), h * 1.1, TA.BOTTOM_LEFT)
    nr = len(rows) + 1
    for k in range(nr + 1):
        L((X0, Y0 - k * rh), (X0 + Wt, Y0 - k * rh), "E-TABLA")
    x = X0
    for name, w in cols:
        L((x, Y0), (x, Y0 - nr * rh), "E-TABLA"); txt(name, (x + w / 2, Y0 - rh / 2), h * 0.55, TA.MIDDLE_CENTER, color=3); x += w
    L((x, Y0), (x, Y0 - nr * rh), "E-TABLA")
    for r, row in enumerate(rows):
        x = X0
        for (name, w), v in zip(cols, row):
            al = TA.MIDDLE_LEFT if name == "DESCRIPCIÓN" else TA.MIDDLE_CENTER
            txt(v, (x + (1 if al == TA.MIDDLE_LEFT else w / 2), Y0 - rh * (r + 1.5)), h * 0.62, al); x += w
    yn = Y0 - rh * (nr + 1.2)
    res = [f"Carga instalada {total:,.0f} W · máxima demanda {Pdem:,.0f} W (factor de demanda {fd}) · corriente de diseño {Idis:.1f} A",
           (f"Desbalance entre fases = {desb:.1f} %" if tri else "Suministro monofásico: una sola fase"),
           f"Caída de tensión: alimentador {e_a:.2f} % (límite {LIM_ALIM} %) · derivado máx. {max(c['e'] for c in C):.2f} % · total {Etot:.2f} % (límite {LIM_TOTAL} %)  [CNE-U 050-102]",
           ("Circuitos derivados mínimos (CNE-U 050-402): " + (f"{min_circ}; proyecto tiene {len(C)}" if min_circ else "VERIFICAR (más de 8 kW)"))]
    txt("RESUMEN", (X0, yn), h * 1.0, TA.BOTTOM_LEFT)
    for i, s_ in enumerate(res):
        txt(s_, (X0, yn - 4 - i * 4), h * 0.72)
    # simbología
    ys = yn - 26
    txt("SIMBOLOGÍA", (X0, ys), h * 1.0, TA.BOTTOM_LEFT)
    msp.add_circle((X0 + 3, ys - 5), 2, dxfattribs={"layer": "E-SIMBOLOS"}); txt("M", (X0 + 3, ys - 5), h * 0.7, TA.MIDDLE_CENTER)
    txt("Medidor (concesionaria)", (X0 + 8, ys - 5), h * 0.7)
    msp.add_arc((X0 + 45, ys - 6), 2.4, 20, 160, dxfattribs={"layer": "E-SIMBOLOS"}); txt("Interruptor termomagnético", (X0 + 50, ys - 5), h * 0.7)
    tierra_sym(X0 + 3, ys - 11); txt("Conexión a tierra", (X0 + 8, ys - 12), h * 0.7)
    L((X0 + 42, ys - 12), (X0 + 48, ys - 12), "E-BUS", 70); txt("Barra de fase", (X0 + 50, ys - 12), h * 0.7)
    # notas
    yn2 = ys - 22
    notas = d.get("notas", ["Diseño según CNE-Utilización (R.M. 037-2006-MEM/DM) y Norma EM.010 del RNE.",
                            "Conductores de cobre; secciones y capacidades según CNE-U Tabla 2 (PVC 70 °C, método B1). Verificar método real de instalación.",
                            "Caída de tensión: e % = 2·ρ·L·I / (S·V), ρ = 0,0209 Ω·mm²/m (supuesto). Límites: 2,5 % alimentador, 2,5 % derivado, 4 % total.",
                            "Interruptor termomagnético = 1,25 · I de diseño (criterio del skill). Conductor de protección según CNE-U Tabla 16.",
                            "Interruptor diferencial de 30 mA (CNE-U 020-132). Puesta a tierra R ≤ 25 Ω (CNE-U 060-712).",
                            "Diámetro de tubería: verificar según CNE-U. Tensión de suministro y punto de entrega según factibilidad de la concesionaria.",
                            "Proyecto orientativo: debe revisarlo, firmarlo y sellarlo un ingeniero colegiado (CIP)."])
    txt("NOTAS", (X0, yn2), h * 1.0, TA.BOTTOM_LEFT)
    for i, s_ in enumerate(notas):
        txt(f"{i + 1}. {s_}", (X0, yn2 - 4 - i * 3.8), h * 0.65)

    # ---- marco y membrete
    FX0, FX1 = bx - 40, X0 + Wt + 14
    FY1 = Y0 + 22; FY0 = min(yb1 - 14, yn2 - 4 - len(notas) * 3.8 - 32)
    msp.add_lwpolyline([(FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)], close=True, dxfattribs={"layer": "E-MARCO", "lineweight": 70})
    membrete(msp, txt, FX1, FY0, h, d.get("membrete", {}), "DIAGRAMA UNIFILAR Y CUADRO DE CARGAS", "E-MARCO")
    doc.set_modelspace_vport(height=(FY1 - FY0) * 1.05, center=((FX0 + FX1) / 2, (FY0 + FY1) / 2))
    doc.saveas(out)
    print(f"DXF: {out} | total {total} W | demanda {Pdem:.0f} W | fases {load} | desbalance {desb:.1f}% | "
          f"general {pol}-{main_int}A | e total máx {Etot:.2f}%")
    if png: preview(doc, png)

def preview(doc, png):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    fig = plt.figure(figsize=(16, 9.5)); ax = fig.add_axes([0, 0, 1, 1])
    Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(doc.modelspace())
    fig.savefig(png, dpi=140, facecolor="#212830"); print("PNG:", png)

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[a.index("--png") + 1] if "--png" in a else None)
