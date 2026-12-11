from hypothesis import given, strategies as st

import analyzer


@given(st.lists(st.text()))
def test_analyze_data_devuelve_dict_de_enteros_positivos(data):
    issues = analyzer.analyze_data(data)
    assert isinstance(issues, dict)
    assert all(isinstance(v, int) and v > 0 for v in issues.values())


@given(st.text())
def test_normalize_es_idempotente(t):
    assert analyzer.normalize(analyzer.normalize(t)) == analyzer.normalize(t)


@given(st.text())
def test_extract_hour_en_rango(t):
    h = analyzer.extract_hour(t)
    assert h is None or 0 <= h <= 23


@given(st.lists(st.text(), max_size=20))
def test_registros_uno_por_publicacion(data):
    assert len(analyzer.analyze_records(data)) == len(data)


def test_ejemplos_concretos():
    t = "Otra vez retraso en Portal Américo, imposible subir a las 6:30 pm"
    assert "Portal Américo" in analyzer.extract_locations(t)
    assert analyzer.extract_hour(t) == 18
    assert "Demora / tiempo de espera" in analyzer.classify_problems(t)
    assert analyzer.sentiment(t) < 0
