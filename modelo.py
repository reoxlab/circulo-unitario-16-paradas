"""Modelo «circulo-unitario-16-paradas» de Reox Lab.

Las 16 paradas especiales del círculo unitario: los ángulos de
0, 30, 45 y 60 grados en cada cuadrante más los ejes. En cada
parada el punto es (cos x, sen x), con x²+y²=1. Solo hay 9 valores
distintos entre todas las coordenadas, y cada uno se asigna a un
nivel de una escala pentatónica de 9 notas: la melodía del seno
y la del coseno salen de la geometría, sin muestras de audio.
"""
import math

# Ángulos de las paradas, en grados, en sentido antihorario.
ANGULOS = [0, 30, 45, 60, 90, 120, 135, 150,
           180, 210, 225, 240, 270, 300, 315, 330]

# Nombre en radianes de cada parada (texto seguro para Montserrat).
RADIANES = ["0", "pi/6", "pi/4", "pi/3", "pi/2", "2pi/3",
            "3pi/4", "5pi/6", "pi", "7pi/6", "5pi/4", "4pi/3",
            "3pi/2", "5pi/3", "7pi/4", "11pi/6"]

# Los 9 valores exactos que aparecen, de menor a mayor.
VALORES = [-1.0, -math.sqrt(3) / 2, -math.sqrt(2) / 2, -0.5, 0.0,
           0.5, math.sqrt(2) / 2, math.sqrt(3) / 2, 1.0]

# Nombre exacto de cada valor, en el mismo orden que VALORES.
NOMBRES = ["-1", "-raiz(3)/2", "-raiz(2)/2", "-1/2", "0",
           "1/2", "raiz(2)/2", "raiz(3)/2", "1"]

# Semitonos de la escala pentatónica mayor extendida a 9 notas.
SEMITONOS = [0, 2, 4, 7, 9, 12, 14, 16, 19]


def nivel_de(valor):
    """Nivel pentatónico 0..8 de una coordenada de parada.

    Parámetro: valor (cos o sen de una parada). Devuelve el índice
    del valor exacto más cercano en VALORES; cada valor distinto
    tiene su propio nivel, sin colapsar raiz(2)/2 con raiz(3)/2.
    """
    return min(range(9), key=lambda i: abs(VALORES[i] - valor))


def nombre_de(valor):
    """Nombre exacto de una coordenada. Parámetro: valor.
    Devuelve texto como «raiz(3)/2» o «-1/2»."""
    return NOMBRES[nivel_de(valor)]


def paradas():
    """Las 16 paradas con ángulo, coordenadas y niveles.

    Sin parámetros. Devuelve lista de dicts con grados, radianes
    (texto), cos, sen, nombres exactos y niveles de nota.
    """
    salida = []
    for grados, radianes in zip(ANGULOS, RADIANES):
        x = math.radians(grados)
        coseno, seno = math.cos(x), math.sin(x)
        salida.append({
            "grados": grados, "radianes": radianes,
            "cos": coseno, "sen": seno,
            "cos_nombre": nombre_de(coseno),
            "sen_nombre": nombre_de(seno),
            "nivel_cos": nivel_de(coseno),
            "nivel_sen": nivel_de(seno),
        })
    return salida


def frecuencia(nivel, base):
    """Frecuencia de un nivel pentatónico sobre una base en Hz.

    Parámetros: nivel 0..8 y frecuencia base. Devuelve Hz con
    temperamento igual: base * 2^(semitonos/12).
    """
    return base * 2 ** (SEMITONOS[nivel] / 12)


def punto_en(grados):
    """Punto continuo del círculo en un ángulo cualquiera.

    Parámetro: grados (puede pasar de 360). Devuelve (cos, sen)
    con cos²+sen²=1; es lo que se copia a las curvas en tiempo
    real mientras el punto gira sin detenerse.
    """
    x = math.radians(grados)
    return math.cos(x), math.sin(x)


def resumen():
    """Cifras medidas del modelo para pantalla y textos.

    Sin parámetros. Devuelve dict: número de paradas, error
    máximo de x²+y²-1, valores distintos, niveles usados por
    seno y coseno, y parada de seno máximo.
    """
    lista = paradas()
    error = max(abs(p["cos"] ** 2 + p["sen"] ** 2 - 1) for p in lista)
    distintos = {round(v, 10) for p in lista for v in (p["cos"], p["sen"])}
    return {
        "paradas": len(lista),
        "error_max": error,
        "valores_distintos": len(distintos),
        "niveles_sen": [p["nivel_sen"] for p in lista],
        "niveles_cos": [p["nivel_cos"] for p in lista],
        "sen_max_grados": max(lista, key=lambda p: p["sen"])["grados"],
        "cos_max_grados": max(lista, key=lambda p: p["cos"])["grados"],
    }


if __name__ == "__main__":
    for clave, valor in resumen().items():
        print(clave, valor)
