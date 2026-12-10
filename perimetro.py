#!/usr/bin/env python3
"""Anexo geométrico reproducible. Sin red. No interpreta ni autoriza."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

R = 6_371_008.8
MISSING_FIELDS = [
    "Identificar cada vía por su nombre completo y cada punto citado por su cruce o coordenadas.",
    "Precisar el punto exacto de referencia, sus coordenadas, sistema de referencia y fuente cartográfica.",
    "Definir cómo medir los 500 m, cómo tratar el límite y qué cambia según el modo de desplazamiento.",
    "Entregar un plano o archivo geográfico utilizable, con escala, fecha y cruces identificables.",
    "Responder por escrito qué corresponde hacer respecto de las paradas y transbordos consultados, y qué excepciones contempla la medida, si las hay.",
]

def number(raw, field, low, high):
    if isinstance(raw, bool) or not isinstance(raw, (int, float)) or not math.isfinite(raw) or not low <= raw <= high:
        raise ValueError(f"{field}: se esperaba un número finito entre {low} y {high}")
    return float(raw)

def distance(lat1, lon1, lat2, lon2):
    a, b, dl = map(math.radians, (lat1, lat2, lon2-lon1))
    h = math.sin((b-a)/2)**2 + math.cos(a)*math.cos(b)*math.sin(dl/2)**2
    return 2 * R * math.asin(math.sqrt(min(1.0, max(0.0, h))))

def input_point(p):
    if not isinstance(p, dict):
        raise ValueError("Cada punto debe ser un objeto JSON")
    lat = number(p.get("lat"), "lat", -90, 90)
    lon = number(p.get("lon"), "lon", -180, 180)
    u = p.get("incertidumbre_m")
    if u is not None:
        u = number(u, "incertidumbre_m", 0, 100000)
    if not isinstance(p.get("fuente"), str) or not p["fuente"].strip() or len(p["fuente"]) > 280:
        raise ValueError("Cada punto debe identificar su fuente (1–280 caracteres)")
    return lat, lon, u

def evaluate(cfg):
    if not isinstance(cfg, dict):
        raise ValueError("Se esperaba un objeto JSON")
    mode = cfg.get("modo")
    if mode not in ("demo", "pedido", "privado"):
        raise ValueError("modo: demo, pedido o privado")
    radius = number(cfg.get("radio_m"), "radio_m", 1, 100000)
    points = cfg.get("puntos", [])
    if not isinstance(points, list) or len(points) > 100:
        raise ValueError("puntos: se esperaba una lista de hasta 100 puntos")
    referencia = cfg.get("referencia_documental")
    if referencia is not None and (mode != "pedido" or not isinstance(referencia,str) or not referencia.strip() or len(referencia)>480):
        raise ValueError("referencia_documental: texto de hasta 480 caracteres, solo en modo pedido")
    report = {"modo": mode, "referencia_documental": referencia, "radio_m": radius, "estado": "ABSTAIN",
              "motivo": None, "resultados": [],
              "metodo": "Haversine, punto a punto; esfera de radio 6371008.8 m; coordenadas WGS84."}
    center = cfg.get("centro")
    if mode == "demo" and center and (center.get("lat"),center.get("lon")) != (0,0):
        raise ValueError("El modo demo solo admite el centro sintético 0,0")
    if mode == "pedido" and (center is not None or points):
        raise ValueError("El modo pedido no admite coordenadas")
    if center is None or not points:
        report["motivo"] = "Faltan coordenadas documentadas de referencia o puntos de consulta. No se calculó ninguna distancia."
        return report
    a,b,u = input_point(center)
    report["fuente_centro"] = center["fuente"]
    # Buffer declared by the input. It is not a certified error bound.
    model = cfg.get("margen_modelo_m")
    if model is not None:
        model = number(model, "margen_modelo_m", 0, 100000)
    for point in points:
        c,d,v = input_point(point)
        name = point.get("nombre")
        if not isinstance(name, str) or not name.strip() or len(name) > 80:
            raise ValueError("Cada punto debe tener un nombre (1–80 caracteres)")
        dist = distance(a,b,c,d)
        margin = None if None in (u,v,model) else u+v+model
        state = "ABSTAIN"
        if margin is not None:
            if dist + margin < radius - 1e-6:
                state = "INTERIOR HIPOTÉTICO"
            elif dist - margin > radius + 1e-6:
                state = "EXTERIOR HIPOTÉTICO"
        report["resultados"].append({"punto":name, "fuente":point["fuente"],
              "distancia_m":round(dist,3), "margen_declarado_m":margin,
              "relacion_geometrica":state})
    report["motivo"] = "El cálculo es hipotético. No determina el alcance jurídico ni verifica trayectos o transbordos."
    return report

def render(report, dst):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    ink = colors.HexColor("#10263e")
    blue = colors.HexColor("#17646c")
    p = ParagraphStyle("p", fontName="Helvetica", fontSize=10, leading=14, textColor=ink, spaceAfter=8)
    t = ParagraphStyle("t", parent=p, fontName="Helvetica-Bold", fontSize=23, leading=27, spaceAfter=12)
    h = ParagraphStyle("h", parent=p, fontName="Helvetica-Bold", fontSize=12, leading=16, spaceBefore=8)
    sm = ParagraphStyle("sm", parent=p, fontSize=8.5, leading=12)
    k = ParagraphStyle("k", parent=sm, fontName="Helvetica-Bold", textColor=blue, spaceAfter=10)
    pdf = SimpleDocTemplate(str(dst), pagesize=A4, rightMargin=48, leftMargin=48, topMargin=46,
        bottomMargin=46, invariant=1, title="Anexo técnico de delimitación", author="Anexo no oficial")
    def P(s, style=p):
        return Paragraph(escape(str(s)),style)
    badge = {"demo":"EJEMPLO SINTÉTICO · NO USAR PARA CIRCULAR", "pedido":"PEDIDO DE PRECISIÓN · SIN CÁLCULO",
             "privado":"ANEXO PRIVADO · CÁLCULO NO OFICIAL"}[report["modo"]]
    items = [P(badge,k), P("Delimitación de un radio",t),
             P(f"Radio indicado: {report['radio_m']:g} m. Alcance de la medida: {report['estado']}."),
             P(report["motivo"])]
    if report["referencia_documental"]:
        items.append(P(report["referencia_documental"]))
    if report["resultados"]:
        rows = [[P(x,sm) for x in ("Punto consultado","Distancia","Margen","Resultado del modelo")]]
        for row in report["resultados"]:
            marg = row["margen_declarado_m"]
            rows.append([P(row["punto"],sm),P(f"{row['distancia_m']:.2f} m",sm),
                         P("Sin dato" if marg is None else f"±{marg:g} m",sm),P(row["relacion_geometrica"],sm)])
        tab = Table(rows, colWidths=[162,77,72,172], repeatRows=1)
        tab.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#e2eef2")),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f5f8fa")]),
            ("VALIGN",(0,0),(-1,-1),"TOP"),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
        items.extend([tab,Spacer(1,9),P(report["metodo"],sm),
            P("Margen declarado: suma de las incertidumbres de ambos puntos y del margen del modelo. No es una certificación. Sin margen o si el intervalo toca el límite: ABSTAIN. El redondeo solo se usa al presentar el cálculo.",sm)])
    items.append(P("Qué debe precisar el tribunal",h))
    for n,fld in enumerate(MISSING_FIELDS,1):
        items.append(P(f"{n}. {fld}",p))
    items.extend([P("Un cálculo punto a punto no equivale a una distancia por calle, no verifica un recorrido y no sustituye una resolución o aclaración oficial.",sm),
                  P("SHA-256 de la entrada: "+report["entrada_sha256"],sm),
                  P("SHA-256 del script: "+report["script_sha256"],sm)])
    pdf.build(items)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--pdf", required=True, type=Path)
    parser.add_argument("--json", required=True, type=Path, dest="out")
    args = parser.parse_args()
    try:
        if len({x.resolve() for x in (args.entrada,args.pdf,args.out)}) != 3:
            raise ValueError("la entrada y las dos salidas deben ser archivos distintos")
        data = args.entrada.read_bytes()
        if len(data)>256_000:
            raise ValueError("entrada demasiado grande")
        cfg = json.loads(data, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f"número inválido: {x}")))
        report = evaluate(cfg)
        report.update(entrada_sha256=hashlib.sha256(data).hexdigest(),
                      script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
        render(report,args.pdf)
        args.out.write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2)+"\n",encoding="utf-8")
    except (ValueError, TypeError, OverflowError, AttributeError, OSError, ImportError) as e:
        parser.error(str(e))

if __name__ == "__main__":
    main()
