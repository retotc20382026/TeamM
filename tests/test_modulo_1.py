import pytest

from app.modulos.modulo_1 import Trie, buscar_kmp, cargar, construir_lps, normalizar


@pytest.fixture
def trie():
    t = Trie()
    for nombre, frecuencia in [
        ("Zaragoza", 50),
        ("Zaragoza Norte", 80),
        ("Zarco", 10),
        ("Álvaro Obregón", 30),
        ("Alameda", 30),
    ]:
        t.insertar(nombre, frecuencia)
    return t


# ---------- Trie ----------

def test_autocompletar_ordena_por_frecuencia(trie):
    assert trie.autocompletar("Zar", 5) == ["Zaragoza Norte", "Zaragoza", "Zarco"]


def test_autocompletar_respeta_k(trie):
    assert trie.autocompletar("zar", 1) == ["Zaragoza Norte"]


def test_autocompletar_ignora_acentos_y_mayusculas(trie):
    assert trie.autocompletar("ALVA", 5) == ["Álvaro Obregón"]


def test_empate_en_frecuencia_se_ordena_alfabeticamente(trie):
    assert trie.autocompletar("a", 5) == ["Alameda", "Álvaro Obregón"]


def test_prefijo_inexistente(trie):
    assert trie.autocompletar("Xyz", 5) == []


@pytest.mark.parametrize("k", [0, 11, "3"])
def test_k_invalido(trie, k):
    with pytest.raises(ValueError):
        trie.autocompletar("Zar", k)


def test_prefijo_vacio(trie):
    with pytest.raises(ValueError):
        trie.autocompletar("", 5)


def test_normalizar():
    assert normalizar("  Ñuñoa Álvaro ") == "nunoa alvaro"


# ---------- KMP ----------

def test_lps():
    assert construir_lps("AABAAAB") == [0, 1, 0, 1, 2, 2, 3]


def test_patron_al_inicio_y_al_final():
    r = buscar_kmp("RRVARVVRRVAR", "RRVAR")
    assert r["primer_indice"] == 0
    assert r["indices"] == [0, 7]
    assert r["total"] == 2


def test_coincidencias_traslapadas():
    r = buscar_kmp("RRRR", "RR")
    assert r["indices"] == [0, 1, 2]
    assert r["total"] == 3


def test_patron_no_encontrado():
    r = buscar_kmp("VVVV", "B")
    assert r == {"primer_indice": -1, "total": 0, "indices": []}


def test_patron_vacio():
    with pytest.raises(ValueError):
        buscar_kmp("VVRR", "")


def test_solo_regresa_primeros_100_indices():
    r = buscar_kmp("V" * 500, "V")
    assert r["total"] == 500
    assert len(r["indices"]) == 100


def test_kmp_coincide_con_busqueda_ingenua():
    texto = "VVRRBVRRVARRVARBBVRRVAR" * 20
    patron = "RRVAR"
    esperado = [i for i in range(len(texto) - len(patron) + 1) if texto[i:i + len(patron)] == patron]
    r = buscar_kmp(texto, patron)
    assert r["total"] == len(esperado)
    assert r["indices"] == esperado[:100]


# ---------- Carga ----------

def test_cargar_lee_archivos(tmp_path):
    (tmp_path / "calles_nombres.csv").write_text(
        "nombre,frecuencia\nZaragoza,5\nZarco,2\n", encoding="utf-8"
    )
    (tmp_path / "traffic_logs.txt").write_text("VVR\nRB V\n", encoding="utf-8")

    datos = cargar(tmp_path)
    assert datos["log"] == "VVRRBV"
    assert datos["trie"].autocompletar("zar", 5) == ["Zaragoza", "Zarco"]
