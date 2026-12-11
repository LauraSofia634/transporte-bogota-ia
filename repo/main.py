"""Tubería completa: recolección -> análisis -> propuestas -> resultados (JSON)."""
import argparse
import json

import analyzer
import collector
import optimizer


def run(posts, use_spacy=True, out="outputs/resultados.json"):
    nlp = analyzer.load_nlp() if use_spacy else None
    records = analyzer.analyze_records(posts, nlp)
    issues = analyzer.analyze_data(posts, nlp)
    summary = analyzer.summarize(records)
    ranking = optimizer.rank_locations(issues, summary["negativas"])
    props = optimizer.propose_by_priority(issues, summary)
    peaks = optimizer.peak_hours(summary["horas"])
    result = {"publicaciones": len(posts), "spacy": nlp is not None, "menciones_por_lugar": issues,
              "resumen": summary, "ranking": ranking, "propuestas": props, "horas_pico": peaks}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", metavar="CSV", help="analizar un CSV en lugar de recolectar")
    ap.add_argument("--query", default=collector.QUERY_DEFAULT)
    ap.add_argument("--max-posts", type=int, default=100)
    ap.add_argument("--no-spacy", action="store_true")
    a = ap.parse_args()
    if a.offline:
        posts = collector.load_csv(a.offline)
    else:
        driver = collector.setup_selenium()
        try:
            posts = collector.collect_data(driver, collector.build_search_url(a.query), a.max_posts)
        finally:
            driver.quit()
        collector.save_csv(posts, "data/recoleccion.csv")
    res = run(posts, use_spacy=not a.no_spacy)
    print(f"Publicaciones analizadas: {res['publicaciones']} | spaCy: {res['spacy']}")
    print("Horas pico de quejas:", res["horas_pico"])
    for p in res["propuestas"]:
        print(f"- [{p['ipp']}] {p['accion']}  ({p['problema_dominante']})")
