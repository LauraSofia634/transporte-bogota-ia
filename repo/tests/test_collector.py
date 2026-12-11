import os

import pytest
from hypothesis import given, strategies as st

import collector


@given(st.text())
def test_clean_text_sin_saltos_ni_espacios_dobles(t):
    out = collector.clean_text(t)
    assert "\n" not in out and "  " not in out and out == out.strip()


@given(st.lists(st.text()))
def test_deduplicate_no_repite_ni_agrega(posts):
    out = collector.deduplicate(posts)
    keys = [p.lower() for p in out]
    assert len(keys) == len(set(keys))
    assert len(out) <= len(posts)


@given(st.text(min_size=1))
def test_build_search_url_codifica_consulta(q):
    url = collector.build_search_url(q)
    assert url.startswith("https://twitter.com/search?q=")
    assert " " not in url


def test_csv_ida_y_vuelta(tmp_path):
    f = tmp_path / "d.csv"
    collector.save_csv(["Hola Bogotá", "Bus lleno en Usme"], str(f))
    assert collector.load_csv(str(f)) == ["Hola Bogotá", "Bus lleno en Usme"]


@pytest.mark.live
@pytest.mark.skipif(os.getenv("RUN_LIVE") != "1", reason="requiere Chrome y red (RUN_LIVE=1)")
def test_collect_data_en_vivo():
    driver = collector.setup_selenium()
    try:
        data = collector.collect_data(driver, collector.build_search_url(), max_posts=10)
    finally:
        driver.quit()
    assert len(data) > 0
