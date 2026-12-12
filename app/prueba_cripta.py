"""Pruebas pequeñas de las reglas de la cripta. Ejecutar: python prueba_cripta.py"""
from fractions import Fraction

import juego_cripta as j
import minimax


e0 = j.estado_inicial()

# Estado inicial y turnos
assert e0 == j.Estado(0, 12, 11, False, False, False, False)
assert j.quien_juega(e0) == "PERSONA"
assert j.acciones_legales(e0) == ["Espada", "Golpe sagrado", "Escudo", "Poción"]

for accion in j.acciones_legales(e0):
    assert sum(probabilidad for probabilidad, _ in j.resultados(e0, accion)) == 1

# La espada tiene cuatro ramas d4 y el escudo reduce 3 de daño una sola vez.
espada = j.resultados(e0, "Espada")
assert len(espada) == 4
assert tuple(j.caras_dado("Espada")) == (1, 2, 3, 4)
assert tuple(j.caras_dado("Golpe sagrado")) == (1, 2, 3, 4, 5, 6)
assert j.resultado_dado(e0, "Espada", 4).pv_nigromante == 7
assert j.resultado_dado(e0, "Golpe sagrado", 3).pv_nigromante == 11
assert j.resultado_dado(e0, "Golpe sagrado", 4).pv_nigromante == 5
assert j.caras_dado("Escudo") == ()
escudo = e0._replace(turno=1, escudo_paladin=True)
resultado = j.resultados(escudo, "Rayo")
assert sorted(estado.pv_paladin for _, estado in resultado) == [11, 12]
assert all(not estado.escudo_paladin for _, estado in resultado)

# El golpe sagrado agrupa éxito y fallo en dos ramas de 1/2.
assert j.resultados(e0, "Golpe sagrado")[0][0] == Fraction(1, 2)

# La poción cura d4 + 2 sin superar 12 y solo puede usarse una vez.
herido = e0._replace(pv_paladin=6)
curaciones = j.resultados(herido, "Poción")
assert [estado.pv_paladin for _, estado in curaciones] == [9, 10, 11, 12]
assert all(estado.pocion_usada for _, estado in curaciones)
assert "Poción" not in j.acciones_legales(herido._replace(pocion_usada=True))

# Drenar cura el daño real: con escudo, daño 1, 2 y 3 se vuelven 0 y se agrupan.
turno_nigro = j.Estado(1, 12, 7, True, False, False, False)
drenar = j.resultados(turno_nigro, "Drenar vida")
assert len(drenar) == 2
assert sorted(probabilidad for probabilidad, _ in drenar) == [Fraction(1, 4), Fraction(3, 4)]
assert [estado.pv_paladin for _, estado in drenar if estado.pv_paladin == 12]
assert all(estado.drenar_usado for _, estado in drenar)

# Finales y utilidad: muerte inmediata, victoria por PV y empate.
assert j.utilidad(j.Estado(2, 0, 5, False, False, False, False)) == 1
assert j.utilidad(j.Estado(2, 5, 0, False, False, False, False)) == -1
assert j.utilidad(j.Estado(6, 10, 10, False, False, False, False)) == 0
assert j.utilidad(j.Estado(6, 10, 11, False, False, False, False)) == 1

# El ejemplo del enunciado: Drenar con 10 contra 7 vale +1/2.
ultimo = j.Estado(5, 10, 7, False, False, False, False)
assert minimax.valor_accion(j, ultimo, "Drenar vida") == Fraction(1, 2)

print("Todas las pruebas de la cripta pasaron.")

