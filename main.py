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

# --- SISTEMA DE TRADUCCIÓN ---
MONTHS_ES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

TRANSLATIONS = {
    "es": {
        "title": "Gestor de Ventas e Inventario",
        "tab_ventas": " Ventas ",
        "tab_productos": " Productos ",
        "manual_sale_title": "Registrar Venta Manual",
        "date_select_label": "Fecha (Seleccionar):",
        "amount_label": "Monto de la Venta ($):",
        "auto_calc_label": "Calcular ganancia automática (20%)",
        "profit_label": "Ganancia Generada ($):",
        "desc_label": "Descripción (Opcional):",
        "btn_save_sale": "Registrar Venta",
        "btn_clear_fields": "Limpiar Campos",
        "filter_month_label": "Mes de consulta:",
        "filter_year_label": "Año:",
        "filter_day_label": "Ver solo día seleccionado",
        "kpi_sales_month": "Ventas del Mes",
        "kpi_sales_day": "Ventas del Día",
        "kpi_billed": "Total Facturado",
        "kpi_net": "Total Neto (Total - 20%)",
        "kpi_profit": "Ganancia Total (20%)",
        "history_title": "Historial de Ventas Mensuales",
        "btn_delete_sale": "Eliminar Registro Seleccionado",
        "col_id": "ID",
        "col_date": "Fecha",
        "col_amount": "Monto ($)",
        "col_profit": "Ganancia ($)",
        "col_desc": "Descripción",
        "catalog_title": "Catálogo de Productos e Inventario",
        "btn_add_product": "+ Añadir Producto",
        "no_products": "No hay productos registrados. Presiona '+ Añadir Producto'.",
        "prod_price_cost": "Precio: ${precio:,.2f}  |  Costo: ${costo:,.2f}",
        "prod_stock": "Stock: {stock} unidades",
        "btn_sell": "Vender (1 ud)",
        "btn_edit": "Editar",
        "btn_delete": "Eliminar",
        "modal_new_title": "Añadir Nuevo Producto",
        "modal_edit_title": "Editar Producto",
        "modal_new_header": "Nuevo Producto",
        "modal_edit_header": "Editar Producto",
        "field_name": "Nombre del Producto:",
        "field_price": "Precio de Venta ($):",
        "field_cost": "Costo de Adquisición / Producción ($):",
        "field_stock_init": "Stock Inicial:",
        "field_stock_curr": "Stock Actual:",
        "field_image": "Imagen (PNG/JPG/JPEG):",
        "drag_drop": "Arrastra una imagen (PNG, JPG, JPEG) aquí\no haz clic para buscar...",
        "drag_drop_selected": "Imagen: {filename}\n(Arrastra otra o haz clic para cambiar)",
        "btn_cancel": "Cancelar",
        "btn_save_prod": "Guardar Producto",
        "btn_save_changes": "Guardar Cambios",
        "validation_err": "Error de Validación",
        "name_req": "El nombre es obligatorio.",
        "price_pos": "El precio de venta debe ser un número positivo.",
        "cost_pos": "El costo debe ser un número positivo o cero.",
        "stock_pos": "El stock debe ser un número entero positivo o cero.",
        "success": "Éxito",
        "added_ok": "Producto '{nombre}' añadido correctamente.",
        "updated_ok": "Producto '{nombre}' actualizado correctamente.",
        "save_err": "No se pudo guardar el producto: {e}",
        "edit_not_found": "No se encontró el producto a editar.",
        "confirm_delete_title": "Confirmar Eliminación",
        "confirm_delete_desc": "¿Está seguro de que desea eliminar el producto '{nombre}'?\nEsta acción es irreversible.",
        "stock_update_err": "No se pudo actualizar el stock: {e}",
        "stock_out_title": "Stock Agotado",
        "stock_out_desc": "No hay stock suficiente para vender '{nombre}'.",
        "sell_success_title": "Venta Exitosa",
        "sell_success_desc": "Se ha vendido 1 unidad de '{nombre}' por ${precio:,.2f}.\nLa venta se registró en el historial.",
        "sell_err": "Ocurrió un error al procesar la venta: {e}",
        "delete_sale_confirm_title": "Confirmar",
        "delete_sale_confirm_desc": "¿Desea eliminar la venta seleccionada?\nEsta acción no se puede deshacer.",
        "delete_sale_success": "Venta eliminada correctamente.",
        "delete_sale_err": "No se pudo eliminar el registro: {e}",
        "delete_sale_select_err": "Seleccione un registro de venta en la tabla para eliminar.",
        "attention": "Atención",
        "date_format_err": "La fecha debe estar en formato AAAA-MM-DD.",
        "amount_pos_err": "El monto debe ser un número positivo.",
        "profit_pos_err": "La ganancia debe ser un número positivo o cero.",
        "manual_sale_success": "La venta se ha registrado manualmente.",
        "cal_modal_title": "Seleccionar Fecha",
        "btn_accept": "Aceptar",
        "config_lang_btn": "🌐 ES",
        "config_theme_btn_dark": "🌙 Oscuro",
        "config_theme_btn_light": "☀️ Claro",
        "tab_config": " Configuración ",
        "config_header": "Ajustes y Configuración de la Aplicación",
        "lang_section": "Idioma del Sistema",
        "theme_section": "Tema de Color",
        "btn_config": "⚙ Configuración",
        "btn_espanol": "Español",
        "btn_ingles": "Inglés",
        "btn_modo_claro": "Modo Claro",
        "btn_modo_oscuro": "Modo Oscuro"
    },
    "en": {
        "title": "Sales & Inventory Manager",
        "tab_ventas": " Sales ",
        "tab_productos": " Products ",
        "manual_sale_title": "Register Manual Sale",
        "date_select_label": "Date (Select):",
        "amount_label": "Sale Amount ($):",
        "auto_calc_label": "Calculate profit automatically (20%)",
        "profit_label": "Profit Generated ($):",
        "desc_label": "Description (Optional):",
        "btn_save_sale": "Register Sale",
        "btn_clear_fields": "Clear Fields",
        "filter_month_label": "Filter Month:",
        "filter_year_label": "Year:",
        "filter_day_label": "View selected day only",
        "kpi_sales_month": "Sales of the Month",
        "kpi_sales_day": "Sales of the Day",
        "kpi_billed": "Total Billed",
        "kpi_net": "Total Net (Total - 20%)",
        "kpi_profit": "Total Profit (20%)",
        "history_title": "Monthly Sales History",
        "btn_delete_sale": "Delete Selected Record",
        "col_id": "ID",
        "col_date": "Date",
        "col_amount": "Amount ($)",
        "col_profit": "Profit ($)",
        "col_desc": "Description",
        "catalog_title": "Product Catalog & Inventory",
        "btn_add_product": "+ Add Product",
        "no_products": "No products registered. Press '+ Add Product'.",
        "prod_price_cost": "Price: ${precio:,.2f}  |  Cost: ${costo:,.2f}",
        "prod_stock": "Stock: {stock} units",
        "btn_sell": "Sell (1 unit)",
        "btn_edit": "Edit",
        "btn_delete": "Delete",
        "modal_new_title": "Add New Product",
        "modal_edit_title": "Edit Product",
        "modal_new_header": "New Product",
        "modal_edit_header": "Edit Product",
        "field_name": "Product Name:",
        "field_price": "Sale Price ($):",
        "field_cost": "Acquisition / Production Cost ($):",
        "field_stock_init": "Initial Stock:",
        "field_stock_curr": "Current Stock:",
        "field_image": "Image (PNG/JPG/JPEG):",
        "drag_drop": "Drag an image (PNG, JPG, JPEG) here\nor click to browse...",
        "drag_drop_selected": "Image: {filename}\n(Drag another or click to change)",
        "btn_cancel": "Cancel",
        "btn_save_prod": "Save Product",
        "btn_save_changes": "Save Changes",
        "validation_err": "Validation Error",
        "name_req": "Name is required.",
        "price_pos": "Sale price must be a positive number.",
        "cost_pos": "Cost must be a positive number or zero.",
        "stock_pos": "Stock must be a positive integer or zero.",
        "success": "Success",
        "added_ok": "Product '{nombre}' added successfully.",
        "updated_ok": "Product '{nombre}' updated successfully.",
        "save_err": "Could not save product: {e}",
        "edit_not_found": "Product to edit was not found.",
        "confirm_delete_title": "Confirm Deletion",
        "confirm_delete_desc": "Are you sure you want to delete product '{nombre}'?\nThis action is irreversible.",
        "stock_update_err": "Could not update stock: {e}",
        "stock_out_title": "Out of Stock",
        "stock_out_desc": "Not enough stock to sell '{nombre}'.",
        "sell_success_title": "Successful Sale",
        "sell_success_desc": "Sold 1 unit of '{nombre}' for ${precio:,.2f}.\nThe sale was registered in history.",
        "sell_err": "An error occurred while processing the sale: {e}",
        "delete_sale_confirm_title": "Confirm",
        "delete_sale_confirm_desc": "Do you want to delete the selected sale?\nThis action cannot be undone.",
        "delete_sale_success": "Sale deleted successfully.",
        "delete_sale_err": "Could not delete record: {e}",
        "delete_sale_select_err": "Select a sale record in the table to delete.",
        "attention": "Attention",
        "date_format_err": "Date must be in YYYY-MM-DD format.",
        "amount_pos_err": "Amount must be a positive number.",
        "profit_pos_err": "Profit must be a positive number or zero.",
        "manual_sale_success": "The sale has been registered manually.",
        "cal_modal_title": "Select Date",
        "btn_accept": "Accept",
        "config_lang_btn": "🌐 EN",
        "config_theme_btn_dark": "🌙 Dark",
        "config_theme_btn_light": "☀️ Light",
        "tab_config": " Settings ",
        "config_header": "Application Settings & Configuration",
        "lang_section": "System Language",
        "theme_section": "Color Theme",
        "btn_config": "⚙ Settings",
        "btn_espanol": "Spanish",
        "btn_ingles": "English",
        "btn_modo_claro": "Light Mode",
        "btn_modo_oscuro": "Dark Mode"
    }
}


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
        self.root.geometry("1050x700")
        self.root.minsize(950, 600)

        # Variables de configuración
        self.current_lang = "es"
        self.current_theme = "dark"
        self.primary_color = "#00f2fe"

        # Mantener referencias de imágenes en memoria
        self.img_references = {}

        # --- Variables de control (Ventas) ---
        self.fecha_var = tk.StringVar(value=datetime.date.today().strftime("%Y-%m-%d"))
        self.monto_var = tk.StringVar()
        self.ganancia_var = tk.StringVar()
        self.descripcion_var = tk.StringVar()
        self.auto_calcular = tk.BooleanVar(value=True)
        self.filtrar_dia_var = tk.BooleanVar(value=False)

        self.mes_filtro_var = tk.StringVar()
        self.anio_filtro_var = tk.StringVar()

        # Estilo oscuro inicial
        self.setup_dark_styles()
        
        # Título dinámico
        self.root.title(self.tr("title"))

        # Construir barra de configuración superior
        self.build_top_bar()

        # Crear estructura de pestañas (Notebook)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Inicializar pestañas
        self.tab_ventas = ttk.Frame(self.notebook)
        self.tab_productos = ttk.Frame(self.notebook)
        self.tab_config = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_ventas, text=self.tr("tab_ventas"))
        self.notebook.add(self.tab_productos, text=self.tr("tab_productos"))
        self.notebook.add(self.tab_config, text=self.tr("tab_config"))

        # Construir layouts de cada pestaña
        self.build_ventas_tab()
        self.build_productos_tab()
        self.build_config_tab()

        # Inicializar datos y refrescar interfaces
        self.inicializar_filtros_ventas()
        self.actualizar_vista_ventas()
        self.actualizar_vista_productos()

    def tr(self, key, **kwargs):
        """Retorna la cadena traducida para el idioma actual."""
        text = TRANSLATIONS.get(self.current_lang, {}).get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text

    def get_card_bg(self):
        """Retorna el color de fondo de las tarjetas según el tema actual."""
        return "#ffffff" if self.current_theme == "light" else "#1d1d36"

    def build_top_bar(self):
        """Crea la barra superior con el título de la app y el botón de configuración."""
        self.top_bar = ttk.Frame(self.root, padding=(15, 10, 15, 0))
        self.top_bar.pack(fill=tk.X)
        
        # Título principal
        self.lbl_app_title = ttk.Label(self.top_bar, text=self.tr("title"), font=("Helvetica", 14, "bold"))
        self.lbl_app_title.pack(side=tk.LEFT)
        
        # Panel de controles a la derecha
        ctrl_frame = ttk.Frame(self.top_bar)
        ctrl_frame.pack(side=tk.RIGHT)
        
        # Botón para ir a la pestaña de configuración
        self.btn_config_nav = ttk.Button(ctrl_frame, text=self.tr("btn_config"), style="Secondary.TButton", command=self.ir_a_configuracion)
        self.btn_config_nav.pack(side=tk.LEFT, padx=5)

    def ir_a_configuracion(self):
        """Cambia la pestaña activa del Notebook a la pestaña de Configuración."""
        self.notebook.select(self.tab_config)

    def set_language(self, lang):
        """Cambia el idioma del sistema y refresca los textos."""
        if self.current_lang != lang:
            self.current_lang = lang
            self.traducir_ui()
            self.actualizar_estados_botones_config()

    def set_theme(self, theme):
        """Cambia el tema visual del sistema."""
        if self.current_theme != theme:
            self.current_theme = theme
            if theme == "light":
                self.setup_light_styles()
                self.actualizar_colores_widgets(
                    self.root, 
                    bg_color="#f3f4f6", 
                    card_bg="#ffffff", 
                    fg_color="#1f2937", 
                    muted_fg="#4b5563", 
                    entry_bg="#ffffff", 
                    entry_fg="#1f2937", 
                    border_color="#d1d5db"
                )
            else:
                self.setup_dark_styles()
                self.actualizar_colores_widgets(
                    self.root, 
                    bg_color="#131326", 
                    card_bg="#1d1d36", 
                    fg_color="#ffffff", 
                    muted_fg="#a2a2d0", 
                    entry_bg="#252547", 
                    entry_fg="#ffffff", 
                    border_color="#2d2d54"
                )
            self.actualizar_vista_productos()
            self.actualizar_vista_ventas()
            self.actualizar_estados_botones_config()

    def actualizar_estados_botones_config(self):
        """Alterna el estilo visual (Primary/Secondary) de los botones en la configuración según la selección activa."""
        if self.current_lang == "es":
            self.btn_lang_es.configure(style="Primary.TButton")
            self.btn_lang_en.configure(style="Secondary.TButton")
        else:
            self.btn_lang_es.configure(style="Secondary.TButton")
            self.btn_lang_en.configure(style="Primary.TButton")

        if self.current_theme == "light":
            self.btn_theme_light.configure(style="Primary.TButton")
            self.btn_theme_dark.configure(style="Secondary.TButton")
        else:
            self.btn_theme_light.configure(style="Secondary.TButton")
            self.btn_theme_dark.configure(style="Primary.TButton")

    def build_config_tab(self):
        """Diseña la interfaz de la pestaña de configuración."""
        container = ttk.Frame(self.tab_config)
        container.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)

        # Encabezado
        self.lbl_config_header = ttk.Label(container, text=self.tr("config_header"), style="Section.TLabel", font=("Helvetica", 12, "bold"))
        self.lbl_config_header.pack(anchor="w", pady=(0, 20))

        # --- SECCIÓN DE IDIOMA ---
        self.card_lang = ttk.Frame(container, style="Card.TFrame", padding=15)
        self.card_lang.pack(fill=tk.X, pady=(0, 15))

        self.lbl_lang_section = ttk.Label(self.card_lang, text=self.tr("lang_section"), style="Section.TLabel")
        self.lbl_lang_section.pack(anchor="w", pady=(0, 10))

        btn_lang_frame = ttk.Frame(self.card_lang, style="Card.TFrame")
        btn_lang_frame.pack(anchor="w")

        self.btn_lang_es = ttk.Button(btn_lang_frame, text=self.tr("btn_espanol"), style="Primary.TButton", command=lambda: self.set_language("es"))
        self.btn_lang_es.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_lang_en = ttk.Button(btn_lang_frame, text=self.tr("btn_ingles"), style="Secondary.TButton", command=lambda: self.set_language("en"))
        self.btn_lang_en.pack(side=tk.LEFT)

        # --- SECCIÓN DE TEMA ---
        self.card_theme = ttk.Frame(container, style="Card.TFrame", padding=15)
        self.card_theme.pack(fill=tk.X)

        self.lbl_theme_section = ttk.Label(self.card_theme, text=self.tr("theme_section"), style="Section.TLabel")
        self.lbl_theme_section.pack(anchor="w", pady=(0, 10))

        btn_theme_frame = ttk.Frame(self.card_theme, style="Card.TFrame")
        btn_theme_frame.pack(anchor="w")

        self.btn_theme_light = ttk.Button(btn_theme_frame, text=self.tr("btn_modo_claro"), style="Secondary.TButton", command=lambda: self.set_theme("light"))
        self.btn_theme_light.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_theme_dark = ttk.Button(btn_theme_frame, text=self.tr("btn_modo_oscuro"), style="Primary.TButton", command=lambda: self.set_theme("dark"))
        self.btn_theme_dark.pack(side=tk.LEFT)

        self.actualizar_estados_botones_config()

    def reconstruir_config_tab_textos(self):
        """Actualiza todas las etiquetas y textos dentro de la pestaña de configuración."""
        self.lbl_config_header.configure(text=self.tr("config_header"))
        self.lbl_lang_section.configure(text=self.tr("lang_section"))
        self.lbl_theme_section.configure(text=self.tr("theme_section"))
        self.btn_lang_es.configure(text=self.tr("btn_espanol"))
        self.btn_lang_en.configure(text=self.tr("btn_ingles"))
        self.btn_theme_light.configure(text=self.tr("btn_modo_claro"))
        self.btn_theme_dark.configure(text=self.tr("btn_modo_oscuro"))

    def setup_dark_styles(self):
        self.root.configure(bg="#131326")
        style = ttk.Style()
        style.theme_use("clam")

        # Configurar colores globales en Clam
        style.configure(".", font=("Helvetica", 10), background="#131326", foreground="#ffffff")
        
        # Estilos de Frame
        style.configure("TFrame", background="#131326")
        style.configure("Card.TFrame", background="#1d1d36", relief="flat", borderwidth=0)
        
        # Pestañas (Notebook)
        style.configure("TNotebook", background="#131326", borderwidth=0)
        style.configure("TNotebook.Tab", 
                         background="#1d1d36", 
                         foreground="#a2a2d0", 
                         padding=[15, 6], 
                         font=("Helvetica", 10, "bold"), 
                         borderwidth=0)
        style.map("TNotebook.Tab", 
                  background=[("selected", "#00f2fe")], 
                  foreground=[("selected", "#131326")])

        # Etiquetas
        style.configure("TLabel", background="#131326", foreground="#ffffff")
        style.configure("Card.TLabel", background="#1d1d36", foreground="#ffffff")
        style.configure("Title.TLabel", font=("Helvetica", 15, "bold"), background="#131326", foreground="#ffffff")
        style.configure("Section.TLabel", font=("Helvetica", 12, "bold"), background="#1d1d36", foreground="#ffffff")
        
        # KPIs
        style.configure("KpiNum.TLabel", font=("Helvetica", 20, "bold"), background="#1d1d36", foreground="#00f2fe")
        style.configure("KpiLabel.TLabel", font=("Helvetica", 9), background="#1d1d36", foreground="#a2a2d0")
        
        # Botones
        style.configure("Primary.TButton", 
                        font=("Helvetica", 10, "bold"), 
                        background="#00f2fe", 
                        foreground="#131326", 
                        borderwidth=0, 
                        focuscolor="none",
                        padding=[12, 6])
        style.map("Primary.TButton",
                  background=[("active", "#00dbe6"), ("pressed", "#00c5cf")],
                  foreground=[("active", "#131326"), ("pressed", "#131326")])

        style.configure("Danger.TButton", 
                        font=("Helvetica", 9, "bold"), 
                        background="#ff3366", 
                        foreground="#ffffff", 
                        borderwidth=0, 
                        focuscolor="none",
                        padding=[12, 6])
        style.map("Danger.TButton",
                  background=[("active", "#e62255"), ("pressed", "#cd1144")])

        style.configure("Secondary.TButton", 
                        font=("Helvetica", 9, "bold"), 
                        background="#252547", 
                        foreground="#a2a2d0", 
                        borderwidth=0, 
                        focuscolor="none",
                        padding=[12, 6])
        style.map("Secondary.TButton",
                  background=[("active", "#2d2d54"), ("pressed", "#1f1f3b")])

        # Comboboxes y DateEntry
        style.configure("TCombobox", 
                        fieldbackground="#252547", 
                        background="#252547", 
                        foreground="#ffffff", 
                        arrowcolor="#00f2fe",
                        borderwidth=0,
                        arrowsize=12,
                        relief="flat")
        style.configure("DateEntry", 
                        fieldbackground="#252547", 
                        background="#252547", 
                        foreground="#ffffff", 
                        arrowcolor="#00f2fe",
                        borderwidth=0,
                        arrowsize=12,
                        relief="flat")
        self.root.option_add("*TCombobox*Listbox.background", "#252547")
        self.root.option_add("*TCombobox*Listbox.foreground", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#00f2fe")
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#131326")

        # Scrollbars
        style.configure("Vertical.TScrollbar", gripcount=0, background="#252547", troughcolor="#131326", bordercolor="#131326", arrowcolor="#00f2fe")

        # Treeview (Tabla)
        style.configure("Treeview", 
                        background="#1d1d36", 
                        foreground="#ffffff", 
                        fieldbackground="#1d1d36", 
                        rowheight=28,
                        font=("Helvetica", 9),
                        borderwidth=0)
        style.configure("Treeview.Heading", 
                        font=("Helvetica", 10, "bold"), 
                        background="#252547", 
                        foreground="#a2a2d0", 
                        borderwidth=0)
        style.map("Treeview",
                  background=[("selected", "#00f2fe")],
                  foreground=[("selected", "#131326")])

    def setup_light_styles(self):
        self.primary_color = "#0284c7"
        self.root.configure(bg="#f3f4f6")
        style = ttk.Style()
        style.theme_use("clam")

        # Configurar colores globales en Clam para Modo Claro
        style.configure(".", font=("Helvetica", 10), background="#f3f4f6", foreground="#1f2937")
        
        # Estilos de Frame
        style.configure("TFrame", background="#f3f4f6")
        style.configure("Card.TFrame", background="#ffffff", relief="flat", borderwidth=0)
        
        # Pestañas (Notebook)
        style.configure("TNotebook", background="#f3f4f6", borderwidth=0)
        style.configure("TNotebook.Tab", 
                         background="#ffffff", 
                         foreground="#4b5563", 
                         padding=[15, 6], 
                         font=("Helvetica", 10, "bold"), 
                         borderwidth=0)
        style.map("TNotebook.Tab", 
                  background=[("selected", "#0284c7")], 
                  foreground=[("selected", "#ffffff")])

        # Etiquetas
        style.configure("TLabel", background="#f3f4f6", foreground="#1f2937")
        style.configure("Card.TLabel", background="#ffffff", foreground="#1f2937")
        style.configure("Title.TLabel", font=("Helvetica", 15, "bold"), background="#f3f4f6", foreground="#1f2937")
        style.configure("Section.TLabel", font=("Helvetica", 12, "bold"), background="#ffffff", foreground="#1f2937")
        
        # KPIs
        style.configure("KpiNum.TLabel", font=("Helvetica", 20, "bold"), background="#ffffff", foreground="#0284c7")
        style.configure("KpiLabel.TLabel", font=("Helvetica", 9), background="#ffffff", foreground="#4b5563")
        
        # Botones
        style.configure("Primary.TButton", 
                        font=("Helvetica", 10, "bold"), 
                        background="#0284c7", 
                        foreground="#ffffff", 
                        borderwidth=0, 
                        focuscolor="none",
                        padding=[12, 6])
        style.map("Primary.TButton",
                  background=[("active", "#0369a1"), ("pressed", "#075985")],
                  foreground=[("active", "#ffffff"), ("pressed", "#ffffff")])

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
                        background="#e5e7eb", 
                        foreground="#4b5563", 
                        borderwidth=0, 
                        focuscolor="none",
                        padding=[12, 6])
        style.map("Secondary.TButton",
                  background=[("active", "#d1d5db"), ("pressed", "#9ca3af")])

        # Comboboxes y DateEntry
        style.configure("TCombobox", 
                        fieldbackground="#ffffff", 
                        background="#e5e7eb", 
                        foreground="#1f2937", 
                        arrowcolor="#0284c7",
                        borderwidth=0,
                        arrowsize=12,
                        relief="flat")
        style.configure("DateEntry", 
                        fieldbackground="#ffffff", 
                        background="#e5e7eb", 
                        foreground="#1f2937", 
                        arrowcolor="#0284c7",
                        borderwidth=0,
                        arrowsize=12,
                        relief="flat")
        self.root.option_add("*TCombobox*Listbox.background", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.foreground", "#1f2937")
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#0284c7")
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

        # Scrollbars
        style.configure("Vertical.TScrollbar", gripcount=0, background="#e5e7eb", troughcolor="#f3f4f6", bordercolor="#f3f4f6", arrowcolor="#0284c7")

        # Treeview (Tabla)
        style.configure("Treeview", 
                        background="#ffffff", 
                        foreground="#1f2937", 
                        fieldbackground="#ffffff", 
                        rowheight=28,
                        font=("Helvetica", 9),
                        borderwidth=0)
        style.configure("Treeview.Heading", 
                        font=("Helvetica", 10, "bold"), 
                        background="#e5e7eb", 
                        foreground="#4b5563", 
                        borderwidth=0)
        style.map("Treeview",
                  background=[("selected", "#0284c7")],
                  foreground=[("selected", "#ffffff")])



    def traducir_ui(self):
        self.root.title(self.tr("title"))
        self.lbl_app_title.configure(text=self.tr("title"))
        self.btn_config_nav.configure(text=self.tr("btn_config"))
        self.notebook.tab(0, text=self.tr("tab_ventas"))
        self.notebook.tab(1, text=self.tr("tab_productos"))
        self.notebook.tab(2, text=self.tr("tab_config"))
        
        self.lbl_catalog_title.configure(text=self.tr("catalog_title"))
        self.btn_add_product.configure(text=self.tr("btn_add_product"))
        
        self.inicializar_filtros_ventas()
        self.reconstruir_ventas_tab_textos()
        self.reconstruir_config_tab_textos()
        self.actualizar_vista_ventas()
        self.actualizar_vista_productos()

    def actualizar_colores_widgets(self, widget, bg_color, card_bg, fg_color, muted_fg, entry_bg, entry_fg, border_color):
        widget_class = widget.winfo_class()
        
        if widget_class in ("Tk", "Toplevel"):
            widget.configure(bg=bg_color)
        elif widget_class == "Frame":
            curr_bg = widget.cget("bg")
            if curr_bg in ("#1d1d36", "#ffffff"):
                widget.configure(bg=card_bg)
            else:
                widget.configure(bg=bg_color)
        elif widget_class == "Label":
            curr_bg = widget.cget("bg")
            has_image = False
            try:
                if widget.cget("image"):
                    has_image = True
            except tk.TclError:
                pass
            
            if has_image:
                widget.configure(bg=card_bg)
            else:
                if curr_bg in ("#1d1d36", "#ffffff"):
                    widget.configure(bg=card_bg, fg=fg_color)
                elif curr_bg in ("#252547", "#ffffff") and ("haz clic" in str(widget.cget("text")).lower() or "click" in str(widget.cget("text")).lower() or "arrastra" in str(widget.cget("text")).lower() or "drag" in str(widget.cget("text")).lower()):
                    widget.configure(bg=entry_bg, fg=muted_fg, highlightbackground=border_color)
                elif curr_bg in ("#131326", "#f3f4f6"):
                    widget.configure(bg=bg_color, fg=fg_color)
                else:
                    widget.configure(bg=card_bg, fg=fg_color)
        elif widget_class == "Entry":
            widget.configure(bg=entry_bg, fg=entry_fg, insertbackground=entry_fg,
                             highlightbackground=border_color, highlightcolor=self.primary_color)
        elif widget_class == "Checkbutton":
            widget.configure(bg=card_bg, fg=fg_color, selectcolor=entry_bg,
                             activebackground=card_bg, activeforeground=fg_color)
        elif widget_class == "Canvas":
            curr_bg = widget.cget("bg")
            if curr_bg in ("#1d1d36", "#ffffff"):
                widget.configure(bg=card_bg)
            else:
                widget.configure(bg=bg_color)
                
        for child in widget.winfo_children():
            self.actualizar_colores_widgets(child, bg_color, card_bg, fg_color, muted_fg, entry_bg, entry_fg, border_color)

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

        self.lbl_manual_title = ttk.Label(form_card, text=self.tr("manual_sale_title"), style="Section.TLabel")
        self.lbl_manual_title.pack(anchor="w", pady=(0, 15))

        # Campo: Fecha
        self.lbl_date_select = ttk.Label(form_card, text=self.tr("date_select_label"), style="Card.TLabel")
        self.lbl_date_select.pack(anchor="w", pady=(5, 2))
        self.btn_fecha = ttk.Button(form_card, textvariable=self.fecha_var, style="Secondary.TButton", command=self.abrir_calendario_popup)
        self.btn_fecha.pack(fill=tk.X, pady=(0, 10))

        # Campo: Monto
        self.lbl_amount = ttk.Label(form_card, text=self.tr("amount_label"), style="Card.TLabel")
        self.lbl_amount.pack(anchor="w", pady=(5, 2))
        self.entry_monto = tk.Entry(form_card, textvariable=self.monto_var, bg="#252547", fg="#ffffff", 
                                    insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                                    highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        self.entry_monto.pack(fill=tk.X, pady=(0, 5), ipady=3)
        self.entry_monto.bind("<KeyRelease>", self.calcular_ganancia_auto)

        # Checkbox
        self.cb_auto_calc = tk.Checkbutton(form_card, text=self.tr("auto_calc_label"), 
                                  variable=self.auto_calcular, command=self.trigger_calculo_auto,
                                  bg="#1d1d36", fg="#e4e4e7", selectcolor="#252547", 
                                  activebackground="#1d1d36", activeforeground="#ffffff")
        self.cb_auto_calc.pack(anchor="w", pady=(0, 10))

        # Campo: Ganancia
        self.lbl_profit = ttk.Label(form_card, text=self.tr("profit_label"), style="Card.TLabel")
        self.lbl_profit.pack(anchor="w", pady=(5, 2))
        self.entry_ganancia = tk.Entry(form_card, textvariable=self.ganancia_var, bg="#252547", fg="#ffffff", 
                                       insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                                       highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        self.entry_ganancia.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Campo: Descripción
        self.lbl_desc = ttk.Label(form_card, text=self.tr("desc_label"), style="Card.TLabel")
        self.lbl_desc.pack(anchor="w", pady=(5, 2))
        self.entry_desc = tk.Entry(form_card, textvariable=self.descripcion_var, bg="#252547", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        self.entry_desc.pack(fill=tk.X, pady=(0, 20), ipady=3)

        # Botones
        self.btn_save_sale = ttk.Button(form_card, text=self.tr("btn_save_sale"), style="Primary.TButton", command=self.guardar_venta)
        self.btn_save_sale.pack(fill=tk.X, ipady=5)

        self.btn_clear_fields = ttk.Button(form_card, text=self.tr("btn_clear_fields"), style="Secondary.TButton", command=self.limpiar_formulario_ventas)
        self.btn_clear_fields.pack(fill=tk.X, pady=(10, 0), ipady=4)

        # --- PANEL DERECHO ---
        right_panel = ttk.Frame(container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # 1. Filtros
        filter_card = ttk.Frame(right_panel, style="Card.TFrame", padding=10)
        filter_card.pack(fill=tk.X, pady=(0, 15))

        self.lbl_filter_month = ttk.Label(filter_card, text=self.tr("filter_month_label"), style="Card.TLabel")
        self.lbl_filter_month.pack(side=tk.LEFT, padx=(5, 5))
        self.combo_mes = ttk.Combobox(filter_card, textvariable=self.mes_filtro_var, width=12, state="readonly")
        self.combo_mes.pack(side=tk.LEFT, padx=5)
        self.combo_mes.bind("<<ComboboxSelected>>", lambda e: self.actualizar_vista_ventas())

        self.lbl_filter_year = ttk.Label(filter_card, text=self.tr("filter_year_label"), style="Card.TLabel")
        self.lbl_filter_year.pack(side=tk.LEFT, padx=(15, 5))
        self.combo_anio = ttk.Combobox(filter_card, textvariable=self.anio_filtro_var, width=8, state="readonly")
        self.combo_anio.pack(side=tk.LEFT, padx=5)
        self.combo_anio.bind("<<ComboboxSelected>>", lambda e: self.actualizar_vista_ventas())

        # Checkbutton para filtrar por día
        self.cb_filtrar_dia = tk.Checkbutton(filter_card, text=self.tr("filter_day_label"), 
                                             variable=self.filtrar_dia_var, command=lambda: self.actualizar_vista_ventas(),
                                             bg="#1d1d36", fg="#e4e4e7", selectcolor="#252547", 
                                             activebackground="#1d1d36", activeforeground="#ffffff")
        self.cb_filtrar_dia.pack(side=tk.LEFT, padx=(20, 5))

        # 2. Resumen KPIs
        kpi_container = ttk.Frame(right_panel)
        kpi_container.pack(fill=tk.X, pady=(0, 15))

        self.card_ventas = ttk.Frame(kpi_container, style="Card.TFrame", width=185, height=85)
        self.card_ventas.pack_propagate(False)
        self.card_ventas.pack(side=tk.LEFT, padx=(0, 10))
        # Tira de acento
        accent_ventas = tk.Canvas(self.card_ventas, width=3, bg="#1d1d36", highlightthickness=0)
        accent_ventas.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 2))
        accent_ventas.create_line(0, 0, 0, 1000, fill="#00f2fe", width=3)
        
        cv_content = ttk.Frame(self.card_ventas, style="Card.TFrame")
        cv_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.lbl_cant_ventas = ttk.Label(cv_content, text="0", style="KpiNum.TLabel", foreground="#00f2fe")
        self.lbl_cant_ventas.pack(anchor="center", pady=(15, 0))
        self.lbl_cant_ventas_titulo = ttk.Label(cv_content, text=self.tr("kpi_sales_month"), style="KpiLabel.TLabel")
        self.lbl_cant_ventas_titulo.pack(anchor="center")

        self.card_facturado = ttk.Frame(kpi_container, style="Card.TFrame", width=185, height=85)
        self.card_facturado.pack_propagate(False)
        self.card_facturado.pack(side=tk.LEFT, padx=(0, 10))
        # Tira de acento
        accent_fact = tk.Canvas(self.card_facturado, width=3, bg="#1d1d36", highlightthickness=0)
        accent_fact.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 2))
        accent_fact.create_line(0, 0, 0, 1000, fill="#00e676", width=3)
        
        cf_content = ttk.Frame(self.card_facturado, style="Card.TFrame")
        cf_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.lbl_total_facturado = ttk.Label(cf_content, text="$0.00", style="KpiNum.TLabel", foreground="#00e676")
        self.lbl_total_facturado.pack(anchor="center", pady=(15, 0))
        self.lbl_total_facturado_titulo = ttk.Label(cf_content, text=self.tr("kpi_billed"), style="KpiLabel.TLabel")
        self.lbl_total_facturado_titulo.pack(anchor="center")

        self.card_neto = ttk.Frame(kpi_container, style="Card.TFrame", width=185, height=85)
        self.card_neto.pack_propagate(False)
        self.card_neto.pack(side=tk.LEFT, padx=(0, 10))
        # Tira de acento
        accent_neto = tk.Canvas(self.card_neto, width=3, bg="#1d1d36", highlightthickness=0)
        accent_neto.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 2))
        accent_neto.create_line(0, 0, 0, 1000, fill="#f59e0b", width=3)
        
        cn_content = ttk.Frame(self.card_neto, style="Card.TFrame")
        cn_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.lbl_total_neto = ttk.Label(cn_content, text="$0.00", style="KpiNum.TLabel", foreground="#f59e0b")
        self.lbl_total_neto.pack(anchor="center", pady=(15, 0))
        self.lbl_total_neto_titulo = ttk.Label(cn_content, text=self.tr("kpi_net"), style="KpiLabel.TLabel")
        self.lbl_total_neto_titulo.pack(anchor="center")

        self.card_ganancia_20 = ttk.Frame(kpi_container, style="Card.TFrame", width=185, height=85)
        self.card_ganancia_20.pack_propagate(False)
        self.card_ganancia_20.pack(side=tk.LEFT)
        # Tira de acento
        accent_gan = tk.Canvas(self.card_ganancia_20, width=3, bg="#1d1d36", highlightthickness=0)
        accent_gan.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 2))
        accent_gan.create_line(0, 0, 0, 1000, fill="#3b82f6", width=3)
        
        cg_content = ttk.Frame(self.card_ganancia_20, style="Card.TFrame")
        cg_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.lbl_ganancia_20 = ttk.Label(cg_content, text="$0.00", style="KpiNum.TLabel", foreground="#3b82f6")
        self.lbl_ganancia_20.pack(anchor="center", pady=(15, 0))
        self.lbl_ganancia_20_titulo = ttk.Label(cg_content, text=self.tr("kpi_profit"), style="KpiLabel.TLabel")
        self.lbl_ganancia_20_titulo.pack(anchor="center")

        # 3. Listado Treeview
        table_card = ttk.Frame(right_panel, style="Card.TFrame", padding=15)
        table_card.pack(fill=tk.BOTH, expand=True)

        self.lbl_history_title = ttk.Label(table_card, text=self.tr("history_title"), style="Section.TLabel")
        self.lbl_history_title.pack(anchor="w", pady=(0, 10))

        tree_frame = ttk.Frame(table_card)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        columnas = ("id", "fecha", "monto", "ganancia", "descripcion")
        self.tabla = ttk.Treeview(tree_frame, columns=columnas, show="headings", yscrollcommand=scrollbar.set)
        
        self.tabla.heading("id", text=self.tr("col_id"))
        self.tabla.heading("fecha", text=self.tr("col_date"))
        self.tabla.heading("monto", text=self.tr("col_amount"))
        self.tabla.heading("ganancia", text=self.tr("col_profit"))
        self.tabla.heading("descripcion", text=self.tr("col_desc"))

        self.tabla.column("id", width=50, minwidth=40, anchor="center")
        self.tabla.column("fecha", width=100, minwidth=90, anchor="center")
        self.tabla.column("monto", width=120, minwidth=100, anchor="e")
        self.tabla.column("ganancia", width=120, minwidth=100, anchor="e")
        self.tabla.column("descripcion", width=250, minwidth=180, anchor="w")

        self.tabla.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tabla.yview)

        table_actions = ttk.Frame(table_card, style="Card.TFrame")
        table_actions.pack(fill=tk.X, pady=(12, 0))
        
        self.btn_delete_sale = ttk.Button(table_actions, text=self.tr("btn_delete_sale"), 
                                  style="Danger.TButton", command=self.eliminar_venta_seleccionada)
        self.btn_delete_sale.pack(side=tk.RIGHT, ipady=3)

    def reconstruir_ventas_tab_textos(self):
        self.lbl_manual_title.configure(text=self.tr("manual_sale_title"))
        self.lbl_date_select.configure(text=self.tr("date_select_label"))
        self.lbl_amount.configure(text=self.tr("amount_label"))
        self.cb_auto_calc.configure(text=self.tr("auto_calc_label"))
        self.lbl_profit.configure(text=self.tr("profit_label"))
        self.lbl_desc.configure(text=self.tr("desc_label"))
        self.btn_save_sale.configure(text=self.tr("btn_save_sale"))
        self.btn_clear_fields.configure(text=self.tr("btn_clear_fields"))
        
        self.lbl_filter_month.configure(text=self.tr("filter_month_label"))
        self.lbl_filter_year.configure(text=self.tr("filter_year_label"))
        self.cb_filtrar_dia.configure(text=self.tr("filter_day_label"))
        
        if self.filtrar_dia_var.get():
            self.lbl_cant_ventas_titulo.configure(text=self.tr("kpi_sales_day"))
        else:
            self.lbl_cant_ventas_titulo.configure(text=self.tr("kpi_sales_month"))
        self.lbl_total_facturado_titulo.configure(text=self.tr("kpi_billed"))
        self.lbl_total_neto_titulo.configure(text=self.tr("kpi_net"))
        self.lbl_ganancia_20_titulo.configure(text=self.tr("kpi_profit"))
        
        self.lbl_history_title.configure(text=self.tr("history_title"))
        self.tabla.heading("id", text=self.tr("col_id"))
        self.tabla.heading("fecha", text=self.tr("col_date"))
        self.tabla.heading("monto", text=self.tr("col_amount"))
        self.tabla.heading("ganancia", text=self.tr("col_profit"))
        self.tabla.heading("descripcion", text=self.tr("col_desc"))
        self.btn_delete_sale.configure(text=self.tr("btn_delete_sale"))

    # ==========================================
    # --- MAQUETADO PESTAÑA PRODUCTOS ---
    # ==========================================
    def build_productos_tab(self):
        container = ttk.Frame(self.tab_productos)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Encabezado con título a la izquierda y el botón "+" a la derecha
        header_card = ttk.Frame(container, style="Card.TFrame", padding=12)
        header_card.pack(fill=tk.X, pady=(0, 15))
        
        self.lbl_catalog_title = ttk.Label(header_card, text=self.tr("catalog_title"), style="Section.TLabel")
        self.lbl_catalog_title.pack(side=tk.LEFT, anchor="center")
        
        self.btn_add_product = ttk.Button(
            header_card, text=self.tr("btn_add_product"), style="Primary.TButton",
            command=self.abrir_modal_nuevo_producto
        )
        self.btn_add_product.pack(side=tk.RIGHT, anchor="center")

        # Contenedor Desplazable
        self.scroll_frame = ScrollableFrame(container)
        self.scroll_frame.pack(fill=tk.BOTH, expand=True)

    # ==========================================
    # --- VENTANA MODAL PARA NUEVO PRODUCTO ---
    # ==========================================
    def abrir_modal_nuevo_producto(self):
        modal = tk.Toplevel(self.root)
        modal.title(self.tr("modal_new_title"))
        modal.geometry("400x530")
        modal.configure(bg="#131326")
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

        content_frame = tk.Frame(modal, bg="#1d1d36", padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        tk.Label(content_frame, text=self.tr("modal_new_header"), font=("Helvetica", 14, "bold"), 
                 bg="#1d1d36", fg="#ffffff").pack(anchor="w", pady=(0, 15))

        # Nombre
        tk.Label(content_frame, text=self.tr("field_name"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        ent_nombre = tk.Entry(content_frame, textvariable=var_nombre, bg="#252547", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        ent_nombre.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Precio
        tk.Label(content_frame, text=self.tr("field_price"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        ent_precio = tk.Entry(content_frame, textvariable=var_precio, bg="#252547", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        ent_precio.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Costo
        tk.Label(content_frame, text=self.tr("field_cost"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        ent_costo = tk.Entry(content_frame, textvariable=var_costo, bg="#252547", fg="#ffffff", 
                             insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                             highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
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
        tk.Label(content_frame, text=self.tr("field_stock_init"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        ent_stock = tk.Entry(content_frame, textvariable=var_stock, bg="#252547", fg="#ffffff", 
                             insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                             highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        ent_stock.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Explorador de Imagen y Drop Zone
        tk.Label(content_frame, text=self.tr("field_image"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        
        drop_box = tk.Label(content_frame, 
                            text=self.tr("drag_drop"), 
                            bg="#252547", fg="#a2a2d0", 
                            relief="solid", bd=1, 
                            highlightthickness=1, highlightbackground="#2d2d54",
                            font=("Helvetica", 9), 
                            pady=12, cursor="hand2")
        drop_box.pack(fill=tk.X, pady=(0, 20))

        def actualizar_imagen_seleccionada(fpath):
            var_img_path.set(fpath)
            fname = os.path.basename(fpath)
            if len(fname) > 30:
                fname = fname[:27] + "..."
            drop_box.config(text=self.tr("drag_drop_selected", filename=fname), fg="#00e676", bg="#252547")

        def examinar_imagen():
            fpath = filedialog.askopenfilename(
                parent=modal,
                title=self.tr("field_image"),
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
        footer = tk.Frame(content_frame, bg="#1d1d36")
        footer.pack(fill=tk.X, side=tk.BOTTOM, pady=(15, 0))

        def guardar_desde_modal():
            nombre = var_nombre.get().strip()
            precio_str = var_precio.get().strip()
            costo_str = var_costo.get().strip()
            stock_str = var_stock.get().strip()
            img_sel_path = var_img_path.get().strip()

            if not nombre:
                messagebox.showerror(self.tr("validation_err"), self.tr("name_req"), parent=modal)
                return

            try:
                precio = float(precio_str)
                if precio <= 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror(self.tr("validation_err"), self.tr("price_pos"), parent=modal)
                return

            costo = 0.0
            if costo_str:
                try:
                    costo = float(costo_str)
                    if costo < 0:
                        raise ValueError()
                except ValueError:
                    messagebox.showerror(self.tr("validation_err"), self.tr("cost_pos"), parent=modal)
                    return

            try:
                stock = int(stock_str)
                if stock < 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror(self.tr("validation_err"), self.tr("stock_pos"), parent=modal)
                return

            imagen_final = self.guardar_imagen_local(img_sel_path)

            try:
                database.registrar_producto(nombre, precio, costo, stock, imagen_final)
                messagebox.showinfo(self.tr("success"), self.tr("added_ok", nombre=nombre), parent=modal)
                modal.destroy()
                self.actualizar_vista_productos()
            except Exception as e:
                messagebox.showerror("Error", self.tr("save_err", e=e), parent=modal)

        btn_cancelar = ttk.Button(footer, text=self.tr("btn_cancel"), style="Secondary.TButton", command=modal.destroy)
        btn_cancelar.pack(side=tk.RIGHT, padx=5, ipady=3)

        btn_guardar = ttk.Button(footer, text=self.tr("btn_save_prod"), style="Primary.TButton", command=guardar_desde_modal)
        btn_guardar.pack(side=tk.RIGHT, padx=5, ipady=3)

        if self.current_theme == "light":
            self.actualizar_colores_widgets(
                modal, 
                bg_color="#f3f4f6", 
                card_bg="#ffffff", 
                fg_color="#1f2937", 
                muted_fg="#4b5563", 
                entry_bg="#ffffff", 
                entry_fg="#1f2937", 
                border_color="#d1d5db"
            )
        else:
            self.actualizar_colores_widgets(
                modal, 
                bg_color="#131326", 
                card_bg="#1d1d36", 
                fg_color="#ffffff", 
                muted_fg="#a2a2d0", 
                entry_bg="#252547", 
                entry_fg="#ffffff", 
                border_color="#2d2d54"
            )

    # ==========================================
    # --- VENTANA MODAL PARA EDITAR PRODUCTO ---
    # ==========================================
    def abrir_modal_editar_producto(self, id_producto):
        prod = database.obtener_producto_por_id(id_producto)
        if not prod:
            messagebox.showerror("Error", self.tr("edit_not_found"))
            return

        id_prod, nombre_act, precio_act, costo_act, stock_act, img_path_act = prod

        modal = tk.Toplevel(self.root)
        modal.title(self.tr("modal_edit_title"))
        modal.geometry("400x530")
        modal.configure(bg="#131326")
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

        content_frame = tk.Frame(modal, bg="#1d1d36", padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        tk.Label(content_frame, text=self.tr("modal_edit_header"), font=("Helvetica", 14, "bold"), 
                 bg="#1d1d36", fg="#ffffff").pack(anchor="w", pady=(0, 15))

        # Nombre
        tk.Label(content_frame, text=self.tr("field_name"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        ent_nombre = tk.Entry(content_frame, textvariable=var_nombre, bg="#252547", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        ent_nombre.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Precio
        tk.Label(content_frame, text=self.tr("field_price"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        ent_precio = tk.Entry(content_frame, textvariable=var_precio, bg="#252547", fg="#ffffff", 
                              insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                              highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        ent_precio.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Costo
        tk.Label(content_frame, text=self.tr("field_cost"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        ent_costo = tk.Entry(content_frame, textvariable=var_costo, bg="#252547", fg="#ffffff", 
                             insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                             highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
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
        tk.Label(content_frame, text=self.tr("field_stock_curr"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        ent_stock = tk.Entry(content_frame, textvariable=var_stock, bg="#252547", fg="#ffffff", 
                             insertbackground="#ffffff", relief="flat", bd=0, font=("Helvetica", 10),
                             highlightthickness=1, highlightbackground="#2d2d54", highlightcolor=self.primary_color)
        ent_stock.pack(fill=tk.X, pady=(0, 10), ipady=3)

        # Explorador de Imagen y Drop Zone
        tk.Label(content_frame, text=self.tr("field_image"), bg="#1d1d36", fg="#a2a2d0").pack(anchor="w", pady=(5, 2))
        
        drop_box = tk.Label(content_frame, 
                            text=self.tr("drag_drop"), 
                            bg="#252547", fg="#a2a2d0", 
                            relief="solid", bd=1, 
                            highlightthickness=1, highlightbackground="#2d2d54",
                            font=("Helvetica", 9), 
                            pady=12, cursor="hand2")
        drop_box.pack(fill=tk.X, pady=(0, 20))

        def actualizar_imagen_seleccionada(fpath):
            var_img_path.set(fpath)
            fname = os.path.basename(fpath)
            if len(fname) > 30:
                fname = fname[:27] + "..."
            drop_box.config(text=self.tr("drag_drop_selected", filename=fname), fg="#00e676", bg="#252547")

        def examinar_imagen():
            fpath = filedialog.askopenfilename(
                parent=modal,
                title=self.tr("field_image"),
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
        footer = tk.Frame(content_frame, bg="#1d1d36")
        footer.pack(fill=tk.X, side=tk.BOTTOM, pady=(15, 0))

        def guardar_desde_modal():
            nombre = var_nombre.get().strip()
            precio_str = var_precio.get().strip()
            costo_str = var_costo.get().strip()
            stock_str = var_stock.get().strip()
            img_sel_path = var_img_path.get().strip()

            if not nombre:
                messagebox.showerror(self.tr("validation_err"), self.tr("name_req"), parent=modal)
                return

            try:
                precio = float(precio_str)
                if precio <= 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror(self.tr("validation_err"), self.tr("price_pos"), parent=modal)
                return

            costo = 0.0
            if costo_str:
                try:
                    costo = float(costo_str)
                    if costo < 0:
                        raise ValueError()
                except ValueError:
                    messagebox.showerror(self.tr("validation_err"), self.tr("cost_pos"), parent=modal)
                    return

            try:
                stock = int(stock_str)
                if stock < 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror(self.tr("validation_err"), self.tr("stock_pos"), parent=modal)
                return

            # Si cambió de imagen o es una ruta externa, copiarla
            if img_sel_path != img_path_act:
                imagen_final = self.guardar_imagen_local(img_sel_path)
            else:
                imagen_final = img_path_act

            try:
                database.actualizar_producto(id_producto, nombre, precio, costo, stock, imagen_final)
                messagebox.showinfo(self.tr("success"), self.tr("updated_ok", nombre=nombre), parent=modal)
                modal.destroy()
                self.actualizar_vista_productos()
            except Exception as e:
                messagebox.showerror("Error", self.tr("save_err", e=e), parent=modal)

        btn_cancelar = ttk.Button(footer, text=self.tr("btn_cancel"), style="Secondary.TButton", command=modal.destroy)
        btn_cancelar.pack(side=tk.RIGHT, padx=5, ipady=3)

        btn_guardar = ttk.Button(footer, text=self.tr("btn_save_changes"), style="Primary.TButton", command=guardar_desde_modal)
        btn_guardar.pack(side=tk.RIGHT, padx=5, ipady=3)

        if self.current_theme == "light":
            self.actualizar_colores_widgets(
                modal, 
                bg_color="#f3f4f6", 
                card_bg="#ffffff", 
                fg_color="#1f2937", 
                muted_fg="#4b5563", 
                entry_bg="#ffffff", 
                entry_fg="#1f2937", 
                border_color="#d1d5db"
            )
        else:
            self.actualizar_colores_widgets(
                modal, 
                bg_color="#131326", 
                card_bg="#1d1d36", 
                fg_color="#ffffff", 
                muted_fg="#a2a2d0", 
                entry_bg="#252547", 
                entry_fg="#ffffff", 
                border_color="#2d2d54"
            )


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
        canvas_img = tk.Canvas(parent, width=64, height=64, bg="#252547", bd=0, highlightthickness=0)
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
            lbl_vacio = ttk.Label(container, text=self.tr("no_products"), 
                                  font=("Helvetica", 11, "italic"), foreground="#a1a1aa")
            lbl_vacio.pack(pady=40)
            return

        for p in productos:
            id_prod, nombre, precio, costo, stock, img_path = p

            card = ttk.Frame(container, style="Card.TFrame", padding=10)
            card.pack(fill=tk.X, pady=(0, 10))

            # Tira de acento en el lateral izquierdo
            accent = tk.Canvas(card, width=4, bg=self.get_card_bg(), highlightthickness=0)
            accent.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
            accent.create_line(0, 0, 0, 1000, fill="#00f2fe", width=4)

            # Columna 1: Imagen o Canvas Placeholder
            if img_path:
                img_thumb = self.cargar_imagen_thumbnail(img_path)
                if img_thumb:
                    lbl_img = tk.Label(card, image=img_thumb, bg=self.get_card_bg())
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

            lbl_precios = ttk.Label(details_frame, text=self.tr("prod_price_cost", precio=precio, costo=costo), 
                                    style="Card.TLabel", foreground="#a2a2d0", font=("Helvetica", 9))
            lbl_precios.pack(anchor="w", pady=(0, 4))

            if stock == 0:
                stock_color = "#ff3366"
            elif stock < 5:
                stock_color = "#f59e0b"
            else:
                stock_color = "#00e676"

            lbl_stock = tk.Label(details_frame, text=self.tr("prod_stock", stock=stock), bg=self.get_card_bg(), fg=stock_color, 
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
                controls_frame, text=self.tr("btn_sell"), style="Primary.TButton",
                command=lambda id_=id_prod, st_=stock, n_=nombre, p_=precio, c_=costo: self.vender_producto(id_, st_, n_, p_, c_)
            )
            btn_vender.pack(side=tk.LEFT, padx=(0, 15), ipady=3)

            # Botón Editar
            btn_editar = ttk.Button(
                controls_frame, text=self.tr("btn_edit"), style="Secondary.TButton",
                command=lambda id_=id_prod: self.abrir_modal_editar_producto(id_)
            )
            btn_editar.pack(side=tk.LEFT, padx=(0, 15), ipady=3)

            # Botón Eliminar
            btn_borrar = ttk.Button(
                controls_frame, text=self.tr("btn_delete"), style="Danger.TButton",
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
            messagebox.showerror("Error", self.tr("stock_update_err", e=e))

    def vender_producto(self, id_producto, stock_actual, nombre, precio, costo):
        if stock_actual <= 0:
            messagebox.showwarning(self.tr("stock_out_title"), self.tr("stock_out_desc", nombre=nombre))
            return

        try:
            database.actualizar_stock(id_producto, stock_actual - 1)
            
            fecha_hoy = datetime.date.today().strftime("%Y-%m-%d")
            ganancia = precio - costo
            descripcion = f"Venta: {nombre}" if self.current_lang == "es" else f"Sale: {nombre}"
            database.registrar_venta(fecha_hoy, precio, ganancia, descripcion)

            self.actualizar_vista_productos()
            self.actualizar_vista_ventas()
            
            messagebox.showinfo(self.tr("sell_success_title"), self.tr("sell_success_desc", nombre=nombre, precio=precio))
        except Exception as e:
            messagebox.showerror("Error", self.tr("sell_err", e=e))

    def eliminar_producto(self, id_producto, nombre):
        confirmar = messagebox.askyesno(
            self.tr("confirm_delete_title"), 
            self.tr("confirm_delete_desc", nombre=nombre)
        )
        if confirmar:
            try:
                database.eliminar_producto(id_producto)
                self.actualizar_vista_productos()
            except Exception as e:
                messagebox.showerror("Error", self.tr("save_err", e=e))

    # ==========================================
    # --- LOGICA Y ACCIONES DE VENTAS ---
    # ==========================================
    def inicializar_filtros_ventas(self):
        months_list = MONTHS_EN if self.current_lang == "en" else MONTHS_ES
        meses = [
            ("01", months_list[0]), ("02", months_list[1]), ("03", months_list[2]), ("04", months_list[3]),
            ("05", months_list[4]), ("06", months_list[5]), ("07", months_list[6]), ("08", months_list[7]),
            ("09", months_list[8]), ("10", months_list[9]), ("11", months_list[10]), ("12", months_list[11])
        ]
        
        self.meses_nombres = {m[1]: m[0] for m in meses}
        
        # Guardar seleccion previa
        prev_mes = self.mes_filtro_var.get()
        
        self.combo_mes["values"] = [m[1] for m in meses]
        
        # Restaurar seleccion si es posible
        if prev_mes:
            old_list = MONTHS_ES if self.current_lang == "en" else MONTHS_EN
            try:
                idx = old_list.index(prev_mes)
                self.combo_mes.set(months_list[idx])
            except ValueError:
                mes_actual_num = datetime.date.today().strftime("%m")
                mes_actual_nombre = [m[1] for m in meses if m[0] == mes_actual_num][0]
                self.combo_mes.set(mes_actual_nombre)
        else:
            mes_actual_num = datetime.date.today().strftime("%m")
            mes_actual_nombre = [m[1] for m in meses if m[0] == mes_actual_num][0]
            self.combo_mes.set(mes_actual_nombre)

        anio_actual = datetime.date.today().year
        anios = [str(a) for a in range(anio_actual - 3, anio_actual + 4)]
        self.combo_anio["values"] = anios
        if not self.anio_filtro_var.get():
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
            messagebox.showerror("Error", self.tr("date_format_err"))
            return

        try:
            monto = float(monto_str)
            if monto <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", self.tr("amount_pos_err"))
            return

        try:
            ganancia = float(ganancia_str)
            if ganancia < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", self.tr("profit_pos_err"))
            return

        try:
            database.registrar_venta(fecha, monto, ganancia, descripcion)
            messagebox.showinfo(self.tr("success"), self.tr("manual_sale_success"))
            self.limpiar_formulario_ventas()
            self.actualizar_vista_ventas()
        except Exception as e:
            messagebox.showerror("Error", self.tr("save_err", e=e))

    def actualizar_vista_ventas(self):
        mes_nombre = self.combo_mes.get()
        mes_num = self.meses_nombres.get(mes_nombre)
        anio = self.combo_anio.get()

        if not mes_num or not anio:
            return

        if self.filtrar_dia_var.get():
            fecha_sel = self.fecha_var.get()
            ventas = database.obtener_ventas_del_dia(fecha_sel)
            cantidad = len(ventas)
            monto_total = sum(v[2] for v in ventas)
            self.lbl_cant_ventas_titulo.config(text=self.tr("kpi_sales_day"))
        else:
            cantidad, monto_total, _ = database.obtener_resumen_mensual(mes_num, anio)
            ventas = database.obtener_ventas_del_mes(mes_num, anio)
            self.lbl_cant_ventas_titulo.config(text=self.tr("kpi_sales_month"))
        
        # Calcular valores requeridos con el 20%
        total_neto = monto_total * 0.80
        ganancia_20 = monto_total * 0.20

        self.lbl_cant_ventas.config(text=str(cantidad))
        self.lbl_total_facturado.config(text=f"${monto_total:,.2f}")
        self.lbl_total_neto.config(text=f"${total_neto:,.2f}")
        self.lbl_ganancia_20.config(text=f"${ganancia_20:,.2f}")

        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for v in ventas:
            monto_fmt = f"${v[2]:,.2f}"
            ganancia_fmt = f"${v[3]:,.2f}"
            self.tabla.insert("", tk.END, values=(v[0], v[1], monto_fmt, ganancia_fmt, v[4]))

    def eliminar_venta_seleccionada(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning(self.tr("attention"), self.tr("delete_sale_select_err"))
            return

        confirmar = messagebox.askyesno(self.tr("delete_sale_confirm_title"), 
                                        self.tr("delete_sale_confirm_desc"))
        if confirmar:
            try:
                for item in seleccion:
                    valores = self.tabla.item(item, "values")
                    id_venta = valores[0]
                    database.eliminar_venta(id_venta)
                
                messagebox.showinfo(self.tr("success"), self.tr("delete_sale_success"))
                self.actualizar_vista_ventas()
            except Exception as e:
                messagebox.showerror("Error", self.tr("delete_sale_err", e=e))

    def abrir_calendario_popup(self):
        modal = tk.Toplevel(self.root)
        modal.title(self.tr("cal_modal_title"))
        modal.geometry("300x350")
        modal.configure(bg="#131326")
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

        if self.current_theme == "light":
            cal_bg = '#0284c7'
            cal_fg = '#ffffff'
            headers_bg = '#e5e7eb'
            headers_fg = '#4b5563'
            select_bg = '#0284c7'
            select_fg = '#ffffff'
            normal_bg = '#ffffff'
            normal_fg = '#1f2937'
            weekend_bg = '#f3f4f6'
            weekend_fg = '#4b5563'
            other_bg = '#f3f4f6'
            other_fg = '#d1d5db'
            app_bg = '#f3f4f6'
        else:
            cal_bg = '#00f2fe'
            cal_fg = '#131326'
            headers_bg = '#252547'
            headers_fg = '#ffffff'
            select_bg = '#3b82f6'
            select_fg = '#ffffff'
            normal_bg = '#1d1d36'
            normal_fg = '#ffffff'
            weekend_bg = '#1d1d36'
            weekend_fg = '#a2a2d0'
            other_bg = '#1d1d36'
            other_fg = '#2d2d54'
            app_bg = '#131326'

        cal = Calendar(modal, 
                       selectmode='day',
                       year=anio,
                       month=mes,
                       day=dia,
                       background=cal_bg,
                       foreground=cal_fg, 
                       headersbackground=headers_bg,
                       headersforeground=headers_fg,
                       selectbackground=select_bg,
                       selectforeground=select_fg,
                       normalbackground=normal_bg,
                       normalforeground=normal_fg,
                       weekendbackground=weekend_bg,
                       weekendforeground=weekend_fg,
                       othermonthbackground=other_bg,
                       othermonthforeground=other_fg,
                       date_pattern='yyyy-mm-dd',
                       showweeknumbers=False)
        cal.pack(pady=15, padx=15, fill=tk.BOTH, expand=True)

        footer = tk.Frame(modal, bg=app_bg)
        footer.pack(fill=tk.X, side=tk.BOTTOM, pady=(0, 15), padx=15)

        def confirmar():
            self.fecha_var.set(cal.get_date())
            modal.destroy()
            self.actualizar_vista_ventas()

        btn_cancelar = ttk.Button(footer, text=self.tr("btn_cancel"), style="Secondary.TButton", command=modal.destroy)
        btn_cancelar.pack(side=tk.RIGHT, padx=5)

        btn_aceptar = ttk.Button(footer, text=self.tr("btn_accept"), style="Primary.TButton", command=confirmar)
        btn_aceptar.pack(side=tk.RIGHT, padx=5)

        if self.current_theme == "light":
            self.actualizar_colores_widgets(
                modal, 
                bg_color="#f3f4f6", 
                card_bg="#ffffff", 
                fg_color="#1f2937", 
                muted_fg="#4b5563", 
                entry_bg="#ffffff", 
                entry_fg="#1f2937", 
                border_color="#d1d5db"
            )
        else:
            self.actualizar_colores_widgets(
                modal, 
                bg_color="#131326", 
                card_bg="#1d1d36", 
                fg_color="#ffffff", 
                muted_fg="#a2a2d0", 
                entry_bg="#252547", 
                entry_fg="#ffffff", 
                border_color="#2d2d54"
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = VentasApp(root)
    app.trigger_calculo_auto()
    root.mainloop()
