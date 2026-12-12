"""Reglas de la opción 1: La cripta del nigromante.

El paladín (PERSONA) empieza con 12 PV y el nigromante (PNJ) con 11 PV.
Este módulo solo contiene las reglas del juego y cumple el contrato común
que usa ``minimax.py`` y ``pnjs.py``.
"""
from fractions import Fraction
from typing import NamedTuple


MAX_TURNOS = 6
PV_MAX_PALADIN = 12
PV_MAX_NIGROMANTE = 11

ACCIONES_PALADIN = ("Espada", "Golpe sagrado", "Escudo", "Poción")
ACCIONES_NIGROMANTE = ("Rayo", "Maldición", "Escudo", "Drenar vida")


class Estado(NamedTuple):
    """Foto inmutable de una partida de la cripta."""

    turno: int
    pv_paladin: int
    pv_nigromante: int
    escudo_paladin: bool
    escudo_nigromante: bool
    pocion_usada: bool
    drenar_usado: bool


def estado_inicial():
    return Estado(0, 12, 11, False, False, False, False)


def quien_juega(estado):
    """La persona empieza: turnos pares para el paladín, impares para el PNJ."""
    return "PERSONA" if estado.turno % 2 == 0 else "PNJ"


def es_final(estado):
    return (
        estado.pv_paladin <= 0
        or estado.pv_nigromante <= 0
        or estado.turno >= MAX_TURNOS
    )


def utilidad(estado):
    """Devuelve +1 si gana el nigromante, -1 si gana el paladín o 0 si empatan."""
    if estado.pv_paladin <= 0 and estado.pv_nigromante <= 0:
        return 0
    if estado.pv_paladin <= 0:
        return 1
    if estado.pv_nigromante <= 0:
        return -1
    if estado.pv_nigromante > estado.pv_paladin:
        return 1
    if estado.pv_nigromante < estado.pv_paladin:
        return -1
    return 0


def acciones_legales(estado):
    """Acciones del personaje en el orden de la tabla, para desempatar."""
    if quien_juega(estado) == "PERSONA":
        acciones = ["Espada", "Golpe sagrado"]
        if not estado.escudo_paladin:
            acciones.append("Escudo")
        if not estado.pocion_usada:
            acciones.append("Poción")
        return acciones

    acciones = ["Rayo", "Maldición"]
    if not estado.escudo_nigromante:
        acciones.append("Escudo")
    if not estado.drenar_usado:
        acciones.append("Drenar vida")
    return acciones


def _agrupar(lista):
    """Agrupa estados iguales sumando sus probabilidades exactas."""
    grupos = {}
    for probabilidad, estado in lista:
        grupos[estado] = grupos.get(estado, Fraction(0)) + probabilidad
    return [(probabilidad, estado) for estado, probabilidad in grupos.items()]


def _danar(estado, objetivo, dano):
    """Aplica daño al objetivo y consume su escudo si estaba activo."""
    if objetivo == "PERSONA":
        dano_real = max(0, dano - (3 if estado.escudo_paladin else 0))
        return estado._replace(
            pv_paladin=max(0, estado.pv_paladin - dano_real),
            escudo_paladin=False,
        ), dano_real

    dano_real = max(0, dano - (3 if estado.escudo_nigromante else 0))
    return estado._replace(
        pv_nigromante=max(0, estado.pv_nigromante - dano_real),
        escudo_nigromante=False,
    ), dano_real


def caras_dado(accion):
    """Caras que usa una acción durante una partida real; ``()`` si no lanza dado."""
    if accion in ("Espada", "Rayo", "Poción", "Drenar vida"):
        return range(1, 5)       # d4
    if accion in ("Golpe sagrado", "Maldición"):
        return range(1, 7)       # d6
    return ()


def resultado_dado(estado, accion, cara):
    """Devuelve el estado producido por una cara concreta del dado.

    Esta función se usa para mostrar la cara obtenida en consola. El minimax
    sigue usando ``resultados``, que agrupa las caras con el mismo estado.
    """
    quien = quien_juega(estado)
    base = estado._replace(turno=estado.turno + 1)

    if accion in ("Espada", "Rayo"):
        objetivo = "PNJ" if quien == "PERSONA" else "PERSONA"
        return _danar(base, objetivo, cara)[0]

    if accion in ("Golpe sagrado", "Maldición"):
        if cara >= 4:
            objetivo = "PNJ" if quien == "PERSONA" else "PERSONA"
            return _danar(base, objetivo, 6)[0]
        return base

    if accion == "Poción":
        return base._replace(
            pv_paladin=min(PV_MAX_PALADIN, base.pv_paladin + cara + 2),
            pocion_usada=True,
        )

    if accion == "Drenar vida":
        siguiente, dano_real = _danar(base, "PERSONA", cara)
        return siguiente._replace(
            pv_nigromante=min(PV_MAX_NIGROMANTE, base.pv_nigromante + dano_real),
            drenar_usado=True,
        )

    if accion == "Escudo":
        campo = "escudo_paladin" if quien == "PERSONA" else "escudo_nigromante"
        return base._replace(**{campo: True})

    raise ValueError(f"Acción desconocida: {accion}")


def resultados(estado, accion):
    """Devuelve ramas ``(probabilidad, estado)`` y aumenta el turno en uno.

    Los dados se representan exactamente; aquí no se lanzan dados aleatorios.
    """
    lista = []

    caras = caras_dado(accion)
    if caras:
        probabilidad = Fraction(1, len(caras))
        lista = [(probabilidad, resultado_dado(estado, accion, cara)) for cara in caras]
    elif accion == "Escudo":
        lista.append((Fraction(1), resultado_dado(estado, accion, 0)))
    else:
        raise ValueError(f"Acción desconocida: {accion}")

    return _agrupar(lista)


def texto_estado(estado):
    """Representación compacta del estado para la consola."""
    escudo_p = "activo" if estado.escudo_paladin else "inactivo"
    escudo_n = "activo" if estado.escudo_nigromante else "inactivo"
    return (
        f"Turno {estado.turno}/{MAX_TURNOS} | "
        f"Paladín PV {estado.pv_paladin} (escudo {escudo_p}) | "
        f"Nigromante PV {estado.pv_nigromante} (escudo {escudo_n})"
    )


def ventaja(estado):
    """Ventaja inmediata del PNJ, usada únicamente por el PNJ voraz."""
    return estado.pv_nigromante - estado.pv_paladin

