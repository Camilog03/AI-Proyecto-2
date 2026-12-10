# Proyecto 2 – Minimax con decisiones aleatorias · Reparto entre 2 personas

Entrega y sustentación: **12 de diciembre**. Lenguaje: Python (sin librerías que resuelvan juegos).

> Nota: el enunciado dice equipos de 3 y "escoger 2 de 3 opciones". Como son 2, **cada persona se encarga de UNA opción completa**.
> Opciones elegidas (propuesta, se puede cambiar): **Opción 1 – Cripta del nigromante** y **Opción 2 – Emboscada en el puente**.
> (Ambas usan solo dados d4/d6 y no tienen información oculta, así que son las más simples de explicar en la sustentación.)

---

## 0. Qué se usa en el proyecto (todo visto en clase, Tema 5)

| Concepto | Qué es, en una línea |
|---|---|
| **Estado** | Una "foto" del juego: turno, PV de cada uno, escudos, posiciones, etc. Se guarda **inmutable** (tupla / `dataclass(frozen=True)`) para no dañar estados al explorar. |
| **Acción legal** | Acción cuya condición se cumple en ese estado (según las tablas del enunciado). |
| **Árbol de juego** | Cada nodo es un estado; sus hijos son lo que pasa al elegir una acción. Profundidad = turnos (máx. 6). |
| **Nodo MAX** | Turno del PNJ. Valor = el **mayor** valor entre sus acciones. |
| **Nodo MIN** | Turno de la persona (se asume que juega lo mejor posible). Valor = el **menor**. |
| **Nodo AZAR** | El dado. Valor = **suma de (probabilidad × valor del hijo)** (valor esperado). |
| **Utilidad** | Solo en estado final, desde el PNJ: **+1** gana PNJ, **−1** gana persona, **0** empate. |
| **Probabilidad exacta** | Se usa `fractions.Fraction` (ej. `Fraction(1,4)`). **Prohibido** simular dados para estimar. |
| **Agrupar resultados** | Si varios resultados del dado dejan el mismo estado, se suman sus probabilidades (ej. d6 "4 o más" = una rama de 1/2). |
| **Sin poda ni evaluación** | Se busca siempre **hasta el final** (profundidad 6). No hay alfa-beta ni función heurística. |

Fórmula del enunciado (es el corazón del proyecto):

```
V(s) = utilidad(s)                                      si la partida terminó
V(s) = máx_a [ Σ_r P(r) · V(s') ]                       si juega el PNJ
V(s) = mín_a [ Σ_r P(r) · V(s') ]                       si juega la persona
```

**Observa que la fórmula tiene dos mitades: la de afuera (`máx`/`mín` sobre acciones) y la de adentro (`Σ P·V` sobre resultados del dado).** Con eso repartimos el algoritmo en partes iguales.

---

## 1. Contrato común (lo acuerdan los dos PRIMERO, ~30 min, y no se cambia)

Cada juego es un módulo con **las mismas 5 funciones**. Así el motor y la interfaz no saben qué opción es.

```python
# juego_X.py  (X = cripta / puente)
def estado_inicial() -> Estado
def es_final(estado) -> bool
def utilidad(estado) -> int                     # +1 / 0 / -1 desde el PNJ (solo si es_final)
def quien_juega(estado) -> "PNJ" | "PERSONA"    # turno par = persona (empieza ella), impar = PNJ
def acciones_legales(estado) -> list[str]       # EN EL ORDEN DE LAS TABLAS (sirve para el desempate)
def resultados(estado, accion) -> list[tuple[Fraction, Estado]]
#   -> lista de (probabilidad, estado_resultante), ya agrupada, probabilidades suman 1
#   -> acción sin dado: una sola tupla (Fraction(1), nuevo_estado). El turno ya viene +1.
```

Motor (`minimax.py`) y simuladores usan **solo** estas funciones. Lógica del juego / IA / interfaz en archivos separados (restricción del enunciado).

Estructura de archivos:

```
juego_cripta.py     (P1)      juego_puente.py   (P2)
minimax.py          (P1 + P2, ver abajo)
consola.py          (P1)      pnjs.py + experimentos.py (P2)
informe.md          (cada uno su mitad)
```

---

## 2. PERSONA 1

### Tarea 1.1 – Reglas de la Opción 1 (Cripta del nigromante) → `juego_cripta.py`
- **Estado:** `(turno, pv_paladin, pv_nigro, escudo_paladin, escudo_nigro, pocion_usada, drenar_usado)`. PV iniciales 12 y 11.
- **Acciones:** paladín: Espada, Golpe sagrado, Escudo, Poción (una vez); nigromante: Rayo, Maldición, Escudo, Drenar vida (una vez).
- **Legalidad:** Escudo no se puede usar si ya está activo; Poción/Drenar solo una vez.
- **Dados (con probabilidades exactas):**
  - Espada/Rayo: d4 → 4 resultados de 1/4.
  - Golpe/Maldición: d6 "4 o más" → 2 ramas de 1/2 (hace 6 o nada).
  - Poción: d4 + 2 → PV +3,+4,+5,+6 (1/4 c/u), sin pasar de 12.
  - Drenar: d4 de daño y el nigromante se cura ese daño (sin pasar de 11). El escudo reduce el daño en 3 (mín. 0) y se gasta; **cuidado: Drenar cura lo que realmente causó**.
- **Final:** alguien llega a 0 PV → pierde; tras 6 turnos gana quien tenga más PV, igual = empate.

### Tarea 1.2 – Mitad "de afuera" del algoritmo → `minimax.py`, función `valor(estado)`
- Si `es_final` → devuelve `utilidad(estado)`.
- Si juega el PNJ (nodo **MAX**) → `max` de `valor_accion(estado, a)` para cada acción legal.
- Si juega la persona (nodo **MIN**) → `min` de lo mismo.
- Función `mejor_accion(estado)`: calcula `valor_accion` de **cada** acción, devuelve la de mayor valor; en empate, **la primera** según el orden de las tablas (usar `>` estricto, no `>=`).
- (`valor_accion` la escribe la Persona 2; mientras tanto la P1 prueba con una versión provisoria de 5 líneas.)

### Tarea 1.3 – Interfaz de consola y semilla → `consola.py`
- Pedir semilla (`random.seed(semilla)`) para repetir partidas. Solo se usa para **lanzar los dados reales de la partida**, nunca para estimar probabilidades en la búsqueda.
- Cada turno mostrar: estado, acción elegida, resultado del dado.
- En turno del PNJ mostrar: **valor de cada acción posible, la elegida, nodos recorridos y tiempo**.
- La persona elige de un menú de acciones legales. Funciona con cualquier juego del contrato (también el de P2).

### Tarea 1.4 – Experimento 1 y su parte del informe
- **Experimento 1:** `valor(estado_inicial)` y el valor de **cada primera acción de la persona**. Responder: ¿qué le conviene hacer? ¿quién tiene ventaja?
- Informe (para la Opción 1): representación del estado, nodos de azar con sus probabilidades, **árbol de los dos últimos turnos de una partida real calculado a mano** (como el ejemplo 3.1 del enunciado), resultados del exp. 1.

---

## 3. PERSONA 2

### Tarea 2.1 – Reglas de la Opción 2 (Emboscada en el puente) → `juego_puente.py`
- **Estado:** `(turno, fila_E, col_E, fila_G, col_G, pv_E, pv_G)`. Tablero 3×5, E en (2,1) con 7 PV, G en (2,4) con 4 PV.
- **Acciones:** Moverse (4 direcciones, casilla libre; el goblin no entra a columna 5), Correr (solo exploradora), Atacar de cerca (adyacente, d4), Disparar (distancia 2–3, d6 ≥4 → 2 de daño), Esperar. Distancia = |Δfila| + |Δcol|.
- **Probabilidades:** Correr d6 ≥3 → 4/6 avanza 2, 2/6 avanza 1; Atacar d4 → 4 ramas de 1/4; Disparar → 1/2 daño 2, 1/2 nada.
- **Final:** exploradora llega a columna 5 → gana; alguien con 0 PV pierde; tras 6 turnos sin cruzar gana el goblin (no hay empates).

### Tarea 2.2 – Mitad "de adentro" del algoritmo → `minimax.py`, función `valor_accion(estado, accion)`
- Llama a `resultados(estado, accion)` y devuelve `Σ P · valor(s')` (**nodo AZAR**) usando `Fraction`.
- Contador global de **nodos recorridos** (se incrementa en cada llamada a `valor`) y medición de **tiempo** con `time.time()`; función `reiniciar_contadores()`.
- Probar con un caso pequeño a mano (por ejemplo el último turno del ejemplo 3.1: Drenar debe dar +1/2).
- (`valor` la escribe la Persona 1; P2 prueba con una versión provisoria.)

### Tarea 2.3 – Los tres tipos de PNJ y el simulador → `pnjs.py`
- **PNJ minimax:** usa `mejor_accion` de P1.
- **PNJ voraz:** solo mira el efecto inmediato (ej. elige la acción con mayor valor esperado de daño / mejor estado inmediato; sin mirar más turnos).
- **PNJ al azar:** elige una acción legal al azar.
- **Persona simulada:** al azar, voraz, y "minimax" (escoge la acción de **menor** valor, que es lo que hace MIN).
- `jugar_partida(juego, pnj, persona, semilla) -> +1/0/-1`: simulador sin interfaz (los dados se lanzan con `random`, con semilla).

### Tarea 2.4 – Experimentos 2 y 3 y su parte del informe → `experimentos.py`
- **Experimento 2:** minimax vs minimax, ≥10 000 partidas; comprobar que el **promedio de resultados** se acerca al valor del estado inicial (calculado por P1 en el exp. 1, para la opción 1; P2 lo calcula para la opción 2).
- **Experimento 3:** PNJ (minimax, voraz, azar) × persona (azar, voraz), 1 000 partidas por combinación (6 combinaciones). Tabla de victorias/empates/derrotas y explicación de diferencias.
- Informe (para la Opción 2): representación del estado, nodos de azar con probabilidades, árbol a mano de los dos últimos turnos, resultados de exp. 2 y 3.

---

## 4. Por qué es parejo

| | Persona 1 | Persona 2 |
|---|---|---|
| Reglas del juego (25 %) | Opción 1 (más simple: sin tablero) | Opción 2 (más reglas: tablero, distancia) |
| Minimax (55 %) | Parte de afuera: MAX/MIN + elegir acción | Parte de adentro: nodo AZAR + contadores/tiempo |
| Interfaz / experimentos (20 %) | Consola + semilla + exp. 1 | PNJ voraz/azar + simulador + exp. 2 y 3 |
| Informe | Mitad opción 1 | Mitad opción 2 |

P1 tiene las reglas más cortas pero la interfaz; P2 tiene reglas más largas pero un algoritmo más corto. Si ven que alguien va muy cargado, el simulador (2.3) y la consola (1.3) son los que se pueden pasar de uno al otro.

---

## 5. Calendario (hoy 9 dic → entrega 12 dic)

- **9 dic:** contrato común (sección 1) + cada uno empieza sus reglas.
- **10 dic:** reglas terminadas con pruebas pequeñas; `valor` y `valor_accion` listos y juntos.
- **11 dic:** consola, PNJs, experimentos; informe y árboles a mano.
- **12 dic (mañana):** **revisión cruzada**: cada uno le explica al otro su parte, porque en la sustentación **ambos** deben poder explicar **cualquier** parte del código (penalización hasta 0 si no).

Checklist de requisitos del enunciado: solo acciones legales · estado + acción + dado por turno · valor de cada acción, elegida, nodos y tiempo · desempate por orden de tablas · semilla configurable · probabilidades exactas · búsqueda hasta el final sin evaluación ni poda · lógica / IA / interfaz separadas.
