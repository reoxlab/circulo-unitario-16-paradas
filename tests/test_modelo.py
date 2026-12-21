"""Pruebas del círculo unitario en 16 paradas: valores exactos."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import modelo  # noqa: E402

RES = modelo.resumen()
LISTA = modelo.paradas()


def test_dieciseis_paradas_en_el_circulo():
    """16 paradas y x²+y²=1 en todas, error de máquina."""
    assert RES["paradas"] == 16
    assert RES["error_max"] < 1e-15


def test_valores_exactos_conocidos():
    """pi/6 da (raiz(3)/2, 1/2); pi/4 da (raiz(2)/2, raiz(2)/2)."""
    assert abs(LISTA[1]["cos"] - math.sqrt(3) / 2) < 1e-12
    assert abs(LISTA[1]["sen"] - 0.5) < 1e-12
    assert abs(LISTA[2]["cos"] - math.sqrt(2) / 2) < 1e-12
    assert LISTA[1]["cos_nombre"] == "raiz(3)/2"
    assert LISTA[2]["sen_nombre"] == "raiz(2)/2"


def test_solo_nueve_valores_distintos():
    """32 coordenadas, solo 9 valores: reflejos de tres triángulos."""
    assert RES["valores_distintos"] == 9


def test_niveles_sin_colapso():
    """raiz(2)/2 y raiz(3)/2 tienen niveles distintos (6 y 7)."""
    assert modelo.nivel_de(math.sqrt(2) / 2) == 6
    assert modelo.nivel_de(math.sqrt(3) / 2) == 7
    assert modelo.nivel_de(-1.0) == 0
    assert modelo.nivel_de(1.0) == 8
    assert modelo.nivel_de(0.0) == 4


def test_maximos_y_frecuencias():
    """Seno máximo a 90 grados, coseno a 0; octava en el nivel 5."""
    assert RES["sen_max_grados"] == 90
    assert RES["cos_max_grados"] == 0
    assert abs(modelo.frecuencia(5, 220.0) - 440.0) < 1e-9
    assert abs(modelo.frecuencia(0, 220.0) - 220.0) < 1e-9


def test_punto_continuo_sincronizado():
    """El punto continuo cumple la identidad y pasa por las paradas."""
    for grados in (0, 30, 45, 90, 200, 360, 720):
        coseno, seno = modelo.punto_en(grados)
        assert abs(coseno ** 2 + seno ** 2 - 1) < 1e-15
    coseno, seno = modelo.punto_en(30)
    assert abs(coseno - LISTA[1]["cos"]) < 1e-15
    assert abs(seno - LISTA[1]["sen"]) < 1e-15
