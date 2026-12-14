# SPDX-License-Identifier: AGPL-3.0-or-later
import importlib.util
import json
import pathlib

import pytest

QUI = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("gen", QUI / "files" / "eduwisp-proxy-gen.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)


def test_valida_normalizza_porta_e_domini():
    siti = gen.valida([{"name": "scuola", "domains": ["Scuola.eduwisp.org.", "demo.eduwisp.org"],
                        "address": "10.27.22.20"}])
    assert siti[0]["port"] == 8443
    assert siti[0]["domains"] == ["scuola.eduwisp.org", "demo.eduwisp.org"]


def test_stream_mappa_e_upstream():
    siti = gen.valida([{"name": "famiglia", "domains": ["family.eduwisp.org"],
                        "address": "10.27.22.21", "port": 9443}])
    s = gen.stream(siti)
    assert "family.eduwisp.org famiglia;" in s
    assert "server 10.27.22.21:9443;" in s
    assert 'default "";' in s


def test_http_elenca_i_domini():
    siti = gen.valida([{"name": "s", "domains": ["a.eduwisp.org", "b.eduwisp.org"], "address": "h"}])
    assert "server_name a.eduwisp.org b.eduwisp.org;" in gen.http(siti)


@pytest.mark.parametrize("siti", [
    [{"name": "Scuola", "domains": ["a.eduwisp.org"], "address": "h"}],              # nome non valido
    [{"name": "a", "domains": [], "address": "h"}],                                 # senza domini
    [{"name": "a", "domains": ["x.eduwisp.org"], "address": "h", "port": 70000}],   # porta fuori intervallo
    [{"name": "a", "domains": ["dom senza punto"], "address": "h"}],                # dominio non valido
    [{"name": "a", "domains": ["x.eduwisp.org"], "address": "h"},
     {"name": "b", "domains": ["x.eduwisp.org"], "address": "h2"}],                 # dominio ripetuto
    [{"name": "a", "domains": ["x.eduwisp.org"], "address": "h"},
     {"name": "a", "domains": ["y.eduwisp.org"], "address": "h2"}],                 # nome ripetuto
    "non è una lista",
])
def test_valida_rifiuta_malformati(siti):
    with pytest.raises(ValueError):
        gen.valida(siti)


def test_generazione_completa(tmp_path):
    (tmp_path / "sites.json").write_text(json.dumps(
        [{"name": "scuola", "domains": ["scuola.eduwisp.org"], "address": "10.0.0.1"}]))
    import sys
    argv = sys.argv
    sys.argv = ["gen", str(tmp_path / "sites.json"), str(tmp_path / "out")]
    try:
        assert gen.main() == 0
    finally:
        sys.argv = argv
    assert (tmp_path / "out" / "stream-sites.conf").exists()
    assert (tmp_path / "out" / "http-sites.conf").exists()
