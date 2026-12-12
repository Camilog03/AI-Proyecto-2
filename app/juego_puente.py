"""Opción 2 – Emboscada en el puente (PERSONA 2).

Solo contiene las REGLAS del juego. No hay minimax ni consola aquí.
Cumple el contrato común: estado_inicial, es_final, utilidad, quien_juega,
acciones_legales, resultados (+ dos funciones de ayuda: ventaja y texto_estado).

Personajes:  PERSONA = exploradora (E, empieza)   PNJ = capitán goblin (G)
"""
from fractions import Fraction
from typing import NamedTuple

FILAS = 3
COLUMNAS = 5
MAX_TURNOS = 6

# Las 4 formas de moverse, en el orden de la tabla (arriba, abajo, izquierda, derecha)
DIRECCIONES = {
    "Moverse arriba": (-1, 0),
    "Moverse abajo": (1, 0),
    "Moverse izquierda": (0, -1),
    "Moverse derecha": (0, 1),
}


class Estado(NamedTuple):
    """Foto del juego. Es una tupla con nombres, por lo tanto INMUTABLE."""
    turno: int      # turnos ya jugados (0..6). Turno par juega la persona, impar el PNJ
    fila_e: int     # posición de la exploradora
    col_e: int
    fila_g: int     # posición del goblin
    col_g: int
    pv_e: int       # puntos de vida de la exploradora
    pv_g: int       # puntos de vida del goblin


def estado_inicial():
    # E en fila 2 columna 1 con 7 PV; G en fila 2 columna 4 con 4 PV
    return Estado(turno=0, fila_e=2, col_e=1, fila_g=2, col_g=4, pv_e=7, pv_g=4)


def quien_juega(estado):
    """La persona empieza: turnos 0, 2, 4 son de ella; 1, 3, 5 del PNJ."""
    return "PERSONA" if estado.turno % 2 == 0 else "PNJ"


def es_final(estado):
    return (
        estado.col_e == COLUMNAS        # la exploradora cruzó
        or estado.pv_e <= 0             # alguien murió
        or estado.pv_g <= 0
        or estado.turno >= MAX_TURNOS   # pasaron los 6 turnos
    )


def utilidad(estado):
    """+1 gana el PNJ (goblin), -1 gana la persona (exploradora). Aquí no hay empates."""
    if estado.col_e == COLUMNAS:
        return -1                       # cruzó el puente: gana la exploradora
    if estado.pv_g <= 0:
        return -1                       # el goblin murió
    # pv_e <= 0  ó  se acabaron los turnos sin cruzar: gana el goblin
    return 1


# ---------------------------------------------------------------- ayudas internas

def _mi_posicion_y_rival(estado, quien):
    """Devuelve ((fila, col) de quien juega, (fila, col) del rival)."""
    exploradora = (estado.fila_e, estado.col_e)
    goblin = (estado.fila_g, estado.col_g)
    if quien == "PERSONA":
        return exploradora, goblin
    return goblin, exploradora


def distancia(estado):
    """Diferencia de filas + diferencia de columnas."""
    return abs(estado.fila_e - estado.fila_g) + abs(estado.col_e - estado.col_g)


def _con_posicion(estado, quien, fila, col):
    if quien == "PERSONA":
        return estado._replace(fila_e=fila, col_e=col)
    return estado._replace(fila_g=fila, col_g=col)


def _con_dano(estado, quien, dano):
    """Daño que le hace 'quien' a su rival. Los PV nunca bajan de 0."""
    if quien == "PERSONA":
        return estado._replace(pv_g=max(0, estado.pv_g - dano))
    return estado._replace(pv_e=max(0, estado.pv_e - dano))


def caras_dado(accion):
    """Caras que usa una acción durante una partida real."""
    if accion == "Atacar de cerca":
        return range(1, 5)       # d4
    if accion in ("Correr", "Disparar"):
        return range(1, 7)       # d6
    return ()


def resultado_dado(estado, accion, cara):
    """Devuelve el estado producido por una cara concreta del dado."""
    quien = quien_juega(estado)
    (fila, col), _ = _mi_posicion_y_rival(estado, quien)
    base = estado._replace(turno=estado.turno + 1)

    if accion in DIRECCIONES:
        df, dc = DIRECCIONES[accion]
        return _con_posicion(base, quien, fila + df, col + dc)
    if accion == "Correr":
        avance = 2 if cara >= 3 else 1
        return _con_posicion(base, quien, fila, col + avance)
    if accion == "Atacar de cerca":
        return _con_dano(base, quien, cara)
    if accion == "Disparar":
        return _con_dano(base, quien, 2) if cara >= 4 else base
    if accion == "Esperar":
        return base
    raise ValueError(f"Acción desconocida: {accion}")


def _agrupar(lista):
    """Junta resultados que dejan el MISMO estado sumando sus probabilidades."""
    grupos = {}
    for prob, estado in lista:
        grupos[estado] = grupos.get(estado, Fraction(0)) + prob
    return [(prob, estado) for estado, prob in grupos.items()]


# ---------------------------------------------------------------- reglas

def acciones_legales(estado):
    """Acciones que cumplen su condición, en el ORDEN de la tabla (sirve para el desempate)."""
    quien = quien_juega(estado)
    (fila, col), rival = _mi_posicion_y_rival(estado, quien)
    d = distancia(estado)
    acciones = []

    # Moverse: casilla vecina dentro del puente y libre. El goblin no entra a la columna 5.
    for nombre, (df, dc) in DIRECCIONES.items():
        nf, nc = fila + df, col + dc
        if not (1 <= nf <= FILAS and 1 <= nc <= COLUMNAS):
            continue
        if (nf, nc) == rival:
            continue
        if quien == "PNJ" and nc == COLUMNAS:
            continue
        acciones.append(nombre)

    # Correr (solo la exploradora): las 2 casillas a su derecha existen y están libres
    if quien == "PERSONA" and col + 2 <= COLUMNAS:
        if rival not in [(fila, col + 1), (fila, col + 2)]:
            acciones.append("Correr")

    if d == 1:
        acciones.append("Atacar de cerca")
    if d == 2 or d == 3:
        acciones.append("Disparar")

    acciones.append("Esperar")          # siempre es legal
    return acciones


def resultados(estado, accion):
    """Lista de (probabilidad exacta, estado resultante). El turno ya sube en 1."""
    quien = quien_juega(estado)
    (fila, col), _ = _mi_posicion_y_rival(estado, quien)
    base = estado._replace(turno=estado.turno + 1)

    if accion in DIRECCIONES:
        df, dc = DIRECCIONES[accion]
        lista = [(Fraction(1), _con_posicion(base, quien, fila + df, col + dc))]

    elif accion == "Correr":
        # d6: 3 o más (4 de 6 caras) avanza 2; si no (2 de 6) avanza 1
        lista = [
            (Fraction(4, 6), _con_posicion(base, quien, fila, col + 2)),
            (Fraction(2, 6), _con_posicion(base, quien, fila, col + 1)),
        ]

    elif accion == "Atacar de cerca":
        # d4: daño 1, 2, 3 o 4, cada uno con probabilidad 1/4
        lista = [(Fraction(1, 4), _con_dano(base, quien, dano)) for dano in (1, 2, 3, 4)]

    elif accion == "Disparar":
        # d6: 4 o más (3 de 6 caras) hace 2 de daño; si no, nada
        lista = [
            (Fraction(1, 2), _con_dano(base, quien, 2)),
            (Fraction(1, 2), base),
        ]

    elif accion == "Esperar":
        lista = [(Fraction(1), base)]

    else:
        raise ValueError(f"Acción desconocida: {accion}")

    return _agrupar(lista)


# ---------------------------------------------------------------- ayudas para PNJ voraz y consola

def ventaja(estado):
    """Qué tan bien va el PNJ (más alto = mejor para el goblin). Solo la usa el PNJ voraz.
    Es la diferencia de vida, más un punto por cada columna que le falta a la exploradora."""
    return (estado.pv_g - estado.pv_e) + (COLUMNAS - estado.col_e)


def texto_estado(estado):
    """Dibuja el puente para mostrarlo en consola."""
    lineas = [f"Turno {estado.turno}/{MAX_TURNOS} | Exploradora PV {estado.pv_e} | Goblin PV {estado.pv_g}"]
    lineas.append("     " + "  ".join(str(c) for c in range(1, COLUMNAS + 1)))
    for f in range(1, FILAS + 1):
        celdas = []
        for c in range(1, COLUMNAS + 1):
            if (f, c) == (estado.fila_e, estado.col_e):
                celdas.append("E")
            elif (f, c) == (estado.fila_g, estado.col_g):
                celdas.append("G")
            else:
                celdas.append("S" if c == COLUMNAS else ".")   # S = salida
        lineas.append(f"  {f}  " + "  ".join(celdas))
    return "\n".join(lineas)
