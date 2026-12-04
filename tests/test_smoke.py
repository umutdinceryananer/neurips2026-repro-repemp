"""Smoke test for the environment and the package."""


def test_imports():
    import numpy
    import repro_wu

    assert numpy.__version__
    assert repro_wu.__doc__
