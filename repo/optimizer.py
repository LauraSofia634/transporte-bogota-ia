"""Generación de propuestas de optimización de rutas y horarios."""

ACCIONES = {
    "Demora / tiempo de espera": "Ajustar intervalos de paso y priorizar carriles en {lugar}",
    "Aglomeración / buses llenos": "Reforzar con buses adicionales (articulados/biarticulados) en {lugar}",
    "Frecuencia insuficiente": "Aumentar la frecuencia de buses en {lugar}",
    "Inseguridad": "Coordinar presencia policial y vigilancia en estaciones y paraderos de {lugar}",
    "Desvíos / bloqueos": "Publicar desvíos y rutas alternas en tiempo real para {lugar}",
    "Fallas operativas": "Programar mantenimiento preventivo de recaudo y flota en {lugar}",
}


def propose_optimizations(issues, threshold: int = 5):
    """Versión del anexo: una propuesta por lugar cuyo conteo supera el umbral."""
    return [f"Aumentar la frecuencia de buses en {loc}"
            for loc, count in issues.items() if count > threshold]


def priority_index(mentions: int, negative: int) -> float:
    """IPP = menciones × (1 + proporción de menciones negativas)."""
    if mentions <= 0:
        return 0.0
    return round(mentions * (1 + negative / mentions), 2)


def rank_locations(issues, negativas):
    rows = [(loc, n, negativas.get(loc, 0), priority_index(n, negativas.get(loc, 0)))
            for loc, n in issues.items()]
    return sorted(rows, key=lambda r: (-r[3], r[0]))


def propose_by_priority(issues, summary, top_n: int = 6, threshold: int = 5):
    """Propuestas priorizadas: acción según el problema dominante de cada lugar."""
    props = []
    for loc, n, neg, ipp in rank_locations(issues, summary["negativas"]):
        if n <= threshold or len(props) >= top_n:
            continue
        probs = summary["matriz"].get(loc, {})
        if not probs:
            continue
        dom = max(probs.items(), key=lambda kv: (kv[1], kv[0]))[0]
        props.append({"lugar": loc, "menciones": n, "negativas": neg, "ipp": ipp,
                      "problema_dominante": dom, "accion": ACCIONES[dom].format(lugar=loc)})
    return props


def peak_hours(horas, top_n: int = 3):
    """Horas con más quejas (hora, conteo), de mayor a menor."""
    return sorted(horas.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]
