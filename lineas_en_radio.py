#!/usr/bin/env python3
"""
Lineas de colectivo cuya traza entra en un radio.

Solo biblioteca estandar. Sin red: las fuentes se pasan como archivos locales
ya descargados, y su SHA-256 y su fecha de vigencia quedan dentro del informe.

Que hace: para un punto y un radio, informa que lineas de colectivo tienen
traza dentro del circulo, a que distancia minima pasan y cuantos metros de
recorrido quedan adentro por viaje (por linea, ramal y sentido).

Que NO hace, y lo dice en la salida:
  - No interpreta ninguna orden judicial ni autoriza recorridos.
  - No afirma que una persona haya viajado en ninguna de estas lineas.
  - No convierte metros en segundos: eso exige una velocidad comercial que es
    un supuesto, no un dato. Se informa el tramo en metros.
  - No cubre lo que no este en las fuentes declaradas. La cobertura faltante
    se enumera en el informe en vez de quedar implicita.

Metodo: plano local metrico centrado en el punto (equirectangular), esfera de
radio 6371008.8 m, coordenadas WGS84 -- la misma esfera que usa perimetro.py.
A la escala de un radio urbano el error de proyeccion es inferior al metro, y
las distancias se redondean a metros enteros. El informe no contiene floats:
un float no tiene forma canonica estable entre plataformas y rompe el sellado.

Uso:
    python3 lineas_en_radio.py --lat -34.603700 --lon -58.381600 --radio 500 \\
        --fuente CABA:recorrido-colectivos.geojson:2026-12-17 \\
        --fuente Nacional:lineasbusrmbajurisdiccionnacional.geojson:2022-06-15

Salida: JSON canonico por stdout, y su SHA-256 por stderr.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

EARTH_RADIUS_M = 6371008.8
RAD = math.pi / 180
METHOD = ("Plano local equirectangular centrado en el punto; esfera de radio "
          "6371008.8 m; coordenadas WGS84; distancias redondeadas a metros enteros.")

# Nombres de campo segun la fuente. Las fuentes oficiales no comparten esquema.
LINE_KEYS = ("LINEA", "linea")
BRANCH_KEYS = ("RAMAL", "recorrido", "ramal")
WAY_KEYS = ("SENTIDO", "sentido")


def _first(props: dict, keys: tuple[str, ...]) -> str:
    for k in keys:
        if props.get(k) not in (None, ""):
            return str(props[k])
    return ""


def _line_id(raw: str) -> str:
    """'012' y '12' son la misma linea. 'EBUS' no es numero y se deja igual."""
    stripped = raw.lstrip("0")
    return stripped if stripped else raw


def _segments(geometry: dict) -> list[list[list[float]]]:
    kind = geometry.get("type")
    if kind == "MultiLineString":
        return geometry["coordinates"]
    if kind == "LineString":
        return [geometry["coordinates"]]
    return []


def _clip(p, q, radius):
    """Largo del segmento p-q dentro del circulo, y su distancia minima al centro."""
    (x1, y1), (x2, y2) = p, q
    dx, dy = x2 - x1, y2 - y1
    a = dx * dx + dy * dy
    if a == 0:
        return 0.0, math.hypot(x1, y1)
    t = max(0.0, min(1.0, -(x1 * dx + y1 * dy) / a))
    closest = math.hypot(x1 + t * dx, y1 + t * dy)
    b = 2 * (x1 * dx + y1 * dy)
    c = x1 * x1 + y1 * y1 - radius * radius
    disc = b * b - 4 * a * c
    if disc <= 0:
        return 0.0, closest
    root = math.sqrt(disc)
    t0 = max(0.0, (-b - root) / (2 * a))
    t1 = min(1.0, (-b + root) / (2 * a))
    return max(0.0, t1 - t0) * math.sqrt(a), closest


def analyse(lat0, lon0, radius_m, sources):
    scale = math.cos(lat0 * RAD)
    def project(lon, lat):
        return ((lon - lon0) * RAD * EARTH_RADIUS_M * scale,
                (lat - lat0) * RAD * EARTH_RADIUS_M)

    source_records, routes = [], []
    for name, path, vintage in sources:
        data = Path(path).read_bytes()
        payload = json.loads(data)
        features = payload.get("features") or []
        source_records.append({
            "nombre": name,
            "archivo": Path(path).name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "vigencia_declarada": vintage,
            "trazas": len(features),
        })
        for feature in features:
            props = feature.get("properties") or {}
            inside, closest = 0.0, float("inf")
            for part in _segments(feature.get("geometry") or {}):
                points = [project(c[0], c[1]) for c in part if len(c) >= 2]
                for i in range(len(points) - 1):
                    seg_in, seg_min = _clip(points[i], points[i + 1], radius_m)
                    inside += seg_in
                    closest = min(closest, seg_min)
            if closest <= radius_m:
                routes.append({
                    "fuente": name,
                    "linea": _line_id(_first(props, LINE_KEYS)),
                    "ramal": _first(props, BRANCH_KEYS),
                    "sentido": _first(props, WAY_KEYS),
                    "distancia_minima_m": int(round(closest)),
                    "tramo_interior_m": int(round(inside)),
                })

    by_line: dict[str, dict] = {}
    for r in routes:
        entry = by_line.setdefault(r["linea"], {
            "linea": r["linea"], "fuentes": set(), "recorridos": 0,
            "distancia_minima_m": r["distancia_minima_m"],
            "tramo_interior_min_m": r["tramo_interior_m"],
            "tramo_interior_max_m": r["tramo_interior_m"],
        })
        entry["fuentes"].add(r["fuente"])
        entry["recorridos"] += 1
        entry["distancia_minima_m"] = min(entry["distancia_minima_m"], r["distancia_minima_m"])
        entry["tramo_interior_min_m"] = min(entry["tramo_interior_min_m"], r["tramo_interior_m"])
        entry["tramo_interior_max_m"] = max(entry["tramo_interior_max_m"], r["tramo_interior_m"])

    lines = []
    for entry in by_line.values():
        entry["fuentes"] = sorted(entry["fuentes"])
        lines.append(entry)
    lines.sort(key=lambda e: (e["distancia_minima_m"],
                              int(e["linea"]) if e["linea"].isdigit() else 10 ** 6))

    estado = "OK" if lines else "ABSTAIN"
    return {
        "herramienta": "lineas_en_radio",
        "version": 1,
        "estado": estado,
        "punto_wgs84": {"lat": f"{lat0:.6f}", "lon": f"{lon0:.6f}"},
        "radio_m": int(radius_m),
        "metodo": METHOD,
        "fuentes": source_records,
        "lineas_distintas": len(lines),
        "lineas": lines,
        "recorridos": sorted(routes, key=lambda r: (r["linea"], r["ramal"], r["sentido"])),
        "limitaciones": [
            "El informe describe geometria de recorridos declarada por las fuentes "
            "oficiales citadas; no describe la conducta de ninguna persona.",
            "Una linea ausente de las fuentes no figura aca aunque exista en la calle: "
            "la cobertura es la de los archivos listados en 'fuentes', con su fecha.",
            "El tramo interior se informa en metros. Convertirlo a tiempo exige una "
            "velocidad comercial, que es un supuesto y no se incluye en este informe.",
            "No se usa ninguna ubicacion de dispositivo ni EXIF: solo geometria de "
            "recorridos y el punto indicado.",
            "ABSTAIN si ninguna traza entra en el radio: la ausencia en estas fuentes "
            "no prueba que no pase ninguna linea.",
        ],
    }


def canonical_bytes(obj) -> bytes:
    def check(o, path):
        if isinstance(o, float):
            raise TypeError(f"{path}: float prohibido en la salida sellada")
        if isinstance(o, dict):
            for k, v in o.items():
                check(v, f"{path}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                check(v, f"{path}[{i}]")
    check(obj, "$")
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--radio", type=float, default=500.0)
    ap.add_argument("--fuente", action="append", required=True,
                    metavar="NOMBRE:ARCHIVO:VIGENCIA",
                    help="Repetible. Ej: Nacional:lineas.geojson:2022-06-15")
    args = ap.parse_args(argv)

    sources = []
    for raw in args.fuente:
        name, _, rest = raw.partition(":")
        path, _, vintage = rest.rpartition(":")
        if not name or not path or not vintage:
            print(f"Fuente mal formada: {raw!r}. Use NOMBRE:ARCHIVO:VIGENCIA",
                  file=sys.stderr)
            return 2
        if not Path(path).is_file():
            print(f"No existe el archivo de fuente: {path}", file=sys.stderr)
            return 2
        sources.append((name, path, vintage))

    if not 1 <= args.radio <= 100000:
        print("El radio debe estar entre 1 y 100000 metros.", file=sys.stderr)
        return 2

    try:
        report = analyse(args.lat, args.lon, args.radio, sources)
        blob = canonical_bytes(report)
    except (OSError, ValueError, TypeError) as exc:
        print(f"No se pudo producir el informe: {exc}", file=sys.stderr)
        return 2

    sys.stdout.write(blob.decode("utf-8") + "\n")
    print(f"sha256={hashlib.sha256(blob).hexdigest()}", file=sys.stderr)
    print(f"estado={report['estado']} lineas_distintas={report['lineas_distintas']}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
