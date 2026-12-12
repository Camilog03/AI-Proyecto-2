"""Experimentos 1, 2 y 3 del enunciado (PERSONA 2).

Uso:
    python experimentos.py puente todos     # los tres
    python experimentos.py puente 1         # solo el experimento 1
    python experimentos.py cripta 2         # también sirve con la opción 1 de la Persona 1
"""
import importlib
import sys
import time

import minimax
from pnjs import POLITICAS, jugar_partida


ETIQUETAS_JUEGOS = {
    "juego_cripta": "Juego Cripta",
    "juego_puente": "Juego Puente",
}


def etiqueta_juego(juego):
    """Devuelve un nombre legible para separar los resultados."""
    return ETIQUETAS_JUEGOS.get(juego.__name__, juego.__name__)


def ejecutar_experimentos(juego, cual):
    """Ejecuta uno o los tres experimentos para un único juego."""
    if cual not in ("1", "2", "3", "todos"):
        raise ValueError("El experimento debe ser 1, 2, 3 o todos.")
    if cual in ("1", "todos"):
        experimento_1(juego)
    if cual in ("2", "todos"):
        experimento_2(juego)
    if cual in ("3", "todos"):
        experimento_3(juego)


def juegos_seleccionados(nombre):
    """Devuelve los juegos solicitados en un orden estable."""
    if nombre == "ambos":
        return ("cripta", "puente")
    if nombre in ("cripta", "puente"):
        return (nombre,)
    raise ValueError("El juego debe ser cripta, puente o ambos.")


def experimento_1(juego):
    """Valor del estado inicial y valor de cada primera acción de la persona."""
    print("=== Experimento 1: valor del estado inicial ===")
    inicial = juego.estado_inicial()
    v = minimax.valor(juego, inicial)
    print(f"Valor del estado inicial (visto desde el PNJ): {v} = {float(v):.4f}")
    print("Valor de cada primera acción de la persona (desde el PNJ; MENOR = mejor para la persona):")
    valores_acciones = []
    for accion in juego.acciones_legales(inicial):
        va = minimax.valor_accion(juego, inicial, accion)
        valores_acciones.append((accion, va))

    mejor_valor = min(valor for _, valor in valores_acciones)
    mejores_acciones = [accion for accion, valor in valores_acciones if valor == mejor_valor]
    for accion, va in valores_acciones:
        marca = "  <-- MEJOR PARA LA PERSONA" if accion in mejores_acciones else ""
        print(f"  {accion:<20} {str(va):>10} = {float(va):+.4f}{marca}")

    print(f"Mejor valor para la persona: {mejor_valor} = {float(mejor_valor):+.4f}")
    print(f"Accion(es) recomendada(s): {', '.join(mejores_acciones)}")
    if v > 0:
        print("Ventaja: el PNJ.")
    elif v < 0:
        print("Ventaja: la persona.")
    else:
        print("Ventaja: ninguna; el estado inicial esta equilibrado.")
    return v


def experimento_2(juego, partidas=10000):
    """Minimax contra minimax: el promedio de resultados debe acercarse al valor inicial."""
    print(f"\n=== Experimento 2: minimax vs minimax, {partidas} partidas ===")
    esperado = minimax.valor(juego, juego.estado_inicial())
    conteo = {1: 0, 0: 0, -1: 0}
    for i in range(partidas):
        conteo[jugar_partida(juego, POLITICAS["minimax"], POLITICAS["minimax"], semilla=i)] += 1
    promedio = (conteo[1] - conteo[-1]) / partidas
    print(f"Gana PNJ: {conteo[1]}   Empates: {conteo[0]}   Gana persona: {conteo[-1]}")
    print(f"Promedio de resultados: {promedio:+.4f}   Valor del estado inicial: {float(esperado):+.4f}")
    print(f"Diferencia: {abs(promedio - float(esperado)):.4f}")


def experimento_3(juego, partidas=1000):
    """Tres PNJ (minimax, voraz, azar) contra dos personas simuladas (azar, voraz)."""
    print(f"\n=== Experimento 3: PNJ x persona, {partidas} partidas por combinación ===")
    print(f"{'PNJ':<9}{'Persona':<9}{'Victorias PNJ':>14}{'Empates':>9}{'Derrotas PNJ':>14}")
    for nombre_pnj in ("minimax", "voraz", "azar"):
        for nombre_persona in ("azar", "voraz"):
            conteo = {1: 0, 0: 0, -1: 0}
            for i in range(partidas):
                r = jugar_partida(juego, POLITICAS[nombre_pnj], POLITICAS[nombre_persona], semilla=i)
                conteo[r] += 1
            print(f"{nombre_pnj:<9}{nombre_persona:<9}{conteo[1]:>14}{conteo[0]:>9}{conteo[-1]:>14}")


if __name__ == "__main__":
    # Sin argumentos se ejecutan los tres experimentos de ambos juegos.
    nombre = sys.argv[1] if len(sys.argv) > 1 else "ambos"
    cual = sys.argv[2] if len(sys.argv) > 2 else "todos"
    inicio = time.time()
    try:
        for nombre_seleccionado in juegos_seleccionados(nombre):
            juego = importlib.import_module("juego_" + nombre_seleccionado)
            etiqueta = etiqueta_juego(juego).upper()
            print(f"\n{'=' * 72}\nRESULTADOS SEPARADOS: {etiqueta}\n{'=' * 72}")
            ejecutar_experimentos(juego, cual)
    except ValueError as error:
        raise SystemExit(f"Error: {error}") from error
    print(f"\nTiempo total: {time.time() - inicio:.1f} s")
