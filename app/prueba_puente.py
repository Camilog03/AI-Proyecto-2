"""Pruebas pequeñas de las reglas del puente. Ejecutar:  python prueba_puente.py"""
from fractions import Fraction

import juego_puente as j
import minimax

e0 = j.estado_inicial()

# Estado inicial y turnos
assert e0 == j.Estado(0, 2, 1, 2, 4, 7, 4)
assert j.quien_juega(e0) == "PERSONA"
assert j.acciones_legales(e0) == [
    "Moverse arriba", "Moverse abajo", "Moverse derecha", "Correr", "Disparar", "Esperar"
]  # a distancia 3 puede disparar; no hay casilla a la izquierda (columna 1)

# Las probabilidades de cualquier acción suman 1
for acc in j.acciones_legales(e0):
    assert sum(p for p, _ in j.resultados(e0, acc)) == 1, acc

# Correr: 2/3 avanza 2 y 1/3 avanza 1
assert j.resultados(e0, "Correr") == [
    (Fraction(2, 3), e0._replace(turno=1, col_e=3)),
    (Fraction(1, 3), e0._replace(turno=1, col_e=2)),
]

# Disparar: 1/2 daño 2, 1/2 nada
assert [p for p, _ in j.resultados(e0, "Disparar")] == [Fraction(1, 2), Fraction(1, 2)]
assert tuple(j.caras_dado("Correr")) == (1, 2, 3, 4, 5, 6)
assert tuple(j.caras_dado("Atacar de cerca")) == (1, 2, 3, 4)
assert j.resultado_dado(e0, "Correr", 2).col_e == 2
assert j.resultado_dado(e0, "Correr", 3).col_e == 3

# Atacar: 4 ramas de 1/4; si el rival tiene 2 PV, los daños 2, 3 y 4 se agrupan en 3/4
cerca = j.Estado(2, 2, 2, 2, 3, 7, 2)
assert j.acciones_legales(cerca)[-2:] == ["Atacar de cerca", "Esperar"]
res = j.resultados(cerca, "Atacar de cerca")
assert sorted(p for p, _ in res) == [Fraction(1, 4), Fraction(3, 4)]
assert [s.pv_g for p, s in res if p == Fraction(3, 4)] == [0]

# El goblin no puede entrar a la columna 5 (turno 1 = juega el PNJ)
g = j.Estado(1, 2, 1, 2, 4, 7, 4)
assert "Moverse derecha" not in j.acciones_legales(g)
assert "Correr" not in j.acciones_legales(g)

# Correr no es legal si el goblin está en las 2 casillas de la derecha
bloqueo = j.Estado(2, 2, 3, 2, 4, 7, 4)
assert "Correr" not in j.acciones_legales(bloqueo)

# Finales
assert j.es_final(j.Estado(3, 2, 5, 2, 4, 7, 4)) and j.utilidad(j.Estado(3, 2, 5, 2, 4, 7, 4)) == -1
assert j.es_final(j.Estado(3, 2, 2, 2, 3, 0, 4)) and j.utilidad(j.Estado(3, 2, 2, 2, 3, 0, 4)) == 1
assert j.es_final(j.Estado(3, 2, 2, 2, 3, 7, 0)) and j.utilidad(j.Estado(3, 2, 2, 2, 3, 7, 0)) == -1
assert j.es_final(j.Estado(6, 2, 2, 2, 4, 7, 4)) and j.utilidad(j.Estado(6, 2, 2, 2, 4, 7, 4)) == 1

# Nodo AZAR a mano: turno 5 (juega el PNJ), el goblin ataca. La exploradora tiene 2 PV.
# Daño 1 -> sigue viva (gana el goblin por turnos: +1); daños 2,3,4 -> muere (+1). Todo da +1.
ultimo = j.Estado(5, 2, 2, 2, 3, 2, 4)
assert minimax.valor_accion(j, ultimo, "Atacar de cerca") == 1
# Y si el goblin espera en el último turno sin que ella haya cruzado, también gana: +1
assert minimax.valor_accion(j, ultimo, "Esperar") == 1

print("Todas las pruebas del puente pasaron.")
