"""Interfaz gráfica Tkinter para los dos juegos del proyecto.

Ejecución desde la raíz del proyecto:
    python interfaz_tkinter.py

La interfaz utiliza el contrato común de ``juego_cripta`` y ``juego_puente``.
La búsqueda minimax y las reglas permanecen en sus módulos originales.
"""
import importlib
import io
from pathlib import Path
import queue
import random
import sys
import subprocess
import threading
import time
from contextlib import redirect_stdout


def _usar_python_con_tk_disponible():
    """Relanza la interfaz con una instalación de Python que incluya Tcl/Tk.

    Algunas instalaciones de Python 3.13 pueden conservar ``tkinter`` pero no
    sus archivos Tcl/Tk. En ese caso se usa Python 3.12, si está instalado,
    porque es compatible con este proyecto y contiene ``init.tcl``.
    """
    if sys.platform != "win32" or sys.version_info[:2] != (3, 13):
        return

    instalaciones = Path(sys.base_prefix).parent
    candidatos = (
        instalaciones / "Python312" / "python.exe",
        instalaciones / "Python311" / "python.exe",
    )
    # En este caso Python 3.13 tiene archivos Tcl, pero sus DLL no son
    # compatibles con tkinter. Preferimos la instalación completa de 3.12.
    tcl_faltante = True

    if tcl_faltante:
        for candidato in candidatos:
            init_tcl = candidato.parent / "tcl" / "tcl8.6" / "init.tcl"
            if candidato.is_file() and init_tcl.is_file():
                codigo = subprocess.call([str(candidato), __file__, *sys.argv[1:]])
                raise SystemExit(codigo)

        raise RuntimeError(
            "La instalación de Python 3.13 no contiene Tcl/Tk (init.tcl). "
            "Instala o repara Python incluyendo Tcl/Tk, o instala Python 3.12."
        )


_usar_python_con_tk_disponible()

import tkinter as tk
from tkinter import messagebox, ttk


# Permite ejecutar este archivo desde la raíz y desde la carpeta app.
APP_DIR = Path(__file__).resolve().parent
app_path = str(APP_DIR / "app")
if app_path not in sys.path:
    sys.path.insert(0, app_path)

import minimax
from pnjs import sortear


JUEGOS = {
    "cripta": {
        "modulo": "juego_cripta",
        "nombre": "La cripta del nigromante",
        "persona": "Paladín",
        "pnj": "Nigromante",
        "campos_vida": ("pv_paladin", "pv_nigromante"),
    },
    "puente": {
        "modulo": "juego_puente",
        "nombre": "Emboscada en el puente",
        "persona": "Exploradora",
        "pnj": "Goblin",
        "campos_vida": ("pv_e", "pv_g"),
    },
}


class InterfazTkinter:
    """Controlador de las pantallas de selección y de partida."""

    def __init__(self, raiz):
        self.raiz = raiz
        self.raiz.title("Minimax con decisiones aleatorias")
        self.raiz.geometry("900x680")
        self.raiz.minsize(760, 560)

        self.juego = None
        self.nombre_juego = None
        self.estado = None
        self.rng = None
        self.botones_acciones = []
        self.botones_laboratorio = []
        self.resultado_laboratorio = queue.Queue()

        self.mostrar_seleccion()

    def limpiar(self):
        for widget in self.raiz.winfo_children():
            widget.destroy()

    def mostrar_seleccion(self):
        self.limpiar()
        self.raiz.title("Seleccionar juego")

        contenedor = ttk.Frame(self.raiz, padding=35)
        contenedor.pack(expand=True)

        ttk.Label(
            contenedor,
            text="Minimax con decisiones aleatorias",
            font=("Segoe UI", 20, "bold"),
        ).pack(pady=(0, 8))
        ttk.Label(
            contenedor,
            text="Escoge el juego que deseas jugar contra el PNJ minimax",
            font=("Segoe UI", 11),
        ).pack(pady=(0, 25))

        self.opcion_juego = tk.StringVar(value="cripta")
        for clave, datos in JUEGOS.items():
            ttk.Radiobutton(
                contenedor,
                text=datos["nombre"],
                variable=self.opcion_juego,
                value=clave,
            ).pack(anchor="w", pady=6)

        semilla_frame = ttk.Frame(contenedor)
        semilla_frame.pack(fill="x", pady=(25, 10))
        ttk.Label(semilla_frame, text="Semilla:").pack(side="left")
        self.entrada_semilla = ttk.Entry(semilla_frame, width=18)
        self.entrada_semilla.insert(0, "9")
        self.entrada_semilla.pack(side="left", padx=10)

        ttk.Button(
            contenedor,
            text="Iniciar partida",
            command=self.iniciar_partida,
        ).pack(pady=20, ipadx=20, ipady=5)

        ttk.Button(
            contenedor,
            text="Laboratorio",
            command=self.mostrar_laboratorio,
        ).pack(pady=(0, 8), ipadx=28, ipady=5)

    def mostrar_laboratorio(self):
        """Muestra el menú de análisis de los experimentos del proyecto."""
        self.limpiar()
        self.raiz.title("Laboratorio de experimentos")

        contenedor = ttk.Frame(self.raiz, padding=30)
        contenedor.pack(fill="both", expand=True)
        contenedor.columnconfigure(0, weight=1)
        contenedor.rowconfigure(2, weight=1)

        ttk.Label(
            contenedor,
            text="Laboratorio",
            font=("Segoe UI", 20, "bold"),
        ).grid(row=0, column=0, pady=(0, 5))
        ttk.Label(
            contenedor,
            text="Resultados de los experimentos para Cripta y Puente",
            font=("Segoe UI", 11),
        ).grid(row=1, column=0, pady=(0, 18))

        opciones = ttk.Frame(contenedor)
        opciones.grid(row=2, column=0, sticky="nsew")
        opciones.columnconfigure(0, weight=1)
        opciones.rowconfigure(0, weight=1)

        self.texto_laboratorio = tk.Text(
            opciones,
            wrap="none",
            state="disabled",
            font=("Consolas", 10),
        )
        self.texto_laboratorio.grid(row=0, column=0, sticky="nsew")
        barra = ttk.Scrollbar(opciones, orient="vertical", command=self.texto_laboratorio.yview)
        barra.grid(row=0, column=1, sticky="ns")
        self.texto_laboratorio.configure(yscrollcommand=barra.set)

        botones = ttk.Frame(contenedor)
        botones.grid(row=3, column=0, sticky="ew", pady=(15, 0))
        self.botones_laboratorio = []
        opciones_laboratorio = (
            ("Estadísticas iniciales", "1"),
            ("Estadísticas Minimax 10000", "2"),
            ("PNJ Minimax vs Voraz vs Azar", "3"),
        )
        for texto, experimento in opciones_laboratorio:
            boton = ttk.Button(
                botones,
                text=texto,
                command=lambda experimento=experimento: self.ejecutar_laboratorio(experimento),
            )
            boton.pack(side="left", padx=4, expand=True, fill="x")
            self.botones_laboratorio.append(boton)

        ttk.Button(
            contenedor,
            text="Volver al menú principal",
            command=self.mostrar_seleccion,
        ).grid(row=4, column=0, pady=(12, 0))

        self.escribir_laboratorio(
            "Selecciona un experimento para ejecutarlo sobre ambos juegos.\n"
        )

    def escribir_laboratorio(self, texto):
        self.texto_laboratorio.config(state="normal")
        self.texto_laboratorio.delete("1.0", "end")
        self.texto_laboratorio.insert("1.0", texto)
        self.texto_laboratorio.config(state="disabled")

    def ejecutar_laboratorio(self, experimento):
        """Ejecuta un experimento sin bloquear la ventana de Tkinter."""
        for boton in self.botones_laboratorio:
            boton.config(state="disabled")
        self.escribir_laboratorio(
            "Calculando resultados para Cripta y Puente...\n"
            "Este proceso puede tardar unos segundos.\n"
        )
        trabajador = threading.Thread(
            target=self._calcular_laboratorio,
            args=(experimento,),
            daemon=True,
        )
        trabajador.start()
        self.raiz.after(100, self._revisar_laboratorio)

    def _calcular_laboratorio(self, experimento):
        """Captura la salida del módulo de experimentos para mostrarla en Tkinter."""
        try:
            import experimentos

            salida = io.StringIO()
            with redirect_stdout(salida):
                for nombre in ("cripta", "puente"):
                    juego = importlib.import_module("juego_" + nombre)
                    etiqueta = experimentos.etiqueta_juego(juego).upper()
                    print("\\n" + "=" * 72)
                    print(f"RESULTADOS SEPARADOS: {etiqueta}")
                    print("=" * 72)
                    if experimento == "1":
                        experimentos.experimento_1(juego)
                    elif experimento == "2":
                        experimentos.experimento_2(juego, partidas=10000)
                    else:
                        experimentos.experimento_3(juego)
            self.resultado_laboratorio.put((True, salida.getvalue()))
        except Exception as error:
            self.resultado_laboratorio.put((False, f"No se pudo ejecutar el experimento:\n{error}"))

    def _revisar_laboratorio(self):
        try:
            correcto, resultado = self.resultado_laboratorio.get_nowait()
        except queue.Empty:
            self.raiz.after(100, self._revisar_laboratorio)
            return

        self.escribir_laboratorio(resultado)
        for boton in self.botones_laboratorio:
            boton.config(state="normal")

    def iniciar_partida(self):
        try:
            semilla = int(self.entrada_semilla.get())
        except ValueError:
            messagebox.showerror("Semilla inválida", "La semilla debe ser un número entero.")
            return

        self.nombre_juego = self.opcion_juego.get()
        datos = JUEGOS[self.nombre_juego]
        self.juego = importlib.import_module(datos["modulo"])
        self.estado = self.juego.estado_inicial()
        self.rng = random.Random(semilla)
        self.mostrar_partida()

    def mostrar_partida(self):
        self.limpiar()
        datos = JUEGOS[self.nombre_juego]
        self.raiz.title(datos["nombre"])

        principal = ttk.Frame(self.raiz, padding=15)
        principal.pack(fill="both", expand=True)
        principal.columnconfigure(0, weight=1)
        principal.columnconfigure(1, weight=1)
        principal.rowconfigure(2, weight=1)

        vida = ttk.LabelFrame(principal, text="Puntos de vida", padding=(8, 2))
        vida.grid(row=0, column=1, rowspan=2, sticky="ew", padx=(12, 0), pady=(0, 5))
        estado_inicial = self.juego.estado_inicial()
        estilo = ttk.Style(self.raiz)
        estilo.configure("Vida.Horizontal.TProgressbar", thickness=18)
        self.barras_vida = {}
        for columna, (campo, titulo) in enumerate(zip(datos["campos_vida"], ("Jugador", "Enemigo"))):
            vida.columnconfigure(columna, weight=1)
            etiqueta = ttk.Label(vida, anchor="center", width=19)
            etiqueta.grid(row=0, column=columna, sticky="ew", padx=4)
            barra = ttk.Progressbar(
                vida,
                mode="determinate",
                maximum=getattr(estado_inicial, campo),
                value=getattr(estado_inicial, campo),
                style="Vida.Horizontal.TProgressbar",
            )
            barra.grid(row=1, column=columna, sticky="ew", padx=4, pady=(2, 0))
            self.barras_vida[campo] = (titulo, etiqueta, barra)

        ttk.Label(
            principal,
            text=datos["nombre"],
            font=("Segoe UI", 18, "bold"),
        ).grid(row=0, column=0, sticky="w")

        self.etiqueta_turno = ttk.Label(principal, font=("Segoe UI", 12, "bold"))
        self.etiqueta_turno.grid(row=1, column=0, sticky="w", pady=(8, 5))

        contenido = ttk.PanedWindow(principal, orient="horizontal")
        contenido.grid(row=2, column=0, columnspan=2, sticky="nsew")

        izquierda = ttk.Frame(contenido, padding=(0, 0, 10, 0))
        derecha = ttk.Frame(contenido, padding=(10, 0, 0, 0))
        contenido.add(izquierda, weight=3)
        contenido.add(derecha, weight=2)

        self.canvas_puente = None
        if self.nombre_juego == "puente":
            self.canvas_puente = tk.Canvas(
                izquierda,
                height=300,
                bg="#F7F9FA",
                highlightthickness=0,
            )
            self.canvas_puente.pack(fill="x", pady=(0, 10))

        self.etiqueta_estado = tk.Text(izquierda, height=12, wrap="none", state="disabled")
        self.etiqueta_estado.pack(fill="both", expand=True)

        ttk.Label(derecha, text="Registro de la partida", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.registro = tk.Text(derecha, width=42, wrap="word", state="disabled")
        self.registro.pack(fill="both", expand=True, pady=(5, 0))

        panel_turno = ttk.Frame(principal)
        panel_turno.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        panel_turno.columnconfigure(0, weight=1)

        self.marco_acciones = ttk.LabelFrame(panel_turno, text="Acciones del jugador", padding=10)
        self.marco_acciones.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        dados = ttk.LabelFrame(panel_turno, text="Resultado de los dados", padding=10)
        dados.grid(row=0, column=1, sticky="ns")
        self.etiquetas_dados = {}
        for columna, (bando, titulo) in enumerate((("PERSONA", "Jugador"), ("PNJ", "Enemigo"))):
            ttk.Label(dados, text=titulo).grid(row=0, column=columna)
            resultado = ttk.Label(
                dados, text="—", font=("Segoe UI", 20, "bold"), width=9, anchor="center"
            )
            resultado.grid(row=1, column=columna, padx=4)
            self.etiquetas_dados[bando] = resultado

        controles = ttk.Frame(principal)
        controles.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        ttk.Button(controles, text="Volver al menú", command=self.mostrar_seleccion).pack(side="left")
        self.boton_nueva = ttk.Button(controles, text="Nueva partida", command=self.mostrar_seleccion)
        self.boton_nueva.pack(side="right")

        self.actualizar_pantalla()

    def actualizar_pantalla(self):
        if self.estado is None:
            return

        quien = self.juego.quien_juega(self.estado)
        datos = JUEGOS[self.nombre_juego]
        personaje = datos["persona"] if quien == "PERSONA" else datos["pnj"]
        nodo = "MIN" if quien == "PERSONA" else "MAX"
        turno_visible = min(self.estado.turno + 1, self.juego.MAX_TURNOS)
        self.etiqueta_turno.config(
            text=f"({nodo}) Turno {turno_visible}/{self.juego.MAX_TURNOS} | {personaje}"
        )

        for campo, (titulo, etiqueta, barra) in self.barras_vida.items():
            puntos = getattr(self.estado, campo)
            maximo = int(barra["maximum"])
            barra.config(value=puntos)
            etiqueta.config(text=f"{titulo}: {puntos}/{maximo} PV")

        self.etiqueta_estado.config(state="normal")
        self.etiqueta_estado.delete("1.0", "end")
        self.etiqueta_estado.insert("1.0", self.juego.texto_estado(self.estado))
        self.etiqueta_estado.config(state="disabled")

        if self.nombre_juego == "puente":
            self.dibujar_cuadricula_puente()

        for widget in self.marco_acciones.winfo_children():
            widget.destroy()
        self.botones_acciones.clear()

        if self.juego.es_final(self.estado):
            self.mostrar_final()
        elif quien == "PERSONA":
            acciones = self.juego.acciones_legales(self.estado)
            for indice, accion in enumerate(acciones):
                boton = ttk.Button(
                    self.marco_acciones,
                    text=accion,
                    command=lambda accion=accion: self.turno_persona(accion),
                )
                fila, columna = divmod(indice, 2)
                boton.grid(row=fila, column=columna, sticky="ew", padx=4, pady=3)
                self.botones_acciones.append(boton)
        else:
            ttk.Label(self.marco_acciones, text="El PNJ está calculando su jugada...").pack(anchor="w")
            self.raiz.after(100, self.turno_pnj)

    def dibujar_cuadricula_puente(self):
        """Dibuja el tablero del puente con fichas circulares.

        La Exploradora se representa en verde y el Goblin en rojo. Las
        posiciones del modelo son 1-based, por eso se convierten a píxeles
        únicamente en esta capa visual.
        """
        if self.canvas_puente is None:
            return

        filas = self.juego.FILAS
        columnas = self.juego.COLUMNAS
        tamano = 76
        margen_x = 28
        margen_y = 34
        ancho = margen_x * 2 + columnas * tamano
        alto = margen_y + filas * tamano + 38

        self.canvas_puente.configure(width=ancho, height=alto)
        self.canvas_puente.delete("all")

        self.canvas_puente.create_text(
            ancho / 2,
            14,
            text="PUENTE · posición de los combatientes",
            fill="#34495E",
            font=("Segoe UI", 11, "bold"),
        )

        for fila in range(1, filas + 1):
            for columna in range(1, columnas + 1):
                x1 = margen_x + (columna - 1) * tamano
                y1 = margen_y + (fila - 1) * tamano
                x2 = x1 + tamano
                y2 = y1 + tamano
                es_salida = columna == columnas
                color_celda = "#D5F5E3" if es_salida else "#EAF2F8"
                borde = "#27AE60" if es_salida else "#AAB7B8"

                self.canvas_puente.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=color_celda,
                    outline=borde,
                    width=2,
                )
                self.canvas_puente.create_text(
                    x1 + tamano / 2,
                    y1 + 13,
                    text="SALIDA" if es_salida else str(columna),
                    fill="#1B4D3E" if es_salida else "#7B8788",
                    font=("Segoe UI", 8, "bold"),
                )

        fichas = (
            (self.estado.fila_e, self.estado.col_e, "E", "#2ECC71", "Exploradora"),
            (self.estado.fila_g, self.estado.col_g, "G", "#E74C3C", "Goblin"),
        )
        radio = tamano * 0.28
        for fila, columna, letra, color, _ in fichas:
            centro_x = margen_x + (columna - 1) * tamano + tamano / 2
            centro_y = margen_y + (fila - 1) * tamano + tamano / 2 + 5
            self.canvas_puente.create_oval(
                centro_x - radio,
                centro_y - radio,
                centro_x + radio,
                centro_y + radio,
                fill=color,
                outline="#FFFFFF",
                width=3,
            )
            self.canvas_puente.create_text(
                centro_x,
                centro_y,
                text=letra,
                fill="#FFFFFF",
                font=("Segoe UI", 16, "bold"),
            )

        leyenda_y = margen_y + filas * tamano + 20
        self.canvas_puente.create_oval(
            margen_x,
            leyenda_y - 8,
            margen_x + 16,
            leyenda_y + 8,
            fill="#2ECC71",
            outline="#FFFFFF",
            width=2,
        )
        self.canvas_puente.create_text(
            margen_x + 25,
            leyenda_y,
            text="Exploradora",
            anchor="w",
            fill="#34495E",
            font=("Segoe UI", 9),
        )
        segunda_leyenda_x = margen_x + 145
        self.canvas_puente.create_oval(
            segunda_leyenda_x,
            leyenda_y - 8,
            segunda_leyenda_x + 16,
            leyenda_y + 8,
            fill="#E74C3C",
            outline="#FFFFFF",
            width=2,
        )
        self.canvas_puente.create_text(
            segunda_leyenda_x + 25,
            leyenda_y,
            text="Goblin",
            anchor="w",
            fill="#34495E",
            font=("Segoe UI", 9),
        )

    def registrar(self, texto):
        self.registro.config(state="normal")
        self.registro.insert("end", texto + "\n")
        self.registro.see("end")
        self.registro.config(state="disabled")

    def ejecutar_accion(self, accion):
        quien = self.juego.quien_juega(self.estado)
        caras = tuple(self.juego.caras_dado(accion))
        if caras:
            cara = self.rng.choice(caras)
            siguiente = self.juego.resultado_dado(self.estado, accion, cara)
            tipo = "d4" if len(caras) == 4 else "d6"
            muestra = f"{tipo} = {cara}"
        else:
            siguiente = sortear(self.juego.resultados(self.estado, accion), self.rng)
            muestra = "sin dado"
        anterior = self.estado
        self.estado = siguiente
        self.etiquetas_dados[quien].config(text=muestra)
        return anterior, muestra

    def describir_resultado(self, antes, despues, accion):
        if hasattr(antes, "pv_paladin"):
            dano_p = antes.pv_paladin - despues.pv_paladin
            dano_n = antes.pv_nigromante - despues.pv_nigromante
            if accion in ("Espada", "Rayo", "Golpe sagrado", "Maldición", "Drenar vida"):
                return f"daño real: paladín {dano_p}, nigromante {dano_n}"
            if accion == "Poción":
                return f"el paladín recuperó {despues.pv_paladin - antes.pv_paladin} PV"
            if accion == "Escudo":
                return "escudo activado"
        else:
            dano_e = antes.pv_e - despues.pv_e
            dano_g = antes.pv_g - despues.pv_g
            if accion in ("Atacar de cerca", "Disparar"):
                return f"daño real: exploradora {dano_e}, goblin {dano_g}"
            if accion == "Correr" or accion.startswith("Moverse"):
                return "posición actualizada"
        return "sin efecto"

    def turno_persona(self, accion):
        for boton in self.botones_acciones:
            boton.config(state="disabled")
        antes, muestra = self.ejecutar_accion(accion)
        self.registrar(f"Persona: {accion} | {muestra} | {self.describir_resultado(antes, self.estado, accion)}")
        self.actualizar_pantalla()

    def turno_pnj(self):
        if self.juego.es_final(self.estado) or self.juego.quien_juega(self.estado) != "PNJ":
            return
        minimax.reiniciar_contadores()
        inicio = time.time()
        acciones = self.juego.acciones_legales(self.estado)
        valores = [(accion, minimax.valor_accion(self.juego, self.estado, accion)) for accion in acciones]
        accion = minimax.mejor_accion(self.juego, self.estado)
        antes, muestra = self.ejecutar_accion(accion)
        detalle = ", ".join(f"{nombre}={valor}" for nombre, valor in valores)
        self.registrar(
            f"PNJ: {accion} | {muestra} | {self.describir_resultado(antes, self.estado, accion)}\n"
            f"Valores: {detalle}\n"
            f"Nodos: {minimax.nodos_recorridos()} | Tiempo: {time.time() - inicio:.4f} s"
        )
        self.actualizar_pantalla()

    def mostrar_final(self):
        resultado = self.juego.utilidad(self.estado)
        datos = JUEGOS[self.nombre_juego]
        if resultado == 1:
            texto = f"Gana el {datos['pnj']}"
        elif resultado == -1:
            texto = f"Gana la {datos['persona']}" if self.nombre_juego == "puente" else f"Gana el {datos['persona']}"
        else:
            texto = "Empate"
        self.registrar(f"FIN DE LA PARTIDA: {texto}")
        for boton in self.botones_acciones:
            boton.destroy()
        self.botones_acciones.clear()
        ttk.Label(self.marco_acciones, text=texto, font=("Segoe UI", 12, "bold")).pack(anchor="w")


if __name__ == "__main__":
    root = tk.Tk()
    InterfazTkinter(root)
    root.mainloop()
