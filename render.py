"""Render Reox Lab «circulo-unitario-16-paradas» (45,0 s, 1080×1920).

Esqueleto §2.3: gancho, referencia (primer cuadrante), cambio
(las 16 paradas), código breve, bucle, contraste (círculo y curvas
de seno y coseno al mismo tiempo, en tiempo real), veredicto
«sin memorizar» y tarjeta final. v1.1.0 combina las 16 paradas
exactas sonificadas con el barrido continuo sincronizado.
Logo v2, español, coma decimal. Audio propio sintetizado en
código: en cada parada suenan dos notas pentatónicas, una por
el seno (aguda) y otra por el coseno (grave); 9 valores exactos,
9 niveles. Sin muestras ni música ajena.
"""
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import modelo

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 45.0
CARBON = (19, 19, 21); VINO = (128, 0, 30); DORADO = (204, 167, 87)
BLANCO = (245, 242, 238); GRIS = (175, 170, 162); PANEL = (30, 28, 34)
CIAN = (110, 210, 220); ROSA = (240, 140, 170); VERDE = (130, 220, 160)
RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "circulo-unitario-16-paradas-9x16-v110.mp4"
PORTADA = RAIZ / "circulo-unitario-16-paradas-portada.png"
AUDIO = RAIZ / "sonificacion.wav"
PARADAS = modelo.paradas()
RES = modelo.resumen()
_cache = {}

# Guion de ángulos: (tiempo s, ángulo grados). El punto se detiene
# en las paradas y viaja entre ellas con suavizado cosenoidal.
GUION = [(0.0, 0), (3.0, 90),
         (3.6, 0), (5.0, 30), (6.4, 45), (7.8, 60), (9.4, 90),
         (10.2, 90), (10.9, 120), (11.6, 135), (12.3, 150),
         (13.0, 180), (13.7, 210), (14.4, 225), (15.1, 240),
         (15.8, 270), (16.5, 300), (17.2, 315), (17.9, 330),
         (18.6, 360), (20.0, 405), (24.0, 405),
         (27.0, 360), (36.0, 720), (42.0, 765), (45.0, 765)]

# Notas: (tiempo, índice de parada). Sincronizadas con el guion:
# primer cuadrante, vuelta completa y trazado de gráficas.
NOTAS = [(3.6, 0), (5.0, 1), (6.4, 2), (7.8, 3), (9.4, 4)]
NOTAS += [(10.2 + 0.7 * i, (4 + i) % 16) for i in range(13)]
NOTAS += [(27.0 + 9.0 * p["grados"] / 360.0, i)
          for i, p in enumerate(PARADAS)]
NOTAS += [(42.0, 4)]


def fuente(tam, peso="Bold"):
    """Montserrat del tamaño/peso pedidos, con caché.

    Parámetros: tam px y peso. Devuelve ImageFont reutilizable.
    """
    clave = (tam, peso)
    if clave not in _cache:
        ruta = Path.home() / ".fonts" / "Montserrat-Variable.ttf"
        if not ruta.exists():
            ruta = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        f = ImageFont.truetype(str(ruta), tam)
        try:
            f.set_variation_by_name(peso)
        except Exception:
            pass
        _cache[clave] = f
    return _cache[clave]


def coma(valor, decimales=2):
    """Formatea con coma decimal. Parámetros: valor y decimales.
    Devuelve texto, p. ej. «0,87» o «-0,50» con menos tipográfico."""
    return f"{valor:.{decimales}f}".replace(".", ",").replace("-", "−")


def texto(d, xy, cadena, tam, color=BLANCO, peso="Bold", ancla="ma"):
    """Escribe una línea con fuente de marca.

    Parámetros: dibujo, posición, cadena, tamaño, color, peso y
    ancla PIL. Sin retorno.
    """
    d.text(xy, cadena, font=fuente(tam, peso), anchor=ancla, fill=color)


def cargar_logo(tam=112):
    """Logo v2 circuito dorado recortado en círculo.

    Parámetros: lado px. Devuelve RGBA; sin archivo, nodo dorado.
    """
    ruta = RAIZ / "assets" / "logo-v2.png"
    salida = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    if ruta.exists():
        logo = Image.open(ruta).convert("RGB").resize((tam, tam))
        mascara = Image.new("L", (tam, tam), 0)
        ImageDraw.Draw(mascara).ellipse([2, 2, tam - 2, tam - 2], fill=255)
        salida.paste(logo, (0, 0), mascara)
        return salida
    ImageDraw.Draw(salida).ellipse([4, 4, tam - 4, tam - 4],
                                   outline=DORADO, width=8)
    return salida


LOGO = cargar_logo()


def fondo():
    """Fondo carbón con resplandor vino alto. Devuelve RGB 9:16."""
    img = Image.new("RGB", (ANCHO, ALTO), CARBON)
    d = ImageDraw.Draw(img, "RGBA")
    for r in range(640, 0, -40):
        alfa = int(48 * (1 - r / 640))
        d.ellipse([ANCHO / 2 - r, -r * 0.72, ANCHO / 2 + r, r * 0.72],
                  fill=VINO + (alfa,))
    return img


FONDO = fondo()


def cabecera(img, d):
    """Logo v2, REOX LAB y pastilla de herramienta.

    Parámetros: imagen y dibujo. Sin retorno.
    """
    img.paste(LOGO, (52, 40), LOGO)
    texto(d, (188, 62), "REOX LAB", 58, BLANCO, "ExtraBold", "la")
    texto(d, (190, 128), "Ciencia y tecnología sin humo", 30, GRIS,
          "SemiBold", "la")
    d.rounded_rectangle([52, 178, 560, 236], 29, fill=VINO)
    texto(d, (306, 192), "Simulado con Python / NumPy", 31, BLANCO,
          "SemiBold")


def fase_en(t):
    """Fase del esqueleto §2.3 en el instante t (segundos).

    Devuelve gancho/referencia/cambio/codigo/bucle/contraste/
    veredicto/tarjeta.
    """
    for limite, nombre in [(3, "gancho"), (10, "referencia"),
                           (20, "cambio"), (24, "codigo"),
                           (27, "bucle"), (36, "contraste"),
                           (42, "veredicto"), (45.1, "tarjeta")]:
        if t < limite:
            return nombre
    return "tarjeta"


def angulo_en(t):
    """Ángulo del punto en grados según el guion, con suavizado.

    Parámetro: t en segundos. Devuelve grados (puede pasar de
    360 en la segunda vuelta; el coseno y el seno no se enteran).
    """
    for (t0, a0), (t1, a1) in zip(GUION, GUION[1:]):
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            if t0 >= 27.0 and t1 <= 36.0:
                return a0 + (a1 - a0) * u  # giro continuo, sin pausa
            suave = 0.5 - 0.5 * math.cos(math.pi * u)
            return a0 + (a1 - a0) * suave
    return GUION[-1][1]


def parada_cercana(grados):
    """Parada más cercana a un ángulo. Parámetro: grados.
    Devuelve (índice, distancia en grados)."""
    g = grados % 360
    distancias = [min(abs(g - p["grados"]), 360 - abs(g - p["grados"]))
                  for p in PARADAS]
    i = int(np.argmin(distancias))
    return i, distancias[i]


def escena_circulo(d, t, mostrar_todas=True):
    """Panel grande: círculo, 16 paradas, punto y proyecciones.

    Parámetros: dibujo, t y si se marcan todas las paradas.
    Sin retorno. El ancho (coseno, cian) y el alto (seno, rosa)
    se dibujan como barras desde los ejes hasta el punto.
    """
    d.rounded_rectangle([44, 500, 1036, 1460], 36, fill=PANEL,
                        outline=(70, 62, 58), width=3)
    cx, cy, radio = 540, 980, 380
    d.line([cx - radio - 40, cy, cx + radio + 40, cy],
           fill=(95, 90, 88, 180), width=3)
    d.line([cx, cy - radio - 40, cx, cy + radio + 40],
           fill=(95, 90, 88, 180), width=3)
    d.ellipse([cx - radio, cy - radio, cx + radio, cy + radio],
              outline=BLANCO, width=6)
    grados = angulo_en(t)
    indice, distancia = parada_cercana(grados)
    for i, p in enumerate(PARADAS):
        if not mostrar_todas and p["grados"] > 90:
            continue
        x = cx + radio * p["cos"]; y = cy - radio * p["sen"]
        activa = i == indice and distancia < 6
        r = 20 if activa else 11
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=DORADO if activa else GRIS)
    a = math.radians(grados)
    px, py = cx + radio * math.cos(a), cy - radio * math.sin(a)
    d.line([cx, cy, px, py], fill=DORADO, width=7)
    d.line([px, cy, px, py], fill=ROSA, width=9)    # alto = seno
    d.line([cx, py, px, py], fill=CIAN, width=9)    # ancho = coseno
    d.ellipse([px - 24, py - 24, px + 24, py + 24], fill=BLANCO)
    d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=VINO)
    texto(d, (540, 1406), "ancho = coseno · alto = seno", 36, GRIS,
          "SemiBold")
    return indice, distancia


def escena_graficas(d, t):
    """Panel de contraste: seno y coseno trazados contra el ángulo.

    Parámetros: dibujo y t. Sin retorno. El trazado avanza con
    el ángulo del guion entre 27 y 36 s (una vuelta completa).
    """
    d.rounded_rectangle([44, 500, 1036, 1460], 36, fill=PANEL,
                        outline=(70, 62, 58), width=3)
    x0, x1, y0 = 130, 960, 980
    d.line([x0, y0, x1, y0], fill=(95, 90, 88, 180), width=3)
    avance = min(max((t - 27.0) / 9.0, 0.0), 1.0)
    for funcion, color in [(math.sin, ROSA), (math.cos, CIAN)]:
        puntos = []
        for k in range(181):
            g = 360.0 * k / 180
            if g > 360.0 * avance:
                break
            puntos.append((x0 + (x1 - x0) * g / 360.0,
                           y0 - 330 * funcion(math.radians(g))))
        if len(puntos) > 1:
            d.line(puntos, fill=color, width=8)
    for p in PARADAS:
        if p["grados"] <= 360.0 * avance:
            for valor, color in [(p["sen"], ROSA), (p["cos"], CIAN)]:
                x = x0 + (x1 - x0) * p["grados"] / 360.0
                y = y0 - 330 * valor
                d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=color)
    texto(d, (250, 590), "seno", 44, ROSA, "ExtraBold")
    texto(d, (250, 1350), "coseno", 44, CIAN, "ExtraBold")
    texto(d, (540, 1406), "cada parada, una nota por curva", 36, GRIS,
          "SemiBold")


def escena_sincronizada(d, t):
    """Círculo arriba y curvas abajo, copiadas en tiempo real.

    Parámetros: dibujo y t. Sin retorno. Entre 27 y 36 s el
    punto da una vuelta continua; su alto (rosa) y su ancho
    (cian) se copian al instante a las curvas de seno y coseno,
    con cursor vertical y puntos actuales del mismo color.
    """
    d.rounded_rectangle([44, 500, 1036, 1460], 36, fill=PANEL,
                        outline=(70, 62, 58), width=3)
    avance = min(max((t - 27.0) / 9.0, 0.0), 1.0)
    grados = 360.0 * avance
    coseno, seno = modelo.punto_en(grados)
    cx, cy, radio = 540, 792, 238
    d.line([cx - radio - 34, cy, cx + radio + 34, cy],
           fill=(95, 90, 88, 180), width=3)
    d.line([cx, cy - radio - 34, cx, cy + radio + 34],
           fill=(95, 90, 88, 180), width=3)
    d.ellipse([cx - radio, cy - radio, cx + radio, cy + radio],
              outline=BLANCO, width=6)
    for p in PARADAS:
        x = cx + radio * p["cos"]; y = cy - radio * p["sen"]
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=GRIS)
    px, py = cx + radio * coseno, cy - radio * seno
    d.line([cx, cy, px, py], fill=DORADO, width=7)
    d.line([px, cy, px, py], fill=ROSA, width=9)
    d.line([cx, py, px, py], fill=CIAN, width=9)
    d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=BLANCO)
    d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=VINO)
    x0, x1, y0, amp = 130, 960, 1252, 128
    d.line([x0, y0, x1, y0], fill=(95, 90, 88, 180), width=3)
    cursor = x0 + (x1 - x0) * avance
    for k in range(9):  # cursor vertical punteado
        yy = y0 - amp + k * 32
        d.line([cursor, yy, cursor, yy + 18],
               fill=(245, 242, 238, 140), width=4)
    for funcion, color, valor in [(math.sin, ROSA, seno),
                                  (math.cos, CIAN, coseno)]:
        puntos = [(x0 + (x1 - x0) * g / 360.0,
                   y0 - amp * funcion(math.radians(g)))
                  for g in range(0, int(grados) + 1, 2)]
        if len(puntos) > 1:
            d.line(puntos, fill=color, width=8)
        yv = y0 - amp * valor
        d.ellipse([cursor - 16, yv - 16, cursor + 16, yv + 16],
                  fill=BLANCO)
        d.ellipse([cursor - 10, yv - 10, cursor + 10, yv + 10],
                  fill=color)
    texto(d, (196, 1128), "seno", 38, ROSA, "ExtraBold")
    texto(d, (196, 1348), "coseno", 38, CIAN, "ExtraBold")
    texto(d, (540, 1418), "el alto y el ancho se copian al instante",
          34, GRIS, "SemiBold")


def codigo_breve(d):
    """Fragmento clave de código a mitad del vídeo.

    Parámetro: dibujo. Sin retorno. Cuatro líneas grandes.
    """
    d.rounded_rectangle([72, 1076, 1008, 1352], 24, fill=(16, 15, 20),
                        outline=DORADO, width=3)
    lineas = ["punto = (cos(x), sen(x))",
              "cos(pi/6), sen(pi/6)",
              "# raiz(3)/2 , 1/2",
              "9 valores -> 9 notas"]
    for i, linea in enumerate(lineas):
        texto(d, (108, 1108 + i * 58), linea, 38,
              VERDE if i >= 2 else BLANCO, "SemiBold", "la")


def tarjeta(d):
    """Tarjeta final de suscripción, solo al final.

    Parámetro: dibujo. Sin retorno.
    """
    d.rounded_rectangle([110, 640, 970, 1240], 44, fill=VINO,
                        outline=DORADO, width=5)
    texto(d, (540, 760), "REOX LAB", 92, BLANCO, "ExtraBold")
    texto(d, (540, 900), "Ciencia y tecnología", 56, BLANCO)
    texto(d, (540, 972), "sin humo", 56, DORADO)
    texto(d, (540, 1100), "@reoxlab", 64, BLANCO, "ExtraBold")
    texto(d, (540, 1330), "Suscríbete para la siguiente simulación",
          38, GRIS, "SemiBold")


def fotograma(t):
    """Compone el fotograma completo en el instante t.

    Parámetro: t en segundos. Devuelve imagen RGB 1080×1920.
    """
    img = FONDO.copy(); d = ImageDraw.Draw(img, "RGBA")
    cabecera(img, d)
    fase = fase_en(t)
    if fase == "gancho":
        texto(d, (540, 272), "No memorices:", 76, BLANCO, "ExtraBold")
        texto(d, (540, 358), "míralo girar", 76, DORADO, "ExtraBold")
        escena_circulo(d, t)
        texto(d, (540, 1520), "16 paradas, dos melodías:", 48, BLANCO)
        texto(d, (540, 1592), "sube el volumen", 48, CIAN)
    elif fase == "referencia":
        indice, _ = escena_circulo(d, t, mostrar_todas=False)
        p = PARADAS[indice] if PARADAS[indice]["grados"] <= 90 else PARADAS[4]
        texto(d, (540, 272), "Primer cuadrante", 70, BLANCO, "ExtraBold")
        texto(d, (540, 356), f"{p['grados']} grados = {p['radianes']}",
              56, DORADO, "ExtraBold")
        texto(d, (540, 1506),
              f"({p['cos_nombre']}, {p['sen_nombre']})", 60, DORADO,
              "ExtraBold")
        texto(d, (540, 1600), "medio triángulo, medio cuadrado", 42, CIAN)
    elif fase == "cambio":
        indice, distancia = escena_circulo(d, t)
        p = PARADAS[indice]
        texto(d, (540, 272), "Las 16 paradas", 72, BLANCO, "ExtraBold")
        texto(d, (540, 356), f"{p['grados']} grados", 56, DORADO,
              "ExtraBold")
        texto(d, (540, 1506),
              f"cos {coma(p['cos'])} · sen {coma(p['sen'])}", 60, DORADO,
              "ExtraBold")
        texto(d, (540, 1600), "x² + y² = 1 en cada parada", 44, CIAN)
    elif fase == "codigo":
        texto(d, (540, 272), "Así se midió", 72, BLANCO, "ExtraBold")
        escena_circulo(d, t)
        codigo_breve(d)
        texto(d, (540, 1520), "Código completo en el repo", 42, GRIS,
              "SemiBold")
    elif fase == "bucle":
        texto(d, (540, 272), "¿Y si el ancho", 74, BLANCO, "ExtraBold")
        texto(d, (540, 358), "y el alto dibujan?", 74, DORADO, "ExtraBold")
        escena_circulo(d, t)
        texto(d, (540, 1520), "Mira las dos curvas", 50, CIAN)
        texto(d, (540, 1592), "que vienen", 50, BLANCO)
    elif fase == "contraste":
        texto(d, (540, 272), "Círculo y curvas", 70, BLANCO, "ExtraBold")
        texto(d, (540, 356), "al mismo tiempo", 70, DORADO, "ExtraBold")
        escena_sincronizada(d, t)
        texto(d, (540, 1506), "seno máximo a 90 grados", 54, DORADO,
              "ExtraBold")
        texto(d, (540, 1600), "coseno máximo a 0 grados", 44, CIAN)
    elif fase == "veredicto":
        texto(d, (540, 272), "32 coordenadas,", 66, BLANCO, "ExtraBold")
        texto(d, (540, 356), "solo 9 valores", 66, DORADO, "ExtraBold")
        escena_circulo(d, t)
        texto(d, (540, 1506), "9 valores = 9 notas", 62, DORADO,
              "ExtraBold")
        texto(d, (540, 1600), "para el examen, sin memorizar", 44, CIAN)
    else:
        tarjeta(d)
    if fase != "tarjeta":
        texto(d, (540, 1788),
              "Sonificación propia sintetizada en código", 29, GRIS,
              "SemiBold")
    return img


def nota(frecuencia_hz, duracion, sr, timbre):
    """Una nota sintetizada con decaimiento, sin muestras.

    Parámetros: frecuencia Hz, duración s, muestreo y timbre
    («seno» vibráfono: fundamental + parcial agudo; «coseno»
    piano: armónicos decrecientes). Devuelve array float32.
    """
    t = np.arange(int(duracion * sr)) / sr
    envolvente = np.exp(-3.2 * t) * (1 - np.exp(-90 * t))
    if timbre == "seno":
        onda = (np.sin(2 * np.pi * frecuencia_hz * t)
                + 0.35 * np.sin(2 * np.pi * frecuencia_hz * 3.98 * t)
                * np.exp(-9 * t))
    else:
        onda = sum(np.sin(2 * np.pi * frecuencia_hz * k * t) / k ** 1.6
                   for k in (1, 2, 3, 4))
    return (onda * envolvente).astype(np.float32)


def generar_audio():
    """Sonificación completa de 45,0 s en WAV estéreo 48 kHz.

    Sin parámetros. Sin retorno; escribe AUDIO. En cada parada
    suena el seno en agudo (base 523,25 Hz) y el coseno en grave
    (base 261,63 Hz), nivel según el valor exacto. Normalizado
    a pico 0,76 para no saturar.
    """
    sr = 48000
    mezcla = np.zeros((int(DURACION * sr), 2), dtype=np.float32)
    for tiempo, indice in NOTAS:
        p = PARADAS[indice]
        for nivel, base, timbre, canal in [
                (p["nivel_sen"], 523.25, "seno", 0),
                (p["nivel_cos"], 261.63, "coseno", 1)]:
            onda = nota(modelo.frecuencia(nivel, base), 1.6, sr, timbre)
            inicio = int(tiempo * sr)
            fin = min(inicio + len(onda), len(mezcla))
            mezcla[inicio:fin, canal] += onda[:fin - inicio] * 0.5
            mezcla[inicio:fin, 1 - canal] += onda[:fin - inicio] * 0.22
    pico = np.max(np.abs(mezcla))
    mezcla *= 0.76 / pico  # pico -2,4 dB, ~-14 LUFS medido
    with wave.open(str(AUDIO), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())


def main():
    """Renderiza 45,0 s y la portada t=30 s con ffmpeg.

    Sin parámetros. Sin retorno; escribe MP4 y PNG junto al script.
    """
    generar_audio()
    total = int(DURACION * FPS)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-",
           "-i", str(AUDIO), "-t", "45.0", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "192k", "-shortest", str(SALIDA)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(total):
        proc.stdin.write(fotograma(i / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    fotograma(30.0).save(PORTADA)
    print(SALIDA, PORTADA)


if __name__ == "__main__":
    main()
