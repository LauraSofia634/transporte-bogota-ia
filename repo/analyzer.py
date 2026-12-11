"""Módulo de análisis de lenguaje natural.

Usa spaCy (es_core_news_sm) cuando está disponible para reconocer entidades LOC y,
en todos los casos, un diccionario (gazetteer) de sitios del sistema de transporte,
un léxico de categorías de problema y un léxico simple de sentimiento.
"""
import re
import unicodedata
from collections import Counter

# Nombre canónico -> variantes (ya normalizadas: minúsculas y sin tildes)
GAZETTEER = {
    "Portal Américo": ["portal americo", "americo"],
    "Portal Sur": ["portal sur"],
    "Portal Norte": ["portal norte"],
    "Portal Suba": ["portal suba"],
    "Portal 80": ["portal 80", "portal de la 80"],
    "Usme": ["usme", "portal usme"],
    "Kennedy": ["kennedy"],
    "Bosa": ["bosa"],
    "Suba": ["suba"],
    "Engativá": ["engativa"],
    "Ciudad Bolívar": ["ciudad bolivar"],
    "Avenida Caracas": ["avenida caracas", "av caracas", "la caracas"],
    "Calle 80": ["calle 80", "la 80"],
    "Autopista Norte": ["autopista norte"],
    "Fontibón": ["fontibon"],
    "Soacha": ["soacha"],
}

PROBLEMAS = {
    "Demora / tiempo de espera": ["demora", "demorando", "esperando", "tarda", "tardando",
                                  "lento", "retraso", "minutos"],
    "Aglomeración / buses llenos": ["lleno", "llenos", "aglomeracion", "apretado",
                                    "imposible subir", "colapsado"],
    "Frecuencia insuficiente": ["sin frecuencia", "no pasa", "no pasan", "pocas rutas",
                                "falta de buses", "escasez"],
    "Inseguridad": ["robo", "robos", "atraco", "hurto", "celulares", "acoso"],
    "Desvíos / bloqueos": ["desvio", "bloqueo", "bloqueos", "manifestacion", "cierre"],
    "Fallas operativas": ["falla", "fallas", "recaudo", "varado", "averia", "puertas"],
}

NEGATIVAS = {"demora", "demorando", "lleno", "llenos", "robo", "robos", "falla", "fallas",
             "bloqueo", "imposible", "otra vez", "cuidado", "filas", "sin frecuencia",
             "no pasa", "colapsado", "tarda", "esperando", "desvio"}
POSITIVAS = {"buen servicio", "puntual", "excelente", "rapido", "fluido", "bien"}

_HORA = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)", re.I)


def normalize(text: str) -> str:
    """Minúsculas, sin tildes y con espacios normalizados."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text.lower()).strip()


def load_nlp():
    """Carga spaCy si está instalado; devuelve None si no (modo diccionario)."""
    try:
        import spacy
        return spacy.load("es_core_news_sm")
    except Exception:
        return None


def extract_locations(text: str, nlp=None):
    norm = normalize(text)
    found = []
    for canon, variants in GAZETTEER.items():
        if any(re.search(rf"\b{re.escape(v)}\b", norm) for v in variants):
            found.append(canon)
    if nlp is not None:
        for ent in nlp(text or "").ents:
            if ent.label_ == "LOC" and ent.text.strip() and ent.text not in found \
                    and normalize(ent.text) not in {normalize(c) for c in found}:
                found.append(ent.text.strip())
    return found


def classify_problems(text: str):
    norm = normalize(text)
    return [cat for cat, kws in PROBLEMAS.items() if any(k in norm for k in kws)]


def sentiment(text: str) -> int:
    """Puntaje simple: (#términos positivos) - (#términos negativos)."""
    norm = normalize(text)
    pos = sum(1 for w in POSITIVAS if w in norm)
    neg = sum(1 for w in NEGATIVAS if w in norm)
    return pos - neg


def extract_hour(text: str):
    """Devuelve la hora (0-23) mencionada en el texto o None."""
    m = _HORA.search(text or "")
    if not m:
        return None
    h, ampm = int(m.group(1)), m.group(3).lower().replace(".", "")
    if not 1 <= h <= 12:
        return None
    if ampm == "pm" and h != 12:
        h += 12
    if ampm == "am" and h == 12:
        h = 0
    return h


def analyze_records(data, nlp=None):
    """Analiza cada publicación y devuelve una lista de registros."""
    out = []
    for text in data:
        out.append({
            "texto": text,
            "lugares": extract_locations(text, nlp),
            "problemas": classify_problems(text),
            "sentimiento": sentiment(text),
            "hora": extract_hour(text),
        })
    return out


def analyze_data(data, nlp=None):
    """Compatible con el anexo: conteo de menciones por lugar."""
    issues = Counter()
    for rec in analyze_records(data, nlp):
        issues.update(rec["lugares"])
    return dict(issues)


def summarize(records):
    """Agregados para el informe: problemas, horas y matriz lugar x problema."""
    prob, horas, matriz, neg = Counter(), Counter(), {}, Counter()
    for r in records:
        prob.update(r["problemas"])
        if r["hora"] is not None and r["sentimiento"] < 0:
            horas[r["hora"]] += 1
        for lug in r["lugares"]:
            if r["sentimiento"] < 0:
                neg[lug] += 1
            matriz.setdefault(lug, Counter()).update(r["problemas"])
    return {"problemas": dict(prob), "horas": dict(horas),
            "matriz": {k: dict(v) for k, v in matriz.items()}, "negativas": dict(neg)}
