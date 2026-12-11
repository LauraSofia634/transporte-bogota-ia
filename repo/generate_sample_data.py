"""Genera un conjunto de publicaciones SINTÉTICAS (semilla fija) para pruebas sin conexión.

No son datos reales de usuarios: sirven para ejecutar y validar la tubería completa.
"""
import csv
import random

LUGARES = {"Portal Américo": 14, "Usme": 11, "Calle 80": 11, "Avenida Caracas": 12,
           "Portal Sur": 9, "Bosa": 8, "Kennedy": 6, "Suba": 6, "Portal Norte": 6,
           "Engativá": 4, "Ciudad Bolívar": 5, "Autopista Norte": 3, "Fontibón": 2, "Soacha": 3}
SESGO = {  # problema preferido por lugar (patrón sintético)
    "Portal Américo": "demora", "Usme": "frecuencia", "Calle 80": "lleno",
    "Avenida Caracas": "lleno", "Portal Sur": "demora", "Bosa": "frecuencia",
    "Kennedy": "robo", "Suba": "desvio", "Portal Norte": "lleno"}
SERVICIOS = ["TransMilenio", "SITP", "el alimentador", "la ruta zonal"]
PLANTILLAS = {
    "demora": ["{s} está demorando muchísimo en {l}, llevo 40 minutos esperando a las {h} {a}",
               "Otra vez retraso en {l}, {s} tarda más de media hora a las {h} {a}"],
    "lleno": ["Buses llenos en {l}, imposible subir a las {h} {a} #{s}",
              "Aglomeración total en {l} con {s}, a las {h} {a} no cabe nadie"],
    "frecuencia": ["Sin frecuencia de {s} en {l} después de las {h} {a}",
                   "{s} no pasa por {l}, falta de buses desde las {h} {a}"],
    "robo": ["Cuidado con los robos de celulares en {l} dentro de {s}, a las {h} {a}",
             "Otro atraco en {l}, {s} sin vigilancia a las {h} {a}"],
    "desvio": ["Desvío por bloqueo en {l}, {s} no pasa a las {h} {a}",
               "Cierre y manifestación en {l}, {s} con desvío desde las {h} {a}"],
    "falla": ["Falla en el recaudo de {s} en {l}, filas enormes a las {h} {a}",
              "Bus varado en {l}, {s} con fallas desde las {h} {a}"],
    "positivo": ["Buen servicio hoy en {l}, {s} puntual a las {h} {a}",
                 "{s} fluido en {l}, excelente viaje a las {h} {a}"],
}
HORAS_PICO = [6, 7, 8, 17, 18, 19]


def hora(rng):
    if rng.random() < 0.7:
        h = rng.choice(HORAS_PICO)
    else:
        h = rng.choice([5, 9, 10, 11, 12, 13, 14, 15, 16, 20, 21])
    return (h if h <= 12 else h - 12), ("am" if h < 12 else "pm")


def generar(n=600, seed=42):
    rng = random.Random(seed)
    lugares, pesos = list(LUGARES), list(LUGARES.values())
    filas = []
    for i in range(1, n + 1):
        l = rng.choices(lugares, pesos)[0]
        r = rng.random()
        if r < 0.10:
            tipo = "positivo"
        elif r < 0.55 and l in SESGO:
            tipo = SESGO[l]
        else:
            tipo = rng.choice(["demora", "lleno", "frecuencia", "robo", "desvio", "falla"])
        h, a = hora(rng)
        t = rng.choice(PLANTILLAS[tipo]).format(s=rng.choice(SERVICIOS), l=l, h=h, a=a)
        filas.append((i, "2026-11-%02d" % rng.randint(1, 30), "sintetico", t))
    return filas


if __name__ == "__main__":
    with open("data/muestra_sintetica.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "fecha_recoleccion", "fuente", "texto"])
        w.writerows(generar())
    print("Archivo generado: data/muestra_sintetica.csv (600 publicaciones sintéticas)")
