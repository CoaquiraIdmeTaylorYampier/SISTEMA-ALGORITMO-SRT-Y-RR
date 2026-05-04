import collections
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import psutil

class filadatos:
    def __init__(self):
        self.proceso   = ""
        self.llegada   = 0
        self.ejecucion = [0, 0]
        self.inicio    = []
        self.fina      = []
        self.retorno   = 0
        self.espera    = 0
        self.completado = False
        self.enCola    = False

def SRT(archivo):
    tabla = []
    suma  = 0
    try:
        with open(archivo, 'r') as datos:
            for linea in datos:
                partes = linea.split()
                if not partes: continue
                f = filadatos()
                f.proceso      = partes[0]
                f.llegada      = int(partes[1])
                f.ejecucion[0] = int(partes[2])
                f.ejecucion[1] = int(partes[2])
                tabla.append(f)
                suma += f.ejecucion[0]
    except FileNotFoundError:
        return None

    ultimoproceso  = ""
    indiceanterior = -1

    for j in range(suma):
        indiceseleccionado = -1
        minimo_proceso     = 9999
        for i in range(len(tabla)):
            if not tabla[i].completado and tabla[i].llegada <= j:
                if tabla[i].ejecucion[1] < minimo_proceso:
                    minimo_proceso     = tabla[i].ejecucion[1]
                    indiceseleccionado = i
        if indiceseleccionado == -1: continue

        procesoactual = tabla[indiceseleccionado].proceso
        if ultimoproceso != procesoactual:
            if indiceanterior != -1:
                tabla[indiceanterior].fina.append(j)
            tabla[indiceseleccionado].inicio.append(j)

        tabla[indiceseleccionado].ejecucion[1] -= 1
        if tabla[indiceseleccionado].ejecucion[1] == 0:
            tabla[indiceseleccionado].completado = True
        indiceanterior = indiceseleccionado
        ultimoproceso  = procesoactual

    if indiceanterior != -1:
        tabla[indiceanterior].fina.append(suma)

    promediotr = promediote = 0.0
    for i in range(len(tabla)):
        cal1 = tabla[i].fina[-1] - tabla[i].llegada
        promediotr += cal1
        promediote += cal1 - tabla[i].ejecucion[0]

    return tabla, promediotr / len(tabla), promediote / len(tabla)


def RR(archivo, quantum):
    tabla = []
    suma  = 0
    try:
        with open(archivo, 'r') as datos:
            for linea in datos:
                partes = linea.split()
                if not partes: continue
                f = filadatos()
                f.proceso      = partes[0]
                f.llegada      = int(partes[1])
                f.ejecucion[0] = int(partes[2])
                f.ejecucion[1] = int(partes[2])
                tabla.append(f)
                suma += f.ejecucion[0]
    except FileNotFoundError:
        return None

    cola = collections.deque()
    tiempoactual        = 0
    procesoscompletados = 0

    while procesoscompletados < len(tabla):
        for i in range(len(tabla)):
            if not tabla[i].completado and not tabla[i].enCola and tabla[i].llegada <= tiempoactual:
                cola.append(i)
                tabla[i].enCola = True
        if not cola:
            tiempoactual += 1
            continue

        indiceprimero = cola.popleft()
        tabla[indiceprimero].inicio.append(tiempoactual)
        tiempoejecutar = min(quantum, tabla[indiceprimero].ejecucion[1])

        for t in range(tiempoejecutar):
            tiempoactual += 1
            tabla[indiceprimero].ejecucion[1] -= 1
            for i in range(len(tabla)):
                if not tabla[i].completado and not tabla[i].enCola and tabla[i].llegada <= tiempoactual:
                    cola.append(i)
                    tabla[i].enCola = True

        tabla[indiceprimero].fina.append(tiempoactual)
        if tabla[indiceprimero].ejecucion[1] == 0:
            tabla[indiceprimero].completado = True
            procesoscompletados += 1
        else:
            cola.append(indiceprimero)

    promediotr = promediote = 0.0
    for i in range(len(tabla)):
        tr = tabla[i].fina[-1] - tabla[i].llegada
        te = tr - tabla[i].ejecucion[0]
        promediotr += tr
        promediote += te

    return tabla, promediotr / len(tabla), promediote / len(tabla)


BG_DARK      = "#0D1117"
BG_PANEL     = "#161B22"
BG_CARD      = "#1C2128"
BG_INPUT     = "#21262D"
BORDER       = "#30363D"
ACCENT_BLUE  = "#388BFD"
ACCENT_CYAN  = "#39D5E0"
ACCENT_GREEN = "#3FB950"
ACCENT_RED   = "#F85149"
ACCENT_AMBER = "#F0A63A"
TEXT_PRIMARY = "#E6EDF3"
TEXT_SECOND  = "#8B949E"
TEXT_MUTED   = "#484F58"

PROCESS_COLORS = [
    "#388BFD", "#3FB950", "#F0A63A", "#F85149",
    "#BB8EFF", "#39D5E0", "#FF7B72", "#56D364",
    "#D2A8FF", "#79C0FF", "#FFA657", "#FF9492",
]


class MiniMonitor(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG_PANEL, **kwargs)
        self._cpu_val = 0.0
        self._ram_val = 0.0
        self._build()
        import threading
        threading.Thread(target=self._init_cpu, daemon=True).start()
        self.after(1200, self._refresh)

    def _init_cpu(self):
        self._cpu_val = psutil.cpu_percent(interval=1.0)
        self._ram_val = psutil.virtual_memory().percent

    def _measure(self):
        self._cpu_val = psutil.cpu_percent(interval=0.5)
        self._ram_val = psutil.virtual_memory().percent

    def _refresh(self):
        self._lbl_cpu.configure(text=f"{self._cpu_val:.0f}%",
                                  fg=self._color_for(self._cpu_val))
        self._lbl_ram.configure(text=f"{self._ram_val:.0f}%",
                                  fg=self._color_for(self._ram_val))
        import threading
        threading.Thread(target=self._measure, daemon=True).start()
        self.after(1000, self._refresh)

    def _build(self):
        row = tk.Frame(self, bg=BG_PANEL)
        row.pack(fill="x", pady=(4, 4))

        cpu_card = tk.Frame(row, bg=BG_CARD,
                             highlightthickness=1,
                             highlightbackground=ACCENT_BLUE)
        cpu_card.pack(side="left", expand=True, fill="x", padx=(0, 6))

        tk.Label(cpu_card, text="CPU",
                 font=("Courier New", 8, "bold"),
                 bg=BG_CARD, fg=ACCENT_BLUE).pack(pady=(8, 0))

        self._lbl_cpu = tk.Label(cpu_card, text="0%",
                                  font=("Courier New", 22, "bold"),
                                  bg=BG_CARD, fg=TEXT_PRIMARY)
        self._lbl_cpu.pack(pady=(2, 2))

        tk.Label(cpu_card, text="Uso del procesador",
                 font=("Courier New", 7),
                 bg=BG_CARD, fg=TEXT_MUTED).pack(pady=(0, 8))

        ram_card = tk.Frame(row, bg=BG_CARD,
                             highlightthickness=1,
                             highlightbackground=ACCENT_GREEN)
        ram_card.pack(side="left", expand=True, fill="x")

        tk.Label(ram_card, text="MEMORIA",
                 font=("Courier New", 8, "bold"),
                 bg=BG_CARD, fg=ACCENT_GREEN).pack(pady=(8, 0))

        self._lbl_ram = tk.Label(ram_card, text="0%",
                                  font=("Courier New", 22, "bold"),
                                  bg=BG_CARD, fg=TEXT_PRIMARY)
        self._lbl_ram.pack(pady=(2, 2))

        tk.Label(ram_card, text="Uso de la RAM",
                 font=("Courier New", 7),
                 bg=BG_CARD, fg=TEXT_MUTED).pack(pady=(0, 8))

    def _color_for(self, pct):
        """Verde → Ámbar → Rojo según el porcentaje."""
        if pct < 60:
            return ACCENT_GREEN
        elif pct < 85:
            return ACCENT_AMBER
        else:
            return ACCENT_RED

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simuladoraso de RR Y SRT")
        self.geometry("1500x900")
        self.resizable(False, False)
        self.configure(bg=BG_DARK)

        self.archivo_path = tk.StringVar(value="")
        self.algoritmo    = tk.StringVar(value="SRT")
        self.quantum_var  = tk.StringVar(value="2")
        self.resultado    = None
        self._anim_idx    = 0
        self._anim_rows   = []
        self._zoom        = 1.0  

        self._build_ui()

    def _build_ui(self):
      
        hdr = tk.Frame(self, bg=BG_DARK, height=46)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="SIMULADOR DE EXPULSIVAS",
                 font=("Courier New", 15, "bold"),
                 bg=BG_DARK, fg=ACCENT_BLUE).pack(side="left", padx=20, pady=8)
        tk.Label(hdr, text="SRT  ·  Round Robin",
                 font=("Courier New", 9),
                 bg=BG_DARK, fg=TEXT_MUTED).pack(side="left", pady=13)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")


        top = tk.Frame(self, bg=BG_DARK)
        top.pack(fill="both", expand=False, padx=14, pady=(10, 4))
        self._build_left_panel(top)
        self._build_table_panel(top)

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=14)

        gantt_outer = tk.Frame(self, bg=BG_PANEL)
        gantt_outer.pack(fill="both", expand=True, padx=14, pady=(4, 10))
        self._build_gantt_zone(gantt_outer)

    def _build_left_panel(self, parent):
        frame = tk.Frame(parent, bg=BG_PANEL, width=300)
        frame.pack(side="left", fill="y", padx=(0, 10))
        frame.pack_propagate(False)

        self._sec(frame, "⚙  ALGORITMO")
        alg_row = tk.Frame(frame, bg=BG_PANEL)
        alg_row.pack(fill="x", padx=12, pady=(2, 0))

        for alg in ("SRT", "Round Robin"):
            tk.Radiobutton(
                alg_row, text=alg, variable=self.algoritmo, value=alg,
                font=("Courier New", 9, "bold"),
                bg=BG_PANEL, fg=TEXT_PRIMARY,
                activebackground=BG_PANEL, activeforeground=ACCENT_BLUE,
                selectcolor=BG_INPUT, indicatoron=0,
                bd=0, padx=10, pady=4, relief="flat", cursor="hand2",
                width=10, command=self._on_alg_change
            ).pack(side="left", padx=(0, 5), pady=2)

        self.quantum_frame = tk.Frame(alg_row, bg=BG_PANEL)
        tk.Label(self.quantum_frame, text="Q=",
                 font=("Courier New", 9, "bold"),
                 bg=BG_PANEL, fg=ACCENT_AMBER).pack(side="left")
        tk.Entry(self.quantum_frame, textvariable=self.quantum_var,
                 font=("Courier New", 10, "bold"), width=3,
                 bg=BG_INPUT, fg=ACCENT_AMBER, insertbackground=ACCENT_AMBER,
                 bd=0, highlightthickness=1,
                 highlightcolor=ACCENT_AMBER, highlightbackground=BORDER,
                 relief="flat"
                 ).pack(side="left", ipady=3)
    
        self._sec(frame, "📂  ARCHIVO")
        fr = tk.Frame(frame, bg=BG_PANEL)
        fr.pack(fill="x", padx=12, pady=(2, 0))
        self.file_label = tk.Label(
            fr, text="Sin archivo…",
            font=("Courier New", 8), bg=BG_INPUT, fg=TEXT_MUTED,
            anchor="w", width=18, padx=5, pady=4)
        self.file_label.pack(side="left", fill="x", expand=True)
        self._btn(fr, "Buscar", self._browse, ACCENT_BLUE
                  ).pack(side="left", padx=(5, 0))


        tk.Button(frame, text="▶  EJECUTAR",
                  font=("Courier New", 10, "bold"),
                  bg=ACCENT_GREEN, fg="#0D1117",
                  activebackground="#2EA043", activeforeground="#0D1117",
                  bd=0, pady=8, cursor="hand2", relief="flat",
                  command=self._ejecutar
                  ).pack(fill="x", padx=12, pady=10)

        tk.Frame(frame, bg=BORDER, height=1).pack(fill="x", padx=8)

        self._sec(frame, "📊  PROMEDIOS")
        cards = tk.Frame(frame, bg=BG_PANEL)
        cards.pack(fill="x", padx=12, pady=(4, 0))
        self.card_tr = self._card(cards, "T. Retorno", "—")
        self.card_tr.pack(side="left", expand=True, fill="x", padx=(0, 4))
        self.card_te = self._card(cards, "T. Espera", "—")
        self.card_te.pack(side="left", expand=True, fill="x")

        tk.Frame(frame, bg=BORDER, height=1).pack(fill="x", padx=8, pady=(10, 4))

        self.monitor = MiniMonitor(frame)
        self.monitor.pack(fill="x", padx=12, pady=(2, 6))

    def _build_table_panel(self, parent):
        frame = tk.Frame(parent, bg=BG_PANEL)
        frame.pack(side="left", fill="both", expand=True)
        self._sec(frame, "🗂  TABLA DE PROCESOS")

        cols = ("Proceso", "T.Ejecución", "T.Llegada",
                "T.Inicio", "T.Fin", "T.Retorno", "T.Espera")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("C.Treeview",
                        background=BG_CARD, foreground=TEXT_PRIMARY,
                        rowheight=28, fieldbackground=BG_CARD,
                        bordercolor=BORDER, relief="flat",
                        font=("Courier New", 9))
        style.configure("C.Treeview.Heading",
                        background=BG_INPUT, foreground=ACCENT_BLUE,
                        font=("Courier New", 9, "bold"), relief="flat")
        style.map("C.Treeview",
                  background=[("selected", "#1f3249")],
                  foreground=[("selected", TEXT_PRIMARY)])

        wrap = tk.Frame(frame, bg=BG_PANEL)
        wrap.pack(fill="both", expand=True, padx=12, pady=(2, 10))

        self.tree = ttk.Treeview(wrap, columns=cols, show="headings",
                                  style="C.Treeview", height=10)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center",
                              width=95 if c == "Proceso" else 105)

        vsb = ttk.Scrollbar(wrap, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)

    def _build_gantt_zone(self, parent):
        hdr = tk.Frame(parent, bg=BG_PANEL)
        hdr.pack(fill="x", padx=12, pady=(8, 2))

        tk.Label(hdr, text="📈  DIAGRAMA DE GANTT",
                 font=("Courier New", 8, "bold"),
                 bg=BG_PANEL, fg=TEXT_MUTED).pack(side="left")

        zoom_frame = tk.Frame(hdr, bg=BG_PANEL)
        zoom_frame.pack(side="right")

        tk.Label(zoom_frame, text="Zoom:",
                 font=("Courier New", 8), bg=BG_PANEL,
                 fg=TEXT_MUTED).pack(side="left", padx=(0, 4))

        for txt, delta in (("−", -0.25), ("+", +0.25)):
            tk.Button(
                zoom_frame, text=txt,
                font=("Courier New", 11, "bold"),
                bg=BG_INPUT, fg=ACCENT_CYAN,
                activebackground=BORDER, activeforeground=ACCENT_CYAN,
                bd=0, padx=9, pady=0, cursor="hand2", relief="flat",
                command=lambda d=delta: self._zoom_gantt(d)
            ).pack(side="left", padx=2)

        tk.Button(
            zoom_frame, text="Reset",
            font=("Courier New", 8),
            bg=BG_INPUT, fg=TEXT_SECOND,
            activebackground=BORDER, activeforeground=TEXT_PRIMARY,
            bd=0, padx=8, pady=1, cursor="hand2", relief="flat",
            command=lambda: self._zoom_gantt(reset=True)
        ).pack(side="left", padx=(4, 0))

        self._zoom_label = tk.Label(zoom_frame, text="100%",
                                     font=("Courier New", 8, "bold"),
                                     bg=BG_PANEL, fg=ACCENT_AMBER)
        self._zoom_label.pack(side="left", padx=(6, 0))

        wrap = tk.Frame(parent, bg=BG_DARK)
        wrap.pack(fill="both", expand=True, padx=12, pady=(0, 6))

        self.gantt_canvas = tk.Canvas(wrap, bg=BG_DARK,
                                       highlightthickness=0, bd=0)
        hscroll = ttk.Scrollbar(wrap, orient="horizontal",
                                 command=self.gantt_canvas.xview)
        vscroll = ttk.Scrollbar(wrap, orient="vertical",
                                 command=self.gantt_canvas.yview)
        self.gantt_canvas.configure(xscrollcommand=hscroll.set,
                                     yscrollcommand=vscroll.set)

        hscroll.pack(side="bottom", fill="x")
        vscroll.pack(side="right",  fill="y")
        self.gantt_canvas.pack(side="left", fill="both", expand=True)

        self.gantt_canvas.bind(
            "<MouseWheel>",
            lambda e: self.gantt_canvas.yview_scroll(-1*(e.delta//120), "units"))
        self.gantt_canvas.bind(
            "<Shift-MouseWheel>",
            lambda e: self.gantt_canvas.xview_scroll(-1*(e.delta//120), "units"))

        self.gantt_canvas.bind(
            "<Control-MouseWheel>",
            lambda e: self._zoom_gantt(+0.25 if e.delta > 0 else -0.25))


    def _sec(self, parent, texto):
        tk.Label(parent, text=texto, font=("Courier New", 8, "bold"),
                 bg=BG_PANEL, fg=TEXT_MUTED
                 ).pack(anchor="w", padx=12, pady=(10, 1))

    def _btn(self, parent, texto, cmd, color):
        return tk.Button(parent, text=texto,
                         font=("Courier New", 8, "bold"),
                         bg=color, fg="#0D1117",
                         activebackground=color, activeforeground="#0D1117",
                         bd=0, padx=9, pady=4, cursor="hand2", relief="flat",
                         command=cmd)

    def _card(self, parent, titulo, valor):
        c = tk.Frame(parent, bg=BG_CARD)
        tk.Label(c, text=titulo, font=("Courier New", 7),
                 bg=BG_CARD, fg=TEXT_MUTED).pack(pady=(6, 0))
        lbl = tk.Label(c, text=valor,
                       font=("Courier New", 16, "bold"),
                       bg=BG_CARD, fg=ACCENT_CYAN)
        lbl.pack(pady=(0, 6))
        c._val = lbl
        return c

    def _upd_card(self, card, val):
        card._val.configure(text=val)

    def _on_alg_change(self):
        if self.algoritmo.get() == "Round Robin":
            self.quantum_frame.pack(side="left", padx=(4, 0))
        else:
            self.quantum_frame.pack_forget()

    def _browse(self):
        path = filedialog.askopenfilename(
            title="Seleccionar archivo",
            filetypes=[("Texto/CSV", "*.txt *.csv"), ("Todos", "*.*")])
        if path:
            self.archivo_path.set(path)
            self.file_label.configure(
                text=path.split("/")[-1], fg=TEXT_PRIMARY)

    def _ejecutar(self):
        path = self.archivo_path.get()
        if not path:
            messagebox.showwarning("Sin archivo",
                                   "Selecciona un archivo primero.")
            return

        alg = self.algoritmo.get()
        if alg == "SRT":
            res = SRT(path)
        else:
            try:
                q = int(self.quantum_var.get())
                if q < 1: raise ValueError
            except ValueError:
                messagebox.showerror("Quantum inválido",
                                     "El quantum debe ser entero ≥ 1.")
                return
            res = RR(path, q)

        if res is None:
            messagebox.showerror("Error", "No se pudo leer el archivo.")
            return

        tabla, avg_tr, avg_te = res
        self.resultado = res

        self._upd_card(self.card_tr, f"{avg_tr:.2f}")
        self._upd_card(self.card_te, f"{avg_te:.2f}")

        for row in self.tree.get_children():
            self.tree.delete(row)
        self._anim_rows = list(tabla)
        self._anim_idx  = 0
        self._animate_table_row()

        self._draw_gantt(tabla)

    def _animate_table_row(self):
        if self._anim_idx >= len(self._anim_rows):
            return
        f  = self._anim_rows[self._anim_idx]
        tr = f.fina[-1] - f.llegada
        te = tr - f.ejecucion[0]
        tag = "even" if self._anim_idx % 2 == 0 else "odd"
        self.tree.insert("", "end", tags=(tag,), values=(
            f.proceso,
            f.ejecucion[0],
            f.llegada,
            f.inicio[0] if f.inicio else "—",
            f.fina[-1]  if f.fina   else "—",
            tr, te,
        ))
        self.tree.tag_configure("even", background=BG_CARD)
        self.tree.tag_configure("odd",  background=BG_INPUT)
        self._anim_idx += 1
        self.after(350, self._animate_table_row)


    def _zoom_gantt(self, delta=0, reset=False):
        if reset:
            self._zoom = 1.0
        else:
            self._zoom = max(0.25, min(4.0, self._zoom + delta))
        pct = int(self._zoom * 100)
        self._zoom_label.configure(text=f"{pct}%")
        if self.resultado:
            tabla, _, _ = self.resultado
            self._draw_gantt(tabla)

    def _draw_gantt(self, tabla):
        cv = self.gantt_canvas
        cv.delete("all")

        color_map = {f.proceso: PROCESS_COLORS[i % len(PROCESS_COLORS)]
                     for i, f in enumerate(tabla)}

        z        = self._zoom
        ROW_H    = max(18, int(42 * z))
        ROW_PAD  = max(4,  int(8  * z))
        LABEL_W  = 84
        TICK_H   = max(14, int(22 * z))
        TOP_PAD  = max(10, int(20 * z))
        LEG_H    = max(12, int(16 * z))
        PX_PER_T = max(10, int(36 * z))

        t_max = max((f.fina[-1] for f in tabla if f.fina), default=1)
        n     = len(tabla)

        cw = LABEL_W + t_max * PX_PER_T + 50
        ch = LEG_H + TOP_PAD + n * (ROW_H + ROW_PAD) + TICK_H + 14
        cv.configure(scrollregion=(0, 0, cw, ch))

        lx = LABEL_W
        for nombre, col in color_map.items():
            cv.create_rectangle(lx, 3, lx + 12, LEG_H - 3, fill=col, outline="")
            cv.create_text(lx + 16, LEG_H // 2, text=nombre,
                            font=("Courier New", 7),
                            fill=TEXT_SECOND, anchor="w")
            lx += len(nombre) * 7 + 28


        for ri, f in enumerate(tabla):
            y0 = LEG_H + TOP_PAD + ri * (ROW_H + ROW_PAD)
            bg = BG_CARD if ri % 2 == 0 else BG_INPUT
            cv.create_rectangle(0, y0, cw, y0 + ROW_H, fill=bg, outline="")

        for t in range(t_max + 1):
            x = LABEL_W + t * PX_PER_T
            cv.create_line(x, LEG_H + TOP_PAD,
                            x, LEG_H + TOP_PAD + n * (ROW_H + ROW_PAD),
                            fill=BORDER, dash=(2, 4))


        for ri, f in enumerate(tabla):
            y0 = LEG_H + TOP_PAD + ri * (ROW_H + ROW_PAD)
            yc = y0 + ROW_H // 2
            col = color_map[f.proceso]
            cv.create_rectangle(0, y0, 5, y0 + ROW_H, fill=col, outline="")
            cv.create_text(LABEL_W - 8, yc, text=f.proceso,
                            font=("Courier New", 9, "bold"),
                            fill=col, anchor="e")


        segs = sorted(
            [(ri, f, ini, f.fina[si], color_map[f.proceso])
             for ri, f in enumerate(tabla)
             for si, ini in enumerate(f.inicio)],
            key=lambda s: s[2]
        )

        self._segs        = segs
        self._gantt_meta  = (LEG_H, TOP_PAD, ROW_H, ROW_PAD,
                              LABEL_W, PX_PER_T, t_max, n, TICK_H)
        self._draw_seg(0)

    def _draw_seg(self, idx):
        if idx >= len(self._segs):
            self._draw_ticks()
            return

        LEG_H, TOP_PAD, ROW_H, ROW_PAD, LABEL_W, PX_PER_T, t_max, n, TICK_H = \
            self._gantt_meta
        cv = self.gantt_canvas
        ri, f, ini, fin, col = self._segs[idx]

        y0 = LEG_H + TOP_PAD + ri * (ROW_H + ROW_PAD)
        yt, yb = y0 + 3, y0 + ROW_H - 3
        x1 = LABEL_W + ini * PX_PER_T + 1
        x2 = LABEL_W + fin * PX_PER_T - 1

        cv.create_rectangle(x1 + 2, yt + 2, x2 + 2, yb + 2,
                             fill="#000000", outline="")
        cv.create_rectangle(x1, yt, x2, yb, fill=col, outline="")
        cv.create_rectangle(x1, yt, x2, yt + 3,
                             fill=self._lighten(col), outline="")

        dur = fin - ini
        if x2 - x1 > 18:
            cv.create_text((x1 + x2) / 2, (yt + yb) / 2,
                            text=str(dur),
                            font=("Courier New", 8, "bold"),
                            fill="#0D1117")

        self.after(110, self._draw_seg, idx + 1)

    def _draw_ticks(self):
        LEG_H, TOP_PAD, ROW_H, ROW_PAD, LABEL_W, PX_PER_T, t_max, n, TICK_H = \
            self._gantt_meta
        cv = self.gantt_canvas
        ty = LEG_H + TOP_PAD + n * (ROW_H + ROW_PAD) + 5
        for t in range(t_max + 1):
            x = LABEL_W + t * PX_PER_T
            cv.create_line(x, ty, x, ty + 4, fill=TEXT_SECOND)
            cv.create_text(x, ty + 13, text=str(t),
                            font=("Courier New", 7), fill=TEXT_SECOND)

    def _lighten(self, hx):
        r = min(255, int(hx[1:3], 16) + 55)
        g = min(255, int(hx[3:5], 16) + 55)
        b = min(255, int(hx[5:7], 16) + 55)
        return f"#{r:02X}{g:02X}{b:02X}"



if __name__ == "__main__":
    app = App()
    app.mainloop()