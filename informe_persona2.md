# Informe – Opción 2: Emboscada en el puente (parte de la Persona 2)

Código: carpeta `app/` (`juego_puente.py`, `minimax.py`, `pnjs.py`, `experimentos.py`, `prueba_puente.py`).
Cómo ejecutar: ver la sección 7.

---

## 1. Opción elegida

**Emboscada en el puente.** La exploradora (persona) y el capitán goblin (PNJ) están en un puente de 3 filas × 5 columnas. La exploradora gana si llega a la columna 5; el goblin gana si la mata o si pasan los 6 turnos sin que cruce. No hay empates.
La persona empieza: los turnos 0, 2 y 4 son de ella y los 1, 3 y 5 del PNJ (turno = cuántos turnos ya se jugaron).

## 2. Representación del estado

Un estado es una tupla con nombres (`NamedTuple`), por lo tanto **inmutable**: al explorar el árbol nunca se daña un estado ya visitado, y además puede usarse como llave de un diccionario (lo usa la memoria del minimax).

| Campo | Significado | Valores |
|---|---|---|
| `turno` | Turnos ya jugados | 0 a 6 |
| `fila_e`, `col_e` | Posición de la exploradora | fila 1–3, columna 1–5 |
| `fila_g`, `col_g` | Posición del goblin | fila 1–3, columna 1–4 |
| `pv_e` | Vida de la exploradora | 0 a 7 |
| `pv_g` | Vida del goblin | 0 a 4 |

- **Estado inicial:** `(0, 2, 1, 2, 4, 7, 4)` → E en (2,1) con 7 PV, G en (2,4) con 4 PV.
- **Quién juega:** `turno` par → persona (nodo MIN); impar → PNJ (nodo MAX).
- **Estado final** (`es_final`): la exploradora está en la columna 5, o alguien tiene 0 PV, o `turno = 6`.
- **Utilidad** (siempre desde el PNJ): −1 si la exploradora llegó a la columna 5 o si el goblin murió; +1 si la exploradora murió o se acabaron los turnos sin que cruzara. Valores posibles en la práctica: +1 o −1 (en este juego no hay 0).
- **Acciones legales** (en el orden de la tabla, para el desempate): Moverse arriba, abajo, izquierda, derecha → Correr → Atacar de cerca → Disparar → Esperar.
  Moverse exige casilla del puente y libre (y el goblin no puede entrar a la columna 5); Correr solo la exploradora y exige las 2 casillas de su derecha libres; Atacar exige distancia 1; Disparar exige distancia 2 o 3; Esperar siempre es legal.

## 3. Nodos de azar y sus probabilidades (exactas, con `Fraction`)

| Acción | Dado | Ramas del nodo AZAR |
|---|---|---|
| Moverse / Esperar | ninguno | una sola rama, probabilidad 1 |
| Correr | d6: 3 o más | avanza 2 casillas con **4/6 = 2/3**; avanza 1 con **2/6 = 1/3** |
| Atacar de cerca | d4 | daño 1, 2, 3 o 4, cada uno con **1/4** |
| Disparar | d6: 4 o más | 2 de daño con **3/6 = 1/2**; nada con **1/2** |

**Agrupación:** si dos resultados del dado dejan el mismo estado, se juntan sumando probabilidades. Ejemplo: el goblin tiene 3 PV y es atacado; los daños 3 y 4 lo dejan en 0 PV, y son **una sola rama de 1/2** (la prueba `prueba_puente.py` verifica un caso así). Los PV nunca bajan de 0.

## 4. Cómo calcula el PNJ (mi mitad del algoritmo)

Fórmula del enunciado:

```
V(s) = utilidad(s)                         si s es final
V(s) = máx_a [ Σ_r P(r) · V(s') ]          si juega el PNJ      (MAX)
V(s) = mín_a [ Σ_r P(r) · V(s') ]          si juega la persona  (MIN)
```

- `valor(s)` (parte de afuera, Persona 1) recorre las acciones y toma el máximo o el mínimo.
- `valor_accion(s, a)` (parte de adentro, mía) es el **nodo AZAR**: pide a `resultados` las ramas `(P, s')` y devuelve `Σ P · valor(s')`, con fracciones exactas. No se lanza ningún dado dentro de la búsqueda.
- La búsqueda llega **hasta el final de la partida** (profundidad máxima 6, los nodos de azar no cuentan como profundidad), sin cortes ni función de evaluación.
- **Memoria:** muchos caminos llegan al mismo estado, así que `valor` guarda lo ya calculado. No cambia ningún resultado (el valor de un estado siempre es el mismo) ni recorta la búsqueda; solo evita repetir trabajo. El contador de nodos suma el tamaño del subárbol guardado, de modo que informa los nodos del árbol completo.
- Desempate: si dos acciones valen lo mismo, el PNJ escoge la **primera** según el orden de la tabla (comparación `>` estricta).

## 5. Árbol de los dos últimos turnos de una partida real, calculado a mano

**Partida real:** minimax contra minimax con semilla 9 (los dados se lanzan con `random.Random(9)`). Hasta el turno 3 la partida fue: Correr (E) → Atacar (G) → Atacar (E) → Atacar (G). Llegamos al **turno 4** con este estado:

```
Turno 4/6 | Exploradora PV 1 | Goblin PV 3
     1  2  3  4  5
  1  .  .  .  .  S
  2  .  .  E  G  S
  3  .  .  .  .  S
```

Estado: `(4, 2,3, 2,4, 1, 3)`. Quedan dos turnos: el 4 (persona, **MIN**) y el 5 (PNJ, **MAX**). Utilidad: +1 gana el PNJ, −1 gana la exploradora.

### Turno 5 (PNJ, MAX) – lo que importa saber

Después del turno 5 la partida termina (`turno = 6`). La exploradora tiene 1 PV y ya no volverá a jugar; si el goblin sigue vivo al terminar el turno 5, **gana por turnos (+1)**, haga lo que haga. Y si la exploradora llegara a morir, también +1. Por eso:
- si el goblin está vivo al llegar al turno 5, **todas** sus acciones valen +1 y el nodo MAX vale **+1**;
- si el goblin murió en el turno 4, la partida ya terminó y vale **−1**.

### Turno 4 (persona, MIN) – las cinco acciones legales

Acciones legales de la exploradora: Moverse arriba, Moverse abajo, Moverse izquierda, Atacar de cerca, Esperar. (Moverse derecha no, está el goblin; Correr no, el goblin bloquea la casilla (2,4); Disparar no, distancia 1.)

Las flechas gruesas marcan la partida con semilla `9`. El rombo representa
la tirada del d4. Las cuatro acciones sin dado llevan a estados distintos,
pero se agrupan porque todos tienen el mismo valor para MAX.

```mermaid
flowchart TD
    MIN4["Turno 4 · MIN · Exploradora<br/>E: 1 PV · G: 3 PV · V = 0"]
    MIN4 --> ARR["Moverse arriba"]
    MIN4 --> ABA["Moverse abajo"]
    MIN4 --> IZQ["Moverse izquierda"]
    MIN4 --> ESP["Esperar"]
    MIN4 ==>|"Atacar de cerca"| DADO{"Azar · d4<br/>V = 0"}

    ARR --> MAX3["Turno 5 · MAX · Goblin<br/>G: 3 PV · V = +1 en cada estado"]
    ABA --> MAX3
    IZQ --> MAX3
    ESP --> MAX3

    DADO ==>|"Daño 1 · 1/4"| MAX2["Turno 5 · MAX · Goblin<br/>G: 2 PV · V = +1"]
    DADO -->|"Daño 2 · 1/4"| MAX1["Turno 5 · MAX · Goblin<br/>G: 1 PV · V = +1"]
    DADO -->|"Daño 3 o 4 · 1/2"| GANA_E(["G: 0 PV · Sin turno 5<br/>Gana la exploradora · utilidad −1"])

    MAX2 ==>|"Moverse arriba · desempate"| GANA_G(["E: 1 PV · G: 2 PV<br/>Gana el goblin por turnos · utilidad +1"])
    MAX2 --> OTRAS["Moverse abajo, Atacar de cerca o Esperar<br/>Utilidad +1 en cada caso"]
    MAX1 --> VICTORIA1(["Cualquier acción legal<br/>Gana el goblin · utilidad +1"])
    MAX3 --> VICTORIA3(["Cualquier acción legal<br/>Gana el goblin · utilidad +1"])
```

**E** = exploradora; **G** = goblin; **V** = valor esperado para el goblin.
El ataque vale `1/4 · (+1) + 1/4 · (+1) + 1/2 · (−1) = 0`. MIN elige ese
`0` frente al `+1` de las otras cuatro acciones.

**Valor del estado del turno 4 = 0** (el programa también da 0). Es la única acción con la que la exploradora puede ganar: matar al goblin ya (probabilidad 1/2). Cualquier otra cosa le regala la partida por turnos.

Detalle de un nodo MAX para comprobar la regla del desempate: tras Atacar con daño 1, el goblin queda con 2 PV, está en (2,4) y la exploradora en (2,3), con 1 PV. Acciones legales del PNJ: Moverse arriba, Moverse abajo, Atacar de cerca, Esperar (Moverse izquierda no: ocupada; Moverse derecha no: columna 5 prohibida al goblin; no hay Correr para el goblin). Todas valen +1 (si ataca, con d4 la deja en 0 PV con probabilidad 1: gana el goblin; si no ataca, gana por turnos). Como empatan, **escoge la primera: Moverse arriba**. Es lo que ocurrió en la partida real.

**Lo que pasó en la partida real:** la exploradora atacó; el dado dio daño 1 (goblin a 2 PV); el PNJ escogió Moverse arriba (la primera de las acciones empatadas en +1). Terminó el turno 6 con la exploradora viva en (2,3), el goblin en (1,4), PV 1 contra 2, y **ganó el goblin por turnos (+1)**.

## 6. Resultados de los experimentos y conclusiones

### Experimento 1 – valor del estado inicial

Valor del estado inicial: **−19/576 ≈ −0.033**. Valor de cada primera acción de la persona (desde el PNJ; menor = mejor para la persona):

| Primera acción | Valor | Lectura |
|---|---|---|
| **Correr** | **−19/576 ≈ −0.033** | la mejor para la exploradora |
| Disparar | 2/9 ≈ +0.222 | favorece al goblin |
| Moverse derecha | 1/2 = +0.500 | favorece al goblin |
| Moverse arriba / abajo / Esperar | 2/3 ≈ +0.667 | claramente peor |

**¿Qué le conviene hacer a la exploradora?** Correr: es la única acción que mantiene el juego equilibrado; todas las demás regalan ventaja al goblin. **¿Quién tiene ventaja?** Con juego perfecto de ambos, una ventaja **muy pequeña para la exploradora** (valor ligeramente negativo para el PNJ): la partida está casi igualada.

### Experimento 2 – minimax contra minimax, 10 000 partidas (semillas 0 a 9999)

| Gana PNJ | Empates | Gana persona | Promedio de resultados | Valor del estado inicial |
|---|---|---|---|---|
| 4786 | 0 | 5214 | −0.0428 | −0.0330 |

La diferencia es **0.0098**. Como cada resultado es +1 o −1 (desviación típica ≈ 1), el error típico del promedio de 10 000 partidas es 1/√10000 = 0.01; la diferencia está dentro de ese error. **Conclusión:** el promedio se acerca al valor del estado inicial, que es lo que debe pasar si el minimax calcula bien el valor esperado.

### Experimento 3 – 3 PNJ × 2 personas simuladas, 1000 partidas por combinación

| PNJ | Persona | Victorias PNJ | Empates | Derrotas PNJ |
|---|---|---|---|---|
| minimax | azar | 981 | 0 | 19 |
| minimax | voraz | 477 | 0 | 523 |
| voraz | azar | 963 | 0 | 37 |
| voraz | voraz | 419 | 0 | 581 |
| azar | azar | 954 | 0 | 46 |
| azar | voraz | 185 | 0 | 815 |

(En 1000 partidas el error típico de un porcentaje es ≈ 1.6 puntos, así que diferencias de 2 o 3 puntos entre filas cercanas no son concluyentes.)

**Conclusiones:**
1. Contra una persona **al azar**, los tres PNJ ganan más del 95 %: la persona al azar elige sus acciones sin objetivo (según el experimento 1, casi todas las primeras jugadas distintas de Correr favorecen al goblin), así que pierde casi siempre sin importar qué tan bien juegue el PNJ. Aquí no se distingue un PNJ bueno de uno malo.
2. Contra una persona **voraz** sí se nota la calidad del PNJ: minimax gana **47.7 %**, voraz **41.9 %** y al azar **18.5 %**. El orden minimax > voraz > azar es el esperado.
3. El minimax contra la persona voraz (47.7 %) queda casi igual que contra otro minimax en el experimento 2 (47.9 %): la persona voraz juega casi tan bien como la óptima en este juego (Correr es muy fuerte en la primera jugada). Esa cercanía debe leerse con cuidado: la persona voraz depende de cómo se defina `ventaja` (diferencia de vida más las columnas que le faltan a la exploradora), una elección del equipo.
4. Ningún PNJ pasa de ~48 % contra la persona voraz porque el valor del juego (−0.033) ya favorece ligeramente a la exploradora: ni un jugador perfecto puede ganar siempre si el juego está igualado.

## 7. Cómo ejecutar

```bash
cd "Proyect 2/app"
python3 prueba_puente.py              # pruebas de las reglas
python3 experimentos.py puente 1      # experimento 1
python3 experimentos.py puente 2      # experimento 2 (10 000 partidas, ~3 s)
python3 experimentos.py puente 3      # experimento 3 (6 000 partidas, ~1 s)
python3 experimentos.py puente todos  # los tres
```

## 8. Preguntas probables en la sustentación (repasar con la Persona 1)

1. **¿Por qué la búsqueda llega siempre hasta el final?** Porque el juego dura máximo 6 turnos y el árbol es pequeño; así el valor de cada nodo es exacto y no hace falta función de evaluación.
2. **¿Qué es un nodo de azar y cómo se calcula?** Es el dado; su valor es la suma de probabilidad × valor de cada hijo (`valor_accion`).
3. **¿Por qué no se estiman las probabilidades lanzando dados?** Porque el enunciado exige probabilidades exactas; usamos `Fraction`. Los dados con `random` solo se lanzan al jugar una partida de verdad.
4. **¿Qué hace la memoria y por qué no es una poda?** Guarda el valor de estados ya calculados; no descarta ninguna rama, el resultado es idéntico.
5. **¿Cómo se desempata?** Se toma la primera acción de la tabla (comparación `>` estricta).
6. **¿Por qué el goblin gana si pasan los 6 turnos?** Es una regla del juego; por eso la utilidad en un estado final por turnos es +1 y no 0.
7. **¿Qué significa un valor de −19/576?** Es la probabilidad ponderada: el PNJ gana ligeramente menos de la mitad de las veces con juego perfecto (≈ 48.4 % de victorias del PNJ, 51.6 % de la exploradora).
