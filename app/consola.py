"""Partida interactiva de cualquiera de los juegos contra el PNJ minimax.

Uso:
    python consola.py cripta 9
    python consola.py puente 9

Por compatibilidad, ``python consola.py 9`` inicia la cripta con semilla 9.
"""
import importlib
import random
import sys

import minimax
from pnjs import sortear


NOMBRES_PERSONAJES = {
    "juego_cripta": ("Paladín", "Nigromante"),
    "juego_puente": ("Exploradora", "Goblin"),
}


def _nombre_personaje(juego, quien):
    persona, pnj = NOMBRES_PERSONAJES.get(juego.__name__, ("Persona", "PNJ"))
    return persona if quien == "PERSONA" else pnj


def _resultado_en_texto(juego, antes, despues, accion):
    """Describe el efecto real de una acción para mostrarlo en consola."""
    if hasattr(antes, "pv_paladin"):
        dano_paladin = antes.pv_paladin - despues.pv_paladin
        dano_nigromante = antes.pv_nigromante - despues.pv_nigromante
        if accion in ("Espada", "Rayo", "Golpe sagrado", "Maldición", "Drenar vida"):
            return f"daño real: paladín {dano_paladin}, nigromante {dano_nigromante}"
        if accion == "Poción":
            return f"el paladín recuperó {despues.pv_paladin - antes.pv_paladin} PV"
        if accion == "Escudo":
            return "escudo activado"

    if hasattr(antes, "pv_e"):
        dano_exploradora = antes.pv_e - despues.pv_e
        dano_goblin = antes.pv_g - despues.pv_g
        if accion in ("Atacar de cerca", "Disparar"):
            return f"daño real: exploradora {dano_exploradora}, goblin {dano_goblin}"
        if accion == "Correr" or accion.startswith("Moverse"):
            return "posición actualizada"

    if accion == "Escudo":
        return "escudo activado"
    return "sin efecto"


def _ejecutar_accion(juego, estado, accion, rng):
    """Ejecuta una acción real y devuelve ``(estado, muestra_del_dado)``."""
    caras = tuple(juego.caras_dado(accion))
    if caras:
        cara = rng.choice(caras)
        siguiente = juego.resultado_dado(estado, accion, cara)
        tipo = "d4" if len(caras) == 4 else "d6"
        return siguiente, f"{tipo} = {cara}"
    return sortear(juego.resultados(estado, accion), rng), "sin dado"


def jugar(juego, semilla):
    """Juega una partida interactiva del juego recibido."""
    rng = random.Random(semilla)
    estado = juego.estado_inicial()
    while not juego.es_final(estado):
        quien = juego.quien_juega(estado)
        tipo_nodo = "MIN" if quien == "PERSONA" else "MAX"
        personaje = _nombre_personaje(juego, quien)
        print(f"\n({tipo_nodo}) Turno {estado.turno + 1}/{juego.MAX_TURNOS} | {personaje}")
        print("\n" + juego.texto_estado(estado))
        acciones = juego.acciones_legales(estado)
        minimax.reiniciar_contadores()

        if quien == "PNJ":
            valores = [(accion, minimax.valor_accion(juego, estado, accion)) for accion in acciones]
            accion = minimax.mejor_accion(juego, estado)
            print("Valores del PNJ:", ", ".join(f"{a}={v}" for a, v in valores))
            nombre_pnj = _nombre_personaje(juego, "PNJ")
            print(f"El {nombre_pnj.lower()} elige: {accion}")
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
        estado, muestra_dado = _ejecutar_accion(juego, estado, accion, rng)
        efecto = _resultado_en_texto(juego, anterior, estado, accion)
        print(f"Resultado de {accion}: {muestra_dado}; {efecto}")

    print("\n" + juego.texto_estado(estado))
    resultado = juego.utilidad(estado)
    if resultado == 1:
        ganador = _nombre_personaje(juego, "PNJ")
    elif resultado == -1:
        ganador = _nombre_personaje(juego, "PERSONA")
    else:
        ganador = "empate"
    print(f"Resultado: gana {ganador.lower()}" if ganador != "empate" else "Resultado: empate")


def _argumentos():
    """Lee el juego y la semilla, mostrando un menú si no hay argumentos."""
    if len(sys.argv) > 1 and sys.argv[1].lower() in ("cripta", "puente"):
        nombre = sys.argv[1].lower()
        semilla = int(sys.argv[2]) if len(sys.argv) > 2 else int(input("Semilla: "))
    elif len(sys.argv) > 1:
        # Conserva la forma anterior: ``python consola.py 9`` inicia la cripta.
        nombre = "cripta"
        semilla = int(sys.argv[1])
    else:
        print("\n=== Menú de juegos ===")
        print("1. La cripta del nigromante")
        print("2. Emboscada en el puente")
        print("0. Salir")
        opciones = {"1": "cripta", "2": "puente"}
        while True:
            opcion = input("Escoge la Opción: ").strip()
            if opcion == "0":
                return None, None
            if opcion in opciones:
                nombre = opciones[opcion]
                break
            print("Opción inválida. Escoge 1, 2 o 0.")
        semilla = int(input("Semilla: "))
    return importlib.import_module("juego_" + nombre), semilla


if __name__ == "__main__":
    # Con el menú interactivo se pueden jugar varias partidas seguidas.
    # Si se reciben argumentos, se conserva la ejecución directa de una partida.
    if len(sys.argv) > 1:
        juego, semilla = _argumentos()
        if juego is not None:
            jugar(juego, semilla)
    else:
        while True:
            juego, semilla = _argumentos()
            if juego is None:
                print("Saliendo de la consola.")
                break
            jugar(juego, semilla)
            print("\nLa partida terminó. Regresando al menú principal...")
