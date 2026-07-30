import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
import os
import sys
import shutil
import time
from PIL import Image, ImageTk
from tkcalendar import DateEntry, Calendar

try:
    import windnd
    HAS_WINDND = True
except ImportError:
    HAS_WINDND = False

# Importar el módulo de base de datos
import database

# Configurar ruta de búsqueda de módulos por seguridad
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Inicializar la base de datos
database.inicializar_db()

# Crear directorio de imágenes si no existe
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagenes_productos")
os.makedirs(IMG_DIR, exist_ok=True)


class ScrollableFrame(ttk.Frame):
    """Contenedor desplazable que simula un panel con scrollbar vertical."""
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        self.canvas = tk.Canvas(self, bg="#18181b", bd=0, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas, style="TFrame")
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        self.scrollable_frame.bind('<Enter>', self._bind_mouse_wheel)
        self.scrollable_frame.bind('<Leave>', self._unbind_mouse_wheel)
        
    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        
    def _bind_mouse_wheel(self, event):
        self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
        
    def _unbind_mouse_wheel(self, event):
        self.canvas.unbind_all("<MouseWheel>")
        
    def _on_mouse_wheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


class VentasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor de Ventas e Inventario - Modo Oscuro")
        self.root.geometry("1050x700")
        self.root.configure(bg="#18181b")
        self.root.minsize(950, 600)

        # Mantener referencias de imágenes en memoria
        self.img_references = {}

        # --- Variables de control (Ventas) ---
        self.fecha_var = tk.StringVar(value=datetime.date.today().strftime("%Y-%m-%d"))
        self.monto_var = tk.StringVar()
        self.ganancia_var = tk.StringVar()
        self.descripcion_var = tk.StringVar()
        self.auto_calcular = tk.BooleanVar(value=True)

        self.mes_filtro_var = tk.StringVar()
        self.anio_filtro_var = tk.StringVar()

        # Estilo oscuro
        self.setup_dark_styles()

        # Crear estructura de pestañas (Notebook)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Inicializar pestañas
        self.tab_ventas = ttk.Frame(self.notebook)
        self.tab_productos = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_ventas, text=" Ventas ")
        self.notebook.add(self.tab_productos, text=" Productos ")

        # Construir layouts de cada pestaña
        self.build_ventas_tab()
        self.build_productos_tab()

        # Inicializar datos y refrescar interfaces
        self.inicializar_filtros_ventas()
        self.actualizar_vista_ventas()
        self.actualizar_vista_productos()

    def setup_dark_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # Configurar colores globales en Clam
        style.configure(".", font=("Helvetica", 10), background="#18181b", foreground="#f4f4f5")
        
        # Estilos de Frame
        style.configure("TFrame", background="#18181b")
        style.configure("Card.TFrame", background="#242427", relief="flat", borderwidth=0)
        
        # Pestañas (Notebook)
        style.configure("TNotebook", background="#18181b", borderwidth=0)
        style.configure("TNotebook.Tab", 
                        background="#242427", 
                        foreground="#a1a1aa", 
                        padding=[15, 6], 
                        font=("Helvetica", 10, "bold"), 
                        borderwidth=0)
        style.map("TNotebook.Tab", 
                  background=[("selected", "#6366f1")], 
                  foreground=[("selected", "#ffffff")])

        # Etiquetas
        style.configure("TLabel", background="#18181b", foreground="#e4e4e7")
        style.configure("Card.TLabel", background="#242427", foreground="#e4e4e7")
        style.configure("Title.TLabel", font=("Helvetica", 15, "bold"), background="#18181b", foreground="#ffffff")
        style.configure("Section.TLabel", font=("Helvetica", 12, "bold"), background="#242427", foreground="#ffffff")
        
        # KPIs
        style.configure("KpiNum.TLabel", font=("Helvetica", 20, "bold"), background="#242427")
        style.configure("KpiLabel.TLabel", font=("Helvetica", 9), background="#242427", foreground="#a1a1aa")
        
        # Botones
        style.configure("Primary.TButton", 
                        font=("Helvetica", 10, "bold"), 
                        background="#6366f1", 
                        foreground="#ffffff", 
                        borderwidth=0, 
                        focuscolor="none",
                        padding=[12, 6])
        style.map("Primary.TButton",
                  background=[("active", "#4f46e5"), ("pressed", "#4338ca")])

        style.configure("Danger.TButton", 
                        font=("Helvetica", 9, "bold"), 
                        background="#ef4444", 
                        foreground="#ffffff", 
                        borderwidth=0, 
                        focuscolor="none",
                        padding=[12, 6])
        style.map("Danger.TButton",
                  background=[("active", "#dc2626"), ("pressed", "#b91c1c")])

        style.configure("Secondary.TButton", 
                        font=("Helvetica", 9, "bold"), 
                        background="#3f3f46", 
                        foreground="#ffffff", 
                        borderwidth=0, 
                        focuscolor="none",
                        padding=[12, 6])
        style.map("Secondary.TButton",
                  background=[("active", "#52525b"), ("pressed", "#27272a")])

        # Comboboxes y DateEntry
        style.configure("TCombobox", 
                        fieldbackground="#2d2d30", 
                        background="#3f3f46", 
                        foreground="#ffffff", 
                        arrowcolor="#ffffff",
                        borderwidth=0,
                        arrowsize=12,
                        relief="flat")
        style.configure("DateEntry", 
                        fieldbackground="#2d2d30", 
                        background="#3f3f46", 
                        foreground="#ffffff", 
                        arrowcolor="#ffffff",
                        borderwidth=0,
                        arrowsize=12,
                        relief="flat")
        self.root.option_add("*TCombobox*Listbox.background", "#2d2d30")
        self.root.option_add("*TCombobox*Listbox.foreground", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#6366f1")
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

        # Scrollbars
        style.configure("Vertical.TScrollbar", gripcount=0, background="#3f3f46", troughcolor="#18181b", bordercolor="#18181b", arrowcolor="#ffffff")

        # Treeview (Tabla)
        style.configure("Treeview", 
                        background="#242427", 
                        foreground="#e4e4e7", 
                        fieldbackground="#242427", 
                        rowheight=28,
                        font=("Helvetica", 9),
                        borderwidth=0)
        style.configure("Treeview.Heading", 
                        font=("Helvetica", 10, "bold"), 
                        background="#3f3f46", 
                        foreground="#ffffff", 
                        borderwidth=0)
        style.map("Treeview",
                  background=[("selected", "#6366f1")],
                  foreground=[("selected", "#ffffff")])

    # ==========================================
    # --- MAQUETADO PESTAÑA VENTAS ---
    # ==========================================
    def build_ventas_tab(self):
        container = ttk.Frame(self.tab_ventas)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- PANEL IZQUIERDO ---
        left_panel = ttk.Frame(container, width=280)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left_panel.pack_propagate(False)

        form_card = ttk.Frame(left_panel, style="Card.TFrame", padding=15)
        form_card.pack(fill=tk.BOTH, expand=True)

        ttk.Label(form_card, text="Registrar Venta Manual", style="Section.TLabel").pack(anchor="w", pady=(0, 15))

        # Campo: Fecha
        ttk.Label(form_card, text="Fecha (Seleccionar):", style="Card.TLabel").pack(anchor="w", pady=(5, 2))
        self.btn_fecha = ttk.Button(form_card, textvariable=self.fecha_var, style="Secondary.TButton", command=self.abrir_calendario_popup)
        self.btn_fecha.pack(fill=tk.X, pady=(0, 10))

        # Campo: Monto
        ttk.Label(form_card, text="Monto de la Venta ($):", style="Card.TLabel").pack(anchor="w", pady=(5, 2))
        self.entry_monto = tk.Entry(form_card, textvariable=self.monto_var, bg="#2d2d30", fg="#ffffff", 
                                    insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                                    highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        self.entry_monto.pack(fill=tk.X, pady=(0, 5), ipady=3)
        self.entry_monto.bind("<KeyRelease>", self.calcular_ganancia_auto)

        # Checkbox
        cb_auto = tk.Checkbutton(form_card, text="Calcular ganancia automática (20%)", 
                                  variable=self.auto_calcular, command=self.trigger_calculo_auto,
                                  bg="#242427", fg="#e4e4e7", selectcolor="#2d2d30", 
                                  activebackground="#242427", activeforeground="#ffffff")
        cb_auto.pack(anchor="w", pady=(0, 10))

        # Campo: Ganancia
        ttk.Label(form_card, text="Ganancia Generada ($):", style="Card.TLabel").pack(anchor="w", pady=(5, 2))
        self.entry_ganancia = tk.Entry(form_card, textvariable=self.ganancia_var, bg="#2d2d30", fg="#ffffff", 
                                       insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                                       highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        self.entry_ganancia.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Campo: Descripción
        ttk.Label(form_card, text="Descripción (Opcional):", style="Card.TLabel").pack(anchor="w", pady=(5, 2))
        entry_desc = tk.Entry(form_card, textvariable=self.descripcion_var, bg="#2d2d30", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        entry_desc.pack(fill=tk.X, pady=(0, 20), ipady=3)

        # Botones
        btn_guardar = ttk.Button(form_card, text="Registrar Venta", style="Primary.TButton", command=self.guardar_venta)
        btn_guardar.pack(fill=tk.X, ipady=5)

        btn_limpiar = ttk.Button(form_card, text="Limpiar Campos", style="Secondary.TButton", command=self.limpiar_formulario_ventas)
        btn_limpiar.pack(fill=tk.X, pady=(10, 0), ipady=4)

        # --- PANEL DERECHO ---
        right_panel = ttk.Frame(container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # 1. Filtros
        filter_card = ttk.Frame(right_panel, style="Card.TFrame", padding=10)
        filter_card.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(filter_card, text="Mes de consulta:", style="Card.TLabel").pack(side=tk.LEFT, padx=(5, 5))
        self.combo_mes = ttk.Combobox(filter_card, textvariable=self.mes_filtro_var, width=12, state="readonly")
        self.combo_mes.pack(side=tk.LEFT, padx=5)
        self.combo_mes.bind("<<ComboboxSelected>>", lambda e: self.actualizar_vista_ventas())

        ttk.Label(filter_card, text="Año:", style="Card.TLabel").pack(side=tk.LEFT, padx=(15, 5))
        self.combo_anio = ttk.Combobox(filter_card, textvariable=self.anio_filtro_var, width=8, state="readonly")
        self.combo_anio.pack(side=tk.LEFT, padx=5)
        self.combo_anio.bind("<<ComboboxSelected>>", lambda e: self.actualizar_vista_ventas())

        # 2. Resumen KPIs
        kpi_container = ttk.Frame(right_panel)
        kpi_container.pack(fill=tk.X, pady=(0, 15))

        self.card_ventas = ttk.Frame(kpi_container, style="Card.TFrame", padding=12)
        self.card_ventas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        self.lbl_cant_ventas = ttk.Label(self.card_ventas, text="0", style="KpiNum.TLabel", foreground="#818cf8")
        self.lbl_cant_ventas.pack(anchor="w")
        ttk.Label(self.card_ventas, text="Ventas del Mes", style="KpiLabel.TLabel").pack(anchor="w")

        self.card_facturado = ttk.Frame(kpi_container, style="Card.TFrame", padding=12)
        self.card_facturado.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        self.lbl_total_facturado = ttk.Label(self.card_facturado, text="$0.00", style="KpiNum.TLabel", foreground="#34d399")
        self.lbl_total_facturado.pack(anchor="w")
        ttk.Label(self.card_facturado, text="Total Facturado", style="KpiLabel.TLabel").pack(anchor="w")

        self.card_neto = ttk.Frame(kpi_container, style="Card.TFrame", padding=12)
        self.card_neto.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        self.lbl_total_neto = ttk.Label(self.card_neto, text="$0.00", style="KpiNum.TLabel", foreground="#f59e0b")
        self.lbl_total_neto.pack(anchor="w")
        ttk.Label(self.card_neto, text="Total Neto (Total - 20%)", style="KpiLabel.TLabel").pack(anchor="w")

        self.card_ganancia_20 = ttk.Frame(kpi_container, style="Card.TFrame", padding=12)
        self.card_ganancia_20.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.lbl_ganancia_20 = ttk.Label(self.card_ganancia_20, text="$0.00", style="KpiNum.TLabel", foreground="#60a5fa")
        self.lbl_ganancia_20.pack(anchor="w")
        ttk.Label(self.card_ganancia_20, text="Ganancia Total (20%)", style="KpiLabel.TLabel").pack(anchor="w")

        # 3. Listado Treeview
        table_card = ttk.Frame(right_panel, style="Card.TFrame", padding=15)
        table_card.pack(fill=tk.BOTH, expand=True)

        ttk.Label(table_card, text="Historial de Ventas Mensuales", style="Section.TLabel").pack(anchor="w", pady=(0, 10))

        tree_frame = ttk.Frame(table_card)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        columnas = ("id", "fecha", "monto", "ganancia", "descripcion")
        self.tabla = ttk.Treeview(tree_frame, columns=columnas, show="headings", yscrollcommand=scrollbar.set)
        
        self.tabla.heading("id", text="ID")
        self.tabla.heading("fecha", text="Fecha")
        self.tabla.heading("monto", text="Monto ($)")
        self.tabla.heading("ganancia", text="Ganancia ($)")
        self.tabla.heading("descripcion", text="Descripción")

        self.tabla.column("id", width=50, minwidth=40, anchor="center")
        self.tabla.column("fecha", width=100, minwidth=90, anchor="center")
        self.tabla.column("monto", width=120, minwidth=100, anchor="e")
        self.tabla.column("ganancia", width=120, minwidth=100, anchor="e")
        self.tabla.column("descripcion", width=250, minwidth=180, anchor="w")

        self.tabla.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tabla.yview)

        table_actions = ttk.Frame(table_card, style="Card.TFrame")
        table_actions.pack(fill=tk.X, pady=(12, 0))
        
        btn_eliminar = ttk.Button(table_actions, text="Eliminar Registro Seleccionado", 
                                  style="Danger.TButton", command=self.eliminar_venta_seleccionada)
        btn_eliminar.pack(side=tk.RIGHT, ipady=3)

    # ==========================================
    # --- MAQUETADO PESTAÑA PRODUCTOS ---
    # ==========================================
    def build_productos_tab(self):
        container = ttk.Frame(self.tab_productos)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Encabezado con título a la izquierda y el botón "+" a la derecha
        header_card = ttk.Frame(container, style="Card.TFrame", padding=12)
        header_card.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(header_card, text="Catálogo de Productos e Inventario", style="Section.TLabel").pack(side=tk.LEFT, anchor="center")
        
        btn_nuevo_prod = ttk.Button(
            header_card, text="+ Añadir Producto", style="Primary.TButton",
            command=self.abrir_modal_nuevo_producto
        )
        btn_nuevo_prod.pack(side=tk.RIGHT, anchor="center")

        # Contenedor Desplazable
        self.scroll_frame = ScrollableFrame(container)
        self.scroll_frame.pack(fill=tk.BOTH, expand=True)

    # ==========================================
    # --- VENTANA MODAL PARA NUEVO PRODUCTO ---
    # ==========================================
    def abrir_modal_nuevo_producto(self):
        modal = tk.Toplevel(self.root)
        modal.title("Añadir Nuevo Producto")
        modal.geometry("400x530")
        modal.configure(bg="#18181b")
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        # Centrar el modal en pantalla
        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 200
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 265
        modal.geometry(f"+{x}+{y}")

        var_nombre = tk.StringVar()
        var_precio = tk.StringVar()
        var_costo = tk.StringVar()
        var_stock = tk.StringVar()
        var_img_path = tk.StringVar()

        content_frame = tk.Frame(modal, bg="#242427", padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        tk.Label(content_frame, text="Nuevo Producto", font=("Helvetica", 14, "bold"), 
                 bg="#242427", fg="#ffffff").pack(anchor="w", pady=(0, 15))

        # Nombre
        tk.Label(content_frame, text="Nombre del Producto:", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        ent_nombre = tk.Entry(content_frame, textvariable=var_nombre, bg="#2d2d30", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        ent_nombre.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Precio
        tk.Label(content_frame, text="Precio de Venta ($):", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        ent_precio = tk.Entry(content_frame, textvariable=var_precio, bg="#2d2d30", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        ent_precio.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Costo
        tk.Label(content_frame, text="Costo de Adquisición / Producción ($):", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        ent_costo = tk.Entry(content_frame, textvariable=var_costo, bg="#2d2d30", fg="#ffffff", 
                             insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                             highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        ent_costo.pack(fill=tk.X, pady=(0, 10), ipady=3)

        def auto_calcular_costo(event=None):
            try:
                precio_str = var_precio.get().strip()
                if precio_str:
                    precio = float(precio_str)
                    costo = precio * 0.20
                    var_costo.set(f"{costo:.2f}")
            except ValueError:
                pass

        ent_precio.bind("<KeyRelease>", auto_calcular_costo)

        # Stock
        tk.Label(content_frame, text="Stock Inicial:", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        ent_stock = tk.Entry(content_frame, textvariable=var_stock, bg="#2d2d30", fg="#ffffff", 
                             insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                             highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        ent_stock.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Explorador de Imagen y Drop Zone
        tk.Label(content_frame, text="Imagen (PNG/JPG/JPEG):", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        
        drop_box = tk.Label(content_frame, 
                            text="Arrastra una imagen (PNG, JPG, JPEG) aquí\no haz clic para buscar...", 
                            bg="#2d2d30", fg="#a1a1aa", 
                            relief="solid", bd=1, 
                            highlightthickness=1, highlightbackground="#3f3f46",
                            font=("Helvetica", 9), 
                            pady=12, cursor="hand2")
        drop_box.pack(fill=tk.X, pady=(0, 20))

        def actualizar_imagen_seleccionada(fpath):
            var_img_path.set(fpath)
            fname = os.path.basename(fpath)
            if len(fname) > 30:
                fname = fname[:27] + "..."
            drop_box.config(text=f"Imagen: {fname}\n(Arrastra otra o haz clic para cambiar)", fg="#34d399", bg="#202022")

        def examinar_imagen():
            fpath = filedialog.askopenfilename(
                parent=modal,
                title="Seleccionar Imagen de Producto",
                filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg"), ("PNG", "*.png"), ("JPG/JPEG", "*.jpg;*.jpeg")]
            )
            if fpath:
                actualizar_imagen_seleccionada(fpath)

        drop_box.bind("<Button-1>", lambda e: examinar_imagen())

        if HAS_WINDND:
            def on_file_drop(files):
                if files:
                    file_bytes = files[0]
                    try:
                        fpath = file_bytes.decode('utf-8')
                    except UnicodeDecodeError:
                        fpath = file_bytes.decode('ansi')
                    
                    if fpath.lower().endswith(('.png', '.jpg', '.jpeg')):
                        actualizar_imagen_seleccionada(fpath)
                    else:
                        messagebox.showwarning("Formato no soportado", "Por favor, arrastra solo imágenes en formato PNG, JPG o JPEG.", parent=modal)

            windnd.hook_dropfiles(modal, func=on_file_drop)

        # Footer con botones
        footer = tk.Frame(content_frame, bg="#242427")
        footer.pack(fill=tk.X, side=tk.BOTTOM, pady=(15, 0))

        def guardar_desde_modal():
            nombre = var_nombre.get().strip()
            precio_str = var_precio.get().strip()
            costo_str = var_costo.get().strip()
            stock_str = var_stock.get().strip()
            img_sel_path = var_img_path.get().strip()

            if not nombre:
                messagebox.showerror("Error de Validación", "El nombre es obligatorio.", parent=modal)
                return

            try:
                precio = float(precio_str)
                if precio <= 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Error de Validación", "El precio de venta debe ser un número positivo.", parent=modal)
                return

            costo = 0.0
            if costo_str:
                try:
                    costo = float(costo_str)
                    if costo < 0:
                        raise ValueError()
                except ValueError:
                    messagebox.showerror("Error de Validación", "El costo debe ser un número positivo o cero.", parent=modal)
                    return

            try:
                stock = int(stock_str)
                if stock < 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Error de Validación", "El stock debe ser un número entero positivo o cero.", parent=modal)
                return

            imagen_final = self.guardar_imagen_local(img_sel_path)

            try:
                database.registrar_producto(nombre, precio, costo, stock, imagen_final)
                messagebox.showinfo("Éxito", f"Producto '{nombre}' añadido correctamente.", parent=modal)
                modal.destroy()
                self.actualizar_vista_productos()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el producto: {e}", parent=modal)

        btn_cancelar = ttk.Button(footer, text="Cancelar", style="Secondary.TButton", command=modal.destroy)
        btn_cancelar.pack(side=tk.RIGHT, padx=5, ipady=3)

        btn_guardar = ttk.Button(footer, text="Guardar Producto", style="Primary.TButton", command=guardar_desde_modal)
        btn_guardar.pack(side=tk.RIGHT, padx=5, ipady=3)

    # ==========================================
    # --- VENTANA MODAL PARA EDITAR PRODUCTO ---
    # ==========================================
    def abrir_modal_editar_producto(self, id_producto):
        prod = database.obtener_producto_por_id(id_producto)
        if not prod:
            messagebox.showerror("Error", "No se encontró el producto a editar.")
            return

        id_prod, nombre_act, precio_act, costo_act, stock_act, img_path_act = prod

        modal = tk.Toplevel(self.root)
        modal.title("Editar Producto")
        modal.geometry("400x530")
        modal.configure(bg="#18181b")
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        # Centrar el modal en pantalla
        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 200
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 265
        modal.geometry(f"+{x}+{y}")

        var_nombre = tk.StringVar(value=nombre_act)
        var_precio = tk.StringVar(value=f"{precio_act:.2f}")
        var_costo = tk.StringVar(value=f"{costo_act:.2f}")
        var_stock = tk.StringVar(value=str(stock_act))
        var_img_path = tk.StringVar(value=img_path_act)

        content_frame = tk.Frame(modal, bg="#242427", padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        tk.Label(content_frame, text="Editar Producto", font=("Helvetica", 14, "bold"), 
                 bg="#242427", fg="#ffffff").pack(anchor="w", pady=(0, 15))

        # Nombre
        tk.Label(content_frame, text="Nombre del Producto:", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        ent_nombre = tk.Entry(content_frame, textvariable=var_nombre, bg="#2d2d30", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        ent_nombre.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Precio
        tk.Label(content_frame, text="Precio de Venta ($):", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        ent_precio = tk.Entry(content_frame, textvariable=var_precio, bg="#2d2d30", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        ent_precio.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Costo
        tk.Label(content_frame, text="Costo de Adquisición / Producción ($):", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        ent_costo = tk.Entry(content_frame, textvariable=var_costo, bg="#2d2d30", fg="#ffffff", 
                             insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                             highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        ent_costo.pack(fill=tk.X, pady=(0, 10), ipady=3)

        def auto_calcular_costo(event=None):
            try:
                precio_str = var_precio.get().strip()
                if precio_str:
                    precio = float(precio_str)
                    costo = precio * 0.20
                    var_costo.set(f"{costo:.2f}")
            except ValueError:
                pass

        ent_precio.bind("<KeyRelease>", auto_calcular_costo)

        # Stock
        tk.Label(content_frame, text="Stock Actual:", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        ent_stock = tk.Entry(content_frame, textvariable=var_stock, bg="#2d2d30", fg="#ffffff", 
                             insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                             highlightthickness=1, highlightbackground="#3f3f46", highlightcolor="#6366f1")
        ent_stock.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Explorador de Imagen y Drop Zone
        tk.Label(content_frame, text="Imagen (PNG/JPG/JPEG):", bg="#242427", fg="#e4e4e7").pack(anchor="w", pady=(5, 2))
        
        drop_box = tk.Label(content_frame, 
                            text="Arrastra una imagen (PNG, JPG, JPEG) aquí\no haz clic para buscar...", 
                            bg="#2d2d30", fg="#a1a1aa", 
                            relief="solid", bd=1, 
                            highlightthickness=1, highlightbackground="#3f3f46",
                            font=("Helvetica", 9), 
                            pady=12, cursor="hand2")
        drop_box.pack(fill=tk.X, pady=(0, 20))

        def actualizar_imagen_seleccionada(fpath):
            var_img_path.set(fpath)
            fname = os.path.basename(fpath)
            if len(fname) > 30:
                fname = fname[:27] + "..."
            drop_box.config(text=f"Imagen: {fname}\n(Arrastra otra o haz clic para cambiar)", fg="#34d399", bg="#202022")

        def examinar_imagen():
            fpath = filedialog.askopenfilename(
                parent=modal,
                title="Seleccionar Imagen de Producto",
                filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg"), ("PNG", "*.png"), ("JPG/JPEG", "*.jpg;*.jpeg")]
            )
            if fpath:
                actualizar_imagen_seleccionada(fpath)

        drop_box.bind("<Button-1>", lambda e: examinar_imagen())

        # Si ya tiene una imagen cargada
        if img_path_act:
            actualizar_imagen_seleccionada(img_path_act)

        if HAS_WINDND:
            def on_file_drop(files):
                if files:
                    file_bytes = files[0]
                    try:
                        fpath = file_bytes.decode('utf-8')
                    except UnicodeDecodeError:
                        fpath = file_bytes.decode('ansi')
                    
                    if fpath.lower().endswith(('.png', '.jpg', '.jpeg')):
                        actualizar_imagen_seleccionada(fpath)
                    else:
                        messagebox.showwarning("Formato no soportado", "Por favor, arrastra solo imágenes en formato PNG, JPG o JPEG.", parent=modal)

            windnd.hook_dropfiles(modal, func=on_file_drop)

        # Footer con botones
        footer = tk.Frame(content_frame, bg="#242427")
        footer.pack(fill=tk.X, side=tk.BOTTOM, pady=(15, 0))

        def guardar_desde_modal():
            nombre = var_nombre.get().strip()
            precio_str = var_precio.get().strip()
            costo_str = var_costo.get().strip()
            stock_str = var_stock.get().strip()
            img_sel_path = var_img_path.get().strip()

            if not nombre:
                messagebox.showerror("Error de Validación", "El nombre es obligatorio.", parent=modal)
                return

            try:
                precio = float(precio_str)
                if precio <= 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Error de Validación", "El precio de venta debe ser un número positivo.", parent=modal)
                return

            costo = 0.0
            if costo_str:
                try:
                    costo = float(costo_str)
                    if costo < 0:
                        raise ValueError()
                except ValueError:
                    messagebox.showerror("Error de Validación", "El costo debe ser un número positivo o cero.", parent=modal)
                    return

            try:
                stock = int(stock_str)
                if stock < 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Error de Validación", "El stock debe ser un número entero positivo o cero.", parent=modal)
                return

            # Si cambió de imagen o es una ruta externa, copiarla
            if img_sel_path != img_path_act:
                imagen_final = self.guardar_imagen_local(img_sel_path)
            else:
                imagen_final = img_path_act

            try:
                database.actualizar_producto(id_producto, nombre, precio, costo, stock, imagen_final)
                messagebox.showinfo("Éxito", f"Producto '{nombre}' actualizado correctamente.", parent=modal)
                modal.destroy()
                self.actualizar_vista_productos()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el producto: {e}", parent=modal)

        btn_cancelar = ttk.Button(footer, text="Cancelar", style="Secondary.TButton", command=modal.destroy)
        btn_cancelar.pack(side=tk.RIGHT, padx=5, ipady=3)

        btn_guardar = ttk.Button(footer, text="Guardar Cambios", style="Primary.TButton", command=guardar_desde_modal)
        btn_guardar.pack(side=tk.RIGHT, padx=5, ipady=3)


    # ==========================================
    # --- LOGICA DE IMAGENES ---
    # ==========================================
    def guardar_imagen_local(self, filepath):
        if not filepath or not os.path.exists(filepath):
            return ""
        try:
            filename = os.path.basename(filepath)
            timestamp = int(time.time())
            nuevo_nombre = f"{timestamp}_{filename}"
            destino = os.path.join(IMG_DIR, nuevo_nombre)
            shutil.copy2(filepath, destino)
            return os.path.join("imagenes_productos", nuevo_nombre)
        except Exception as e:
            print(f"Error al copiar imagen: {e}")
            return ""

    def cargar_imagen_thumbnail(self, rpath):
        """Carga y reescala una imagen usando Pillow a tamaño thumbnail. Retorna None si falla o no existe."""
        if not rpath:
            return None

        if rpath in self.img_references:
            return self.img_references[rpath]

        full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), rpath)
        if os.path.exists(full_path):
            try:
                img_pil = Image.open(full_path)
                img_pil.thumbnail((64, 64))
                img_tk = ImageTk.PhotoImage(img_pil)
                self.img_references[rpath] = img_tk
                return img_tk
            except Exception as e:
                print(f"Error cargando imagen {full_path}: {e}")
        
        return None

    def crear_canvas_placeholder(self, parent):
        """Dibuja un Canvas de marcador de posición para productos sin imagen."""
        canvas_img = tk.Canvas(parent, width=64, height=64, bg="#2d2d30", bd=0, highlightthickness=0)
        canvas_img.pack(side=tk.LEFT, padx=(5, 15))
        # Dibujar un icono de caja/paquete estilizado en gris
        canvas_img.create_rectangle(18, 18, 46, 46, outline="#71717a", width=2)
        canvas_img.create_line(18, 18, 46, 46, fill="#71717a", width=1)
        canvas_img.create_line(18, 46, 46, 18, fill="#71717a", width=1)

    # ==========================================
    # --- ACCIONES DE PRODUCTOS ---
    # ==========================================
    def actualizar_vista_productos(self):
        """Reconstruye el grid de tarjetas de productos."""
        container = self.scroll_frame.scrollable_frame
        for widget in container.winfo_children():
            widget.destroy()

        productos = database.obtener_productos()

        if not productos:
            lbl_vacio = ttk.Label(container, text="No hay productos registrados. Presiona '+ Añadir Producto'.", 
                                  font=("Helvetica", 11, "italic"), foreground="#a1a1aa")
            lbl_vacio.pack(pady=40)
            return

        for p in productos:
            id_prod, nombre, precio, costo, stock, img_path = p

            card = ttk.Frame(container, style="Card.TFrame", padding=10)
            card.pack(fill=tk.X, pady=(0, 10))

            # Columna 1: Imagen o Canvas Placeholder
            if img_path:
                img_thumb = self.cargar_imagen_thumbnail(img_path)
                if img_thumb:
                    lbl_img = tk.Label(card, image=img_thumb, bg="#242427")
                    lbl_img.pack(side=tk.LEFT, padx=(5, 15))
                else:
                    self.crear_canvas_placeholder(card)
            else:
                self.crear_canvas_placeholder(card)

            # Columna 2: Detalles
            details_frame = ttk.Frame(card, style="Card.TFrame")
            details_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            lbl_nombre = ttk.Label(details_frame, text=nombre, font=("Helvetica", 11, "bold"), style="Card.TLabel")
            lbl_nombre.pack(anchor="w", pady=(0, 2))

            lbl_precios = ttk.Label(details_frame, text=f"Precio: ${precio:,.2f}  |  Costo: ${costo:,.2f}", 
                                    style="Card.TLabel", foreground="#a1a1aa", font=("Helvetica", 9))
            lbl_precios.pack(anchor="w", pady=(0, 4))

            if stock == 0:
                stock_color = "#ef4444"
            elif stock < 5:
                stock_color = "#f59e0b"
            else:
                stock_color = "#10b981"

            lbl_stock = tk.Label(details_frame, text=f"Stock: {stock} unidades", bg="#242427", fg=stock_color, 
                                 font=("Helvetica", 9, "bold"))
            lbl_stock.pack(anchor="w")

            # Columna 3: Controles y Acciones
            controls_frame = ttk.Frame(card, style="Card.TFrame")
            controls_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 5))

            # Ajustadores de stock (+ / -)
            stock_adjust_frame = ttk.Frame(controls_frame, style="Card.TFrame")
            stock_adjust_frame.pack(side=tk.LEFT, padx=(0, 15))

            btn_menos = ttk.Button(
                stock_adjust_frame, text="-", width=3, style="Secondary.TButton",
                command=lambda id_=id_prod, st_=stock: self.cambiar_stock(id_, st_ - 1)
            )
            btn_menos.pack(side=tk.LEFT, padx=2)

            btn_mas = ttk.Button(
                stock_adjust_frame, text="+", width=3, style="Secondary.TButton",
                command=lambda id_=id_prod, st_=stock: self.cambiar_stock(id_, st_ + 1)
            )
            btn_mas.pack(side=tk.LEFT, padx=2)

            # Botón Vender
            btn_vender = ttk.Button(
                controls_frame, text="Vender (1 ud)", style="Primary.TButton",
                command=lambda id_=id_prod, st_=stock, n_=nombre, p_=precio, c_=costo: self.vender_producto(id_, st_, n_, p_, c_)
            )
            btn_vender.pack(side=tk.LEFT, padx=(0, 15), ipady=3)

            # Botón Editar
            btn_editar = ttk.Button(
                controls_frame, text="Editar", style="Secondary.TButton",
                command=lambda id_=id_prod: self.abrir_modal_editar_producto(id_)
            )
            btn_editar.pack(side=tk.LEFT, padx=(0, 15), ipady=3)

            # Botón Eliminar
            btn_borrar = ttk.Button(
                controls_frame, text="Eliminar", style="Danger.TButton",
                command=lambda id_=id_prod, n_=nombre: self.eliminar_producto(id_, n_)
            )
            btn_borrar.pack(side=tk.RIGHT, ipady=3)

    def cambiar_stock(self, id_producto, nuevo_stock):
        if nuevo_stock < 0:
            return
        try:
            database.actualizar_stock(id_producto, nuevo_stock)
            self.actualizar_vista_productos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo actualizar el stock: {e}")

    def vender_producto(self, id_producto, stock_actual, nombre, precio, costo):
        if stock_actual <= 0:
            messagebox.showwarning("Stock Agotado", f"No hay stock suficiente para vender '{nombre}'.")
            return

        try:
            database.actualizar_stock(id_producto, stock_actual - 1)
            
            fecha_hoy = datetime.date.today().strftime("%Y-%m-%d")
            ganancia = precio - costo
            descripcion = f"Venta: {nombre}"
            database.registrar_venta(fecha_hoy, precio, ganancia, descripcion)

            self.actualizar_vista_productos()
            self.actualizar_vista_ventas()
            
            messagebox.showinfo("Venta Exitosa", f"Se ha vendido 1 unidad de '{nombre}' por ${precio:,.2f}.\nLa venta se registró en el historial.")
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error al procesar la venta: {e}")

    def eliminar_producto(self, id_producto, nombre):
        confirmar = messagebox.askyesno(
            "Confirmar Eliminación", 
            f"¿Está seguro de que desea eliminar el producto '{nombre}'?\nEsta acción es irreversible."
        )
        if confirmar:
            try:
                database.eliminar_producto(id_producto)
                self.actualizar_vista_productos()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar el producto: {e}")

    # ==========================================
    # --- LOGICA Y ACCIONES DE VENTAS ---
    # ==========================================
    def inicializar_filtros_ventas(self):
        meses = [
            ("01", "Enero"), ("02", "Febrero"), ("03", "Marzo"), ("04", "Abril"),
            ("05", "Mayo"), ("06", "Junio"), ("07", "Julio"), ("08", "Agosto"),
            ("09", "Septiembre"), ("10", "Octubre"), ("11", "Noviembre"), ("12", "Diciembre")
        ]
        
        self.meses_nombres = {m[1]: m[0] for m in meses}
        self.combo_mes["values"] = [m[1] for m in meses]
        
        mes_actual_num = datetime.date.today().strftime("%m")
        mes_actual_nombre = [m[1] for m in meses if m[0] == mes_actual_num][0]
        self.combo_mes.set(mes_actual_nombre)

        anio_actual = datetime.date.today().year
        anios = [str(a) for a in range(anio_actual - 3, anio_actual + 4)]
        self.combo_anio["values"] = anios
        self.combo_anio.set(str(anio_actual))

    def calcular_ganancia_auto(self, event=None):
        if self.auto_calcular.get():
            try:
                monto = float(self.monto_var.get())
                ganancia = monto * 0.20
                self.ganancia_var.set(f"{ganancia:.2f}")
            except ValueError:
                self.ganancia_var.set("")

    def trigger_calculo_auto(self):
        if self.auto_calcular.get():
            self.entry_ganancia.configure(state="disabled")
            self.calcular_ganancia_auto()
        else:
            self.entry_ganancia.configure(state="normal")

    def limpiar_formulario_ventas(self):
        self.fecha_var.set(datetime.date.today().strftime("%Y-%m-%d"))
        self.monto_var.set("")
        self.ganancia_var.set("")
        self.descripcion_var.set("")
        self.trigger_calculo_auto()

    def guardar_venta(self):
        fecha = self.fecha_var.get().strip()
        monto_str = self.monto_var.get().strip()
        ganancia_str = self.ganancia_var.get().strip()
        descripcion = self.descripcion_var.get().strip()

        try:
            datetime.datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "La fecha debe estar en formato AAAA-MM-DD.")
            return

        try:
            monto = float(monto_str)
            if monto <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "El monto debe ser un número positivo.")
            return

        try:
            ganancia = float(ganancia_str)
            if ganancia < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "La ganancia debe ser un número positivo o cero.")
            return

        try:
            database.registrar_venta(fecha, monto, ganancia, descripcion)
            messagebox.showinfo("Éxito", "La venta se ha registrado manualmente.")
            self.limpiar_formulario_ventas()
            self.actualizar_vista_ventas()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar la venta: {e}")

    def actualizar_vista_ventas(self):
        mes_nombre = self.combo_mes.get()
        mes_num = self.meses_nombres.get(mes_nombre)
        anio = self.combo_anio.get()

        if not mes_num or not anio:
            return

        cantidad, monto_total, ganancia_total = database.obtener_resumen_mensual(mes_num, anio)
        
        # Calcular valores requeridos con el 20%
        total_neto = monto_total * 0.80
        ganancia_20 = monto_total * 0.20

        self.lbl_cant_ventas.config(text=str(cantidad))
        self.lbl_total_facturado.config(text=f"${monto_total:,.2f}")
        self.lbl_total_neto.config(text=f"${total_neto:,.2f}")
        self.lbl_ganancia_20.config(text=f"${ganancia_20:,.2f}")

        for item in self.tabla.get_children():
            self.tabla.delete(item)

        ventas = database.obtener_ventas_del_mes(mes_num, anio)
        for v in ventas:
            monto_fmt = f"${v[2]:,.2f}"
            ganancia_fmt = f"${v[3]:,.2f}"
            self.tabla.insert("", tk.END, values=(v[0], v[1], monto_fmt, ganancia_fmt, v[4]))

    def eliminar_venta_seleccionada(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un registro de venta en la tabla para eliminar.")
            return

        confirmar = messagebox.askyesno("Confirmar", 
                                        "¿Desea eliminar la venta seleccionada?\nEsta acción no se puede deshacer.")
        if confirmar:
            try:
                for item in seleccion:
                    valores = self.tabla.item(item, "values")
                    id_venta = valores[0]
                    database.eliminar_venta(id_venta)
                
                messagebox.showinfo("Éxito", "Venta eliminada correctamente.")
                self.actualizar_vista_ventas()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar el registro: {e}")

    def abrir_calendario_popup(self):
        modal = tk.Toplevel(self.root)
        modal.title("Seleccionar Fecha")
        modal.geometry("300x350")
        modal.configure(bg="#18181b")
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        # Centrar el modal en pantalla
        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 150
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 175
        modal.geometry(f"+{x}+{y}")

        # Intentar parsear la fecha actual de self.fecha_var
        try:
            fecha_act = datetime.datetime.strptime(self.fecha_var.get(), "%Y-%m-%d")
            dia = fecha_act.day
            mes = fecha_act.month
            anio = fecha_act.year
        except ValueError:
            dia, mes, anio = None, None, None

        cal = Calendar(modal, 
                       selectmode='day',
                       year=anio,
                       month=mes,
                       day=dia,
                       background='#6366f1',
                       foreground='#ffffff', 
                       headersbackground='#242427',
                       headersforeground='#ffffff',
                       selectbackground='#4f46e5',
                       selectforeground='#ffffff',
                       normalbackground='#18181b',
                       normalforeground='#ffffff',
                       weekendbackground='#18181b',
                       weekendforeground='#a1a1aa',
                       othermonthbackground='#18181b',
                       othermonthforeground='#3f3f46',
                       date_pattern='yyyy-mm-dd')
        cal.pack(pady=15, padx=15, fill=tk.BOTH, expand=True)

        footer = tk.Frame(modal, bg="#18181b")
        footer.pack(fill=tk.X, side=tk.BOTTOM, pady=(0, 15), padx=15)

        def confirmar():
            self.fecha_var.set(cal.get_date())
            modal.destroy()

        btn_cancelar = ttk.Button(footer, text="Cancelar", style="Secondary.TButton", command=modal.destroy)
        btn_cancelar.pack(side=tk.RIGHT, padx=5)

        btn_aceptar = ttk.Button(footer, text="Aceptar", style="Primary.TButton", command=confirmar)
        btn_aceptar.pack(side=tk.RIGHT, padx=5)


if __name__ == "__main__":
    root = tk.Tk()
    app = VentasApp(root)
    app.trigger_calculo_auto()
    root.mainloop()
