import txlib


def test_package_can_be_imported() -> None:
    assert txlib.__file__ is not None
