import codecs
import locale
import warnings

from ..crypto.encoding import get_system_encoding


def test_get_system_encoding_no_deprecation_warning():
    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always", DeprecationWarning)
        encoding = get_system_encoding()

    assert not [w for w in recorded if issubclass(w.category, DeprecationWarning)]
    assert codecs.lookup(encoding)


def test_get_system_encoding_fallback_to_ascii(monkeypatch):
    if hasattr(locale, "getencoding"):
        monkeypatch.setattr(locale, "getencoding", lambda: "nonexistent-encoding")
    else:
        monkeypatch.setattr(
            locale,
            "getpreferredencoding",
            lambda do_setlocale=True: "nonexistent-encoding",
        )

    assert get_system_encoding() == "ascii"
