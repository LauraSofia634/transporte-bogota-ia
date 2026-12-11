from hypothesis import given, strategies as st

import optimizer


@given(st.dictionaries(st.text(), st.integers()))
def test_propose_optimizations_devuelve_lista(issues):
    assert isinstance(optimizer.propose_optimizations(issues), list)


@given(st.dictionaries(st.text(), st.integers(0, 1000)), st.integers(0, 50))
def test_solo_lugares_sobre_el_umbral(issues, umbral):
    props = optimizer.propose_optimizations(issues, umbral)
    assert len(props) == sum(1 for c in issues.values() if c > umbral)


@given(st.integers(1, 10_000), st.integers(0, 10_000))
def test_ipp_acotado(m, n):
    n = min(n, m)
    assert m <= optimizer.priority_index(m, n) <= 2 * m


def test_ipp_sin_menciones():
    assert optimizer.priority_index(0, 0) == 0.0
