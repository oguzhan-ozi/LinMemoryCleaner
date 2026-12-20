"""Every language must have the same keys and the same {n} placeholders as English. Run: python3 tests/test_i18n.py"""
import re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import i18n

assert set(i18n.STR) == set(i18n.LANGS)
en = i18n.STR["en"]
ph = lambda s: sorted(re.findall(r"\{\d\}", s))
for code, d in i18n.STR.items():
    assert d.keys() == en.keys(), (code, d.keys() ^ en.keys())
    for k, v in d.items():
        assert ph(v) == ph(en[k]), (code, k)
assert i18n.resolve("fr") == "fr" and i18n.resolve("auto") in i18n.LANGS
print("i18n ok:", len(i18n.STR), "languages,", len(en), "keys")
