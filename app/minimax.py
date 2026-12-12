"""Motor minimax con nodos de azar.

Fórmula del enunciado:
    V(s) = utilidad(s)                          si la partida terminó
    V(s) = máx_a [ Σ_r P(r) · V(s') ]           si juega el PNJ      (nodo MAX)
    V(s) = mín_a [ Σ_r P(r) · V(s') ]           si juega la persona  (nodo MIN)

El archivo está partido en dos mitades:
  * PERSONA 2 (esta mitad, ya terminada): valor_accion  = la parte de adentro, Σ P·V  (nodo AZAR)
                                          + contador de nodos, tiempo y memoria.
  * PERSONA 1: valor y mejor_accion       = la parte de afuera, máx / mín sobre acciones.
    >>> Abajo hay una versión PROVISORIA para poder probar. La Persona 1 la reemplaza
        por la suya (misma firma) y el resto no cambia. <<<

Todas las funciones reciben `juego` (el módulo juego_puente o juego_cripta).
"""
import time
from fractions import Fraction

# ======================================================================
#  PERSONA 2 – contadores, tiempo y memoria
# ======================================================================

nodos = 0              # cuántos nodos de estado ha visitado la búsqueda
_inicio = time.time()  # para medir el tiempo
_memoria = {}          # estado -> (valor, nodos que tiene su subárbol)


def reiniciar_contadores():
    """Pone nodos en 0 y arranca el cronómetro. Se llama antes de cada decisión."""
    global nodos, _inicio
    nodos = 0
    _inicio = time.time()


def nodos_recorridos():
    return nodos


def tiempo_transcurrido():
    return time.time() - _inicio


def limpiar_memoria():
    """Borra la memoria. Úsese para medir el tiempo real de UNA búsqueda desde cero."""
    _memoria.clear()


def con_memoria(funcion_valor):
    """Envuelve a `valor` para que:
      1) cuente los nodos visitados, y
      2) no recalcule un estado que ya calculó (muchos caminos llegan al mismo estado).
    La memoria NO cambia el resultado (el valor de un estado es siempre el mismo) y sigue
    buscando hasta el final: solo evita repetir trabajo. Para que el conteo de nodos sea el del
    árbol completo, se guarda también cuántos nodos tiene el subárbol de cada estado."""
    def envoltura(juego, estado):
        global nodos
        clave = (juego.__name__, estado)
        if clave in _memoria:
            valor_guardado, nodos_subarbol = _memoria[clave]
            nodos += nodos_subarbol
            return valor_guardado
        nodos_antes = nodos
        nodos += 1                                  # este nodo
        resultado = funcion_valor(juego, estado)
        _memoria[clave] = (resultado, nodos - nodos_antes)
        return resultado
    return envoltura


# ======================================================================
#  PERSONA 2 – nodo AZAR (la parte de adentro de la fórmula)
# ======================================================================

def valor_accion(juego, estado, accion):
    """Valor esperado de hacer `accion` en `estado`: Σ P(r) · V(s').
    `resultados` ya trae las probabilidades exactas (Fraction) y agrupadas."""
    total = Fraction(0)
    for probabilidad, siguiente in juego.resultados(estado, accion):
        total += probabilidad * valor(juego, siguiente)
    return total


# ======================================================================
#  PERSONA 1 – PROVISORIO (reemplazar por la versión de la Persona 1)
# ======================================================================

@con_memoria
def valor(juego, estado):
    """Valor de un estado desde el punto de vista del PNJ: +1 / 0 / -1 (o fracción entre ellos)."""
    if juego.es_final(estado):
        return Fraction(juego.utilidad(estado))
    valores = [valor_accion(juego, estado, a) for a in juego.acciones_legales(estado)]
    if juego.quien_juega(estado) == "PNJ":
        return max(valores)       # nodo MAX
    return min(valores)           # nodo MIN


def mejor_accion(juego, estado):
    """Acción del PNJ con mayor valor. Empate -> la primera según el orden de la tabla."""
    mejor, mejor_valor = None, None
    for accion in juego.acciones_legales(estado):
        v = valor_accion(juego, estado, accion)
        if mejor_valor is None or v > mejor_valor:   # '>' estricto: gana la primera
            mejor, mejor_valor = accion, v
    return mejor
