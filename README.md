# circulo-unitario-16-paradas — Reox Lab
Vídeo 45,0 s 1080×1920: el círculo unitario en sus 16 paradas
especiales con Python/NumPy. El punto es (cos x, sen x), con
x²+y²=1 en cada parada; entre las 32 coordenadas solo hay 9
valores exactos distintos.
v1.1.0: barrido continuo con círculo y curvas de seno/coseno
sincronizados en tiempo real («sin memorizar»), más las 16
paradas exactas. Sonificación propia sintetizada en código: en cada parada suenan
dos notas pentatónicas (seno agudo, coseno grave), 9 valores,
9 niveles, sin muestras.
Uso: `python3 modelo.py` imprime las cifras; `python3 render.py`
renderiza el MP4 y la portada; `pytest tests/` verifica el modelo.
