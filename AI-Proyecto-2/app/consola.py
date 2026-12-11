"""Partida interactiva de la cripta contra el PNJ minimax."""
import random
import sys

import juego_cripta
import minimax
from pnjs import sortear


def _resultado_en_texto(antes, despues, accion):
    if accion in ("Espada", "Rayo", "Golpe sagrado", "Maldición", "Drenar vida"):
        antes_pv = antes.pv_paladin - despues.pv_paladin
        antes_n = antes.pv_nigromante - despues.pv_nigromante
        return f"daño real: paladín {antes_pv}, nigromante {antes_n}"
    if accion == "Poción":
        return f"el paladín recuperó {despues.pv_paladin - antes.pv_paladin} PV"
    if accion == "Escudo":
        return "escudo activado"
    return "sin efecto"


def jugar(semilla):
    rng = random.Random(semilla)
    estado = juego_cripta.estado_inicial()
    while not juego_cripta.es_final(estado):
        print("\n" + juego_cripta.texto_estado(estado))
        acciones = juego_cripta.acciones_legales(estado)
        minimax.reiniciar_contadores()
        if juego_cripta.quien_juega(estado) == "PNJ":
            valores = [(accion, minimax.valor_accion(juego_cripta, estado, accion)) for accion in acciones]
            accion = minimax.mejor_accion(juego_cripta, estado)
            print("Valores del PNJ:", ", ".join(f"{a}={v}" for a, v in valores))
            print(f"El nigromante elige: {accion}")
            print(f"Nodos: {minimax.nodos_recorridos()} | Tiempo: {minimax.tiempo_transcurrido():.4f} s")
        else:
            print("Acciones:")
            for indice, accion_legal in enumerate(acciones, 1):
                print(f"  {indice}. {accion_legal}")
            while True:
                try:
                    indice = int(input("Elige una acción: ")) - 1
                    accion = acciones[indice]
                    break
                except (ValueError, IndexError):
                    print("Selecciona un número de acción válido.")

        anterior = estado
        estado = sortear(juego_cripta.resultados(estado, accion), rng)
        print(f"Resultado de {accion}: {_resultado_en_texto(anterior, estado, accion)}")

    print("\n" + juego_cripta.texto_estado(estado))
    resultado = juego_cripta.utilidad(estado)
    print("Resultado: " + ("gana el nigromante" if resultado == 1 else "gana el paladín" if resultado == -1 else "empate"))


if __name__ == "__main__":
    semilla = int(sys.argv[1]) if len(sys.argv) > 1 else int(input("Semilla: "))
    jugar(semilla)

