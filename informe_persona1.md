# Informe – Opción 1: La cripta del nigromante (parte de la Persona 1)

Código relacionado: carpeta `app/` (`juego_cripta.py`, `minimax.py`, `consola.py`, `experimentos.py` y `prueba_cripta.py`).

---

## 1. Opción elegida

**La cripta del nigromante.** Es un duelo entre el paladín, controlado por la
persona, y el nigromante, controlado por el PNJ. El paladín empieza y los dos
personajes alternan turnos: los turnos pares son de la persona y los impares
del PNJ. La partida dura como máximo seis turnos.

El objetivo es terminar con más puntos de vida. Si alguno llega a 0 PV, pierde
inmediatamente. Si se juegan los seis turnos, gana quien tenga más PV; si los
dos tienen la misma cantidad, hay empate.

## 2. Representación del estado

El estado se representa con `Estado`, una `NamedTuple` inmutable. Esto permite
usar cada estado como llave de la memoria del minimax sin modificar estados
anteriores durante la exploración del árbol.

| Campo | Significado | Valores iniciales |
|---|---|---|
| `turno` | Turnos ya jugados | 0 |
| `pv_paladin` | Vida del paladín | 12 |
| `pv_nigromante` | Vida del nigromante | 11 |
| `escudo_paladin` | Indica si el paladín tiene escudo activo | `False` |
| `escudo_nigromante` | Indica si el nigromante tiene escudo activo | `False` |
| `pocion_usada` | Indica si el paladín ya usó la poción | `False` |
| `drenar_usado` | Indica si el nigromante ya usó Drenar vida | `False` |

El estado inicial es:

```text
(0, 12, 11, False, False, False, False)
```

La utilidad siempre se calcula desde el punto de vista del PNJ:

- `+1`: gana el nigromante.
- `-1`: gana el paladín.
- `0`: empate al terminar el sexto turno.

## 3. Acciones legales

Las acciones se mantienen en el orden de la tabla para resolver empates tomando
la primera acción.

| Personaje | Acciones | Condición |
|---|---|---|
| Paladín (MIN) | Espada | Siempre disponible |
| Paladín (MIN) | Golpe sagrado | Siempre disponible |
| Paladín (MIN) | Escudo | Solo si no tiene escudo activo |
| Paladín (MIN) | Poción | Solo una vez por partida |
| Nigromante (MAX) | Rayo | Siempre disponible |
| Nigromante (MAX) | Maldición | Siempre disponible |
| Nigromante (MAX) | Escudo | Solo si no tiene escudo activo |
| Nigromante (MAX) | Drenar vida | Solo una vez por partida |

El turno par corresponde al paladín y el turno impar al nigromante. El escudo se
consume después de reducir el siguiente daño recibido y reduce 3 puntos de daño,
con un mínimo de 0.

## 4. Nodos de azar y probabilidades exactas

El minimax no lanza dados aleatorios para calcular valores. Cada acción genera
ramas con `Fraction`, y el nodo AZAR calcula la suma de probabilidad por valor
del estado siguiente.

| Acción | Dado | Resultados |
|---|---|---|
| Espada / Rayo | d4 | Daño 1, 2, 3 o 4; cada resultado tiene probabilidad `1/4` |
| Golpe sagrado / Maldición | d6 | Con 4, 5 o 6 hace 6 de daño (`1/2`); con 1, 2 o 3 no hace daño (`1/2`) |
| Poción | d4 + 2 | Recupera 3, 4, 5 o 6 PV; cada resultado tiene probabilidad `1/4` y no supera 12 PV |
| Drenar vida | d4 | Hace daño 1, 2, 3 o 4 y cura al nigromante el daño real causado; cada resultado tiene probabilidad `1/4` y no supera 11 PV |
| Escudo | Ninguno | Una única rama con probabilidad 1 |

Si un escudo reduce el daño, Drenar vida cura únicamente el daño real después
de aplicar la reducción. Si varios resultados dejan el mismo estado, se agrupan
sumando sus probabilidades.

## 5. Cómo calcula el PNJ

El motor implementa la fórmula del enunciado:

```text
V(s) = utilidad(s)                              si s es final
V(s) = max_a [ Σ_r P(r) · V(s') ]               si juega el PNJ (MAX)
V(s) = min_a [ Σ_r P(r) · V(s') ]               si juega la persona (MIN)
```

- `valor_accion` calcula el nodo AZAR: recorre los resultados posibles y suma
  `probabilidad × valor(estado_siguiente)`.
- `valor` calcula el nodo MAX o MIN según quién juegue.
- La búsqueda continúa hasta un estado final; no usa poda alfa-beta ni una
  función de evaluación.
- La memoria evita recalcular estados repetidos, pero no elimina ramas del
  árbol ni cambia el resultado.
- En caso de empate, la comparación estricta `>` conserva la primera acción de
  la lista.

## 6. Árbol de los dos últimos turnos de una partida real

La siguiente partida se simuló con minimax contra minimax y semilla `0`. Al
comenzar el turno 5 se llegó al estado:

```text
Estado = (4, 6, 9, False, False, False, True)
```

Es decir, el paladín tiene 6 PV, el nigromante 9 PV, ninguno tiene escudo, el
paladín todavía conserva la poción y el nigromante ya gastó Drenar vida.

El árbol muestra los valores de todas las acciones consideradas y desarrolla
las ramas de las acciones elegidas. Las flechas gruesas marcan el recorrido de
la partida con semilla `0`; `V` indica el valor esperado.

```mermaid
flowchart TD
    T5["Turno 5 · MIN · Paladín<br/>P: 6 PV · N: 9 PV<br/>V = 1/2"]
    T5 --> Espada["Espada<br/>V = 15/16"]
    T5 ==> Golpe{"Golpe sagrado · azar (d6)<br/>V = 1/2"}
    T5 --> EscudoP["Escudo<br/>V = 1"]
    T5 --> Pocion["Poción<br/>V = 1/2"]

    Golpe ==>|"Éxito · 1/2"| T6Exito["Turno 6 · MAX · Nigromante<br/>P: 6 PV · N: 3 PV<br/>V = 0"]
    Golpe -->|"Fallo · 1/2"| T6Fallo["Turno 6 · MAX · Nigromante<br/>P: 6 PV · N: 9 PV<br/>V = +1"]

    T6Exito --> Rayo["Rayo<br/>V = −1/4"]
    T6Exito ==> Maldicion{"Maldición · azar (d6)<br/>V = 0"}
    T6Exito --> EscudoN["Escudo<br/>V = −1"]
    T6Fallo --> Alternativas["Rayo, Maldición o Escudo<br/>V = +1 para cada acción"]

    Maldicion -->|"Éxito · 1/2"| GanaN(["P: 0 PV · N: 3 PV<br/>Gana el nigromante · utilidad +1"])
    Maldicion ==>|"Fallo · 1/2"| GanaP(["P: 6 PV · N: 3 PV<br/>Gana el paladín · utilidad −1"])
```

**P** = paladín; **N** = nigromante. Las utilidades se expresan desde el
punto de vista del nigromante.

### Turno 5: paladín, nodo MIN

El paladín escoge **Golpe sagrado**, porque MIN busca el valor menor. Poción
también vale `1/2`, pero Golpe sagrado aparece primero en la tabla y gana el
desempate.

El d6 de Golpe sagrado produce dos ramas:

```text
Golpe sagrado
 |
 |-- éxito (1/2): nigromante baja de 9 a 3 PV
 |                 estado = (5, 6, 3, False, False, False, True)
 |
 +-- fallo (1/2): nigromante permanece con 9 PV
                   estado = (5, 6, 9, False, False, False, True)
```

### Turno 6: respuesta del nigromante, nodo MAX

Si Golpe sagrado tuvo éxito, las acciones legales del nigromante tienen estos
valores:

| Acción | Valor esperado |
|---|---:|
| Rayo | `-1/4` |
| Maldición | `0` |
| Escudo | `-1` |

El nigromante escoge **Maldición**, con valor `0`. Su d6 tiene estas ramas:

```text
Maldición, nigromante 3 PV y paladín 6 PV
 |
 |-- éxito (1/2): paladín llega a 0 PV -> utilidad +1
 +-- fallo (1/2): paladín queda con 6 PV frente a 3 -> utilidad -1

Valor = 1/2 · (+1) + 1/2 · (-1) = 0
```

En la partida real el d6 de Maldición falló, por lo que el estado final fue:

```text
(6, 6, 3, False, False, False, True)
```

El árbol muestra los valores de todas las acciones consideradas y desarrolla
las ramas de las acciones elegidas. Las flechas gruesas marcan el recorrido de
la partida con semilla `0`; `V` indica el valor esperado.

```mermaid
flowchart TD
    T5["Turno 5 · MIN · Paladín<br/>P: 6 PV · N: 9 PV<br/>V = 1/2"]
    T5 --> Espada["Espada<br/>V = 15/16"]
    T5 ==> Golpe{"Golpe sagrado · azar (d6)<br/>V = 1/2"}
    T5 --> EscudoP["Escudo<br/>V = 1"]
    T5 --> Pocion["Poción<br/>V = 1/2"]

    Golpe ==>|"Éxito · 1/2"| T6Exito["Turno 6 · MAX · Nigromante<br/>P: 6 PV · N: 3 PV<br/>V = 0"]
    Golpe -->|"Fallo · 1/2"| T6Fallo["Turno 6 · MAX · Nigromante<br/>P: 6 PV · N: 9 PV<br/>V = +1"]

    T6Exito --> Rayo["Rayo<br/>V = −1/4"]
    T6Exito ==> Maldicion{"Maldición · azar (d6)<br/>V = 0"}
    T6Exito --> EscudoN["Escudo<br/>V = −1"]
    T6Fallo --> Alternativas["Rayo, Maldición o Escudo<br/>V = +1 para cada acción, Gana el nigromante"]


    Maldicion -->|"Éxito · 1/2"| GanaN(["P: 0 PV · N: 3 PV<br/>Gana el nigromante · utilidad +1"])
    Maldicion ==>|"Fallo · 1/2"| GanaP(["P: 6 PV · N: 3 PV<br/>Gana el paladín · utilidad −1"])
```

**P** = paladín; **N** = nigromante. Las utilidades se expresan desde el
punto de vista del nigromante.

El paladín ganó por tener más PV al terminar los seis turnos. La rama de fallo
del primer Golpe sagrado también favorecía al nigromante: con 9 PV contra 6,
cualquiera de sus acciones legales tenía valor `+1` al finalizar el turno 6.

## 7. Experimento 1

Ejecución:

```text
python experimentos.py cripta 1
```

Resultado del estado inicial:

```text
Valor del estado inicial: 27/1024 = 0.0264
```

Valores de las primeras acciones del paladín, vistos desde el nigromante:

| Primera acción | Valor | Interpretación |
|---|---:|---|
| Espada | `89/1024 ≈ +0.0869` | Favorece ligeramente al nigromante |
| Golpe sagrado | `27/1024 ≈ +0.0264` | Mejor opción entre las acciones iniciales |
| Escudo | `59/512 ≈ +0.1152` | Favorece al nigromante |
| Poción | `67/128 ≈ +0.5234` | Muy favorable al nigromante |

Como el valor se expresa desde el punto de vista del nigromante, el paladín
debe escoger la acción con menor valor: **Golpe sagrado**. El valor inicial es
positivo, así que el nigromante tiene una ventaja pequeña con juego perfecto,
aunque la partida está bastante equilibrada.

## 8. Resultados de los experimentos 2 y 3 de la cripta

Aunque la Persona 1 analiza principalmente el experimento 1, el archivo
`experimentos.py` permite ejecutar los tres experimentos para la cripta. Con
semillas de 0 a 9999 se obtuvo:

### Experimento 2 – minimax contra minimax

| Gana PNJ | Empates | Gana persona | Promedio | Valor exacto | Diferencia |
|---:|---:|---:|---:|---:|---:|
| 4792 | 620 | 4588 | `+0.0204` | `+0.0264` | `0.0060` |

El promedio se acerca al valor exacto `27/1024`, como se espera cuando se
simulan muchas partidas con las mismas políticas minimax.

### Experimento 3 – tipos de PNJ contra personas simuladas

Se ejecutaron 1000 partidas por combinación:

| PNJ | Persona | Victorias PNJ | Empates | Derrotas PNJ |
|---|---|---:|---:|---:|
| minimax | azar | 730 | 84 | 186 |
| minimax | voraz | 516 | 56 | 428 |
| voraz | azar | 682 | 75 | 243 |
| voraz | voraz | 496 | 45 | 459 |
| azar | azar | 419 | 89 | 492 |
| azar | voraz | 286 | 55 | 659 |

El PNJ minimax obtiene el mejor desempeño general porque evalúa el árbol
completo. Contra una persona voraz, la diferencia entre minimax y voraz es
menor porque ambos aprovechan acciones que mejoran inmediatamente la vida del
PNJ. El PNJ aleatorio presenta el peor desempeño contra la persona voraz.

## 9. Cómo ejecutar

Desde la carpeta `app/`:

```bash
python prueba_cripta.py
python consola.py 9
python experimentos.py cripta 1
python experimentos.py cripta 2
python experimentos.py cripta 3
python experimentos.py ambos 1      # experimento 1 separado por juego
python experimentos.py ambos todos   # los tres experimentos de ambos juegos
```

La semilla de `consola.py` permite repetir los dados reales de una partida. Las
probabilidades del minimax siguen siendo exactas y no dependen de esa semilla.

## 9. Preguntas probables en la sustentación

1. **¿Por qué el paladín es MIN?** Porque la utilidad se mide desde el punto de
   vista del nigromante y el paladín intenta minimizarla.
2. **¿Por qué el nigromante es MAX?** Porque busca maximizar su probabilidad de
   ganar.
3. **¿Por qué no se lanzan dados dentro del minimax?** Porque el valor esperado
   debe calcularse exactamente con `Fraction`, no estimarse mediante simulación.
4. **¿Qué hace un escudo?** Reduce 3 puntos del siguiente daño y se consume,
   incluso si el daño reducido termina siendo 0.
5. **¿Qué cura Drenar vida?** Cura el daño real causado después de aplicar el
   escudo, sin superar los 11 PV iniciales.
6. **¿Cómo se resuelven los empates?** Se conserva la primera acción en el orden
   de la tabla usando una comparación estricta.
7. **¿Qué significa `27/1024`?** Es el valor esperado exacto del estado inicial
   desde el punto de vista del nigromante; aproximadamente `0.0264`.

