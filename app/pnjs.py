"""Los tres tipos de PNJ / persona simulada y el simulador de partidas (PERSONA 2).

Una "política" es una función  politica(juego, estado, rng) -> acción  que escoge una
de las acciones legales. La misma política sirve para el PNJ o para la persona simulada.

  minimax : mira TODO el árbol hasta el final (el PNJ escoge el mayor valor,
            la persona simulada escoge el menor, que es lo que hace un nodo MIN).
  voraz   : solo mira el efecto inmediato de su acción (un solo paso, sin mirar más turnos).
  azar    : escoge una acción legal al azar.
"""
import random
from fractions import Fraction

import minimax


def sortear(resultados, rng):
    """Lanza el dado DE VERDAD (solo para jugar una partida, nunca para estimar la búsqueda).
    `resultados` es la lista de (probabilidad, estado); se elige uno según su probabilidad."""
    r = rng.random()
    acumulado = 0.0
    for probabilidad, estado in resultados:
        acumulado += float(probabilidad)
        if r < acumulado:
            return estado
    return resultados[-1][1]      # por si el redondeo deja un sobrante mínimo


def _escoger(juego, estado, puntaje_de):
    """Devuelve la acción con mejor puntaje para quien juega:
    el PNJ busca el MAYOR, la persona el MENOR. Empate -> la primera de la tabla."""
    quien = juego.quien_juega(estado)
    mejor, mejor_puntaje = None, None
    for accion in juego.acciones_legales(estado):
        p = puntaje_de(accion)
        if mejor_puntaje is None:
            mejor, mejor_puntaje = accion, p
        elif quien == "PNJ" and p > mejor_puntaje:
            mejor, mejor_puntaje = accion, p
        elif quien == "PERSONA" and p < mejor_puntaje:
            mejor, mejor_puntaje = accion, p
    return mejor


def politica_minimax(juego, estado, rng=None):
    return _escoger(juego, estado, lambda a: minimax.valor_accion(juego, estado, a))


def _valor_inmediato(juego, estado):
    """Qué tan bueno es el estado que queda (desde el PNJ). Si la partida terminó vale mucho."""
    if juego.es_final(estado):
        return Fraction(juego.utilidad(estado) * 1000)
    return Fraction(juego.ventaja(estado))


def politica_voraz(juego, estado, rng=None):
    def puntaje(accion):
        # valor esperado del estado que queda justo después de la acción (un solo paso)
        return sum(p * _valor_inmediato(juego, s) for p, s in juego.resultados(estado, accion))
    return _escoger(juego, estado, puntaje)


def politica_azar(juego, estado, rng):
    return rng.choice(juego.acciones_legales(estado))


POLITICAS = {"minimax": politica_minimax, "voraz": politica_voraz, "azar": politica_azar}


def jugar_partida(juego, politica_pnj, politica_persona, semilla):
    """Simula una partida completa sin interfaz. Devuelve +1 (gana PNJ), 0 (empate), -1 (gana persona)."""
    rng = random.Random(semilla)          # la semilla permite repetir la misma partida
    estado = juego.estado_inicial()
    while not juego.es_final(estado):
        if juego.quien_juega(estado) == "PNJ":
            accion = politica_pnj(juego, estado, rng)
        else:
            accion = politica_persona(juego, estado, rng)
        estado = sortear(juego.resultados(estado, accion), rng)
    return juego.utilidad(estado)
