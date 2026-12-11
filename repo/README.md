# Optimización del transporte público en Bogotá con IA

Tubería: recolección (Selenium) -> análisis NLP (spaCy + léxicos) -> propuestas (índice IPP) -> pruebas (PyTest + Hypothesis).

## Uso
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python -m spacy download es_core_news_sm
    python generate_sample_data.py                       # 600 publicaciones SINTÉTICAS
    python main.py --offline data/muestra_sintetica.csv  # análisis sin conexión
    python main.py --max-posts 100                       # recolección real con Chrome
    pytest -v                                            # RUN_LIVE=1 activa la prueba con Chrome

Nota: respete los términos de uso de cada plataforma y la Ley 1581 de 2012.
