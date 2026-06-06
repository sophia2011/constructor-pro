# =============================================================================
#  CONSTRUCTOR PRO  ·  Sistema de Control de Obras (Multiobra / Multiusuario)
#  SONA CONSTRUCTORA DEL MAYAB
#
#  Archivo único: app.py  ·  Tecnología: Streamlit + Pandas + Plotly
#  Base de datos en la nube GRATIS: Google Sheets (ver sección PRODUCCIÓN)
#
#  -------------------------------------------------------------------------
#  INSTALACIÓN DE LIBRERÍAS (ejecutar una sola vez en la terminal):
#
#       pip install streamlit pandas plotly
#
#  (OPCIONAL, solo si vas a conectar Google Sheets en producción):
#       pip install st-gsheets-connection gspread
#
#  PARA CORRER LA APP EN TU COMPUTADORA:
#       streamlit run app.py
#  -------------------------------------------------------------------------
#  Los datos de ejemplo provienen del archivo real "COB TUXTLA.xlsx".
# =============================================================================

from datetime import date, datetime, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =============================================================================
# 1) CONFIGURACIÓN GENERAL DE LA PÁGINA
# =============================================================================
st.set_page_config(
    page_title="Constructor PRO · Control de Obras",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Fecha de referencia para los cálculos (hoy). Cambia sola cada día.
HOY = date.today()

# Paleta de colores con acabado mate (minimalista y profesional)
COLOR_PRIMARIO = "#2F6F6A"   # Verde petróleo mate
COLOR_ACENTO = "#C9842B"     # Ámbar mate
COLOR_OK = "#4F8A5B"         # Verde "completado"
COLOR_ALERTA = "#B4554C"     # Rojo terracota mate
PALETA = ["#2F6F6A", "#C9842B", "#5B8A72", "#8C5E58", "#3E5C76", "#A0A083"]


# =============================================================================
# 2) ESTILOS VISUALES (CSS) — DISEÑO LIMPIO, MODERNO Y MATE
# =============================================================================
def inyectar_estilos() -> None:
    """Inyecta CSS personalizado para dar un acabado minimalista y mate."""
    st.markdown(
        """
        <style>
            /* Tipografía y fondo general */
            html, body, [class*="css"] { font-family: 'Segoe UI', system-ui, sans-serif; }
            .stApp { background-color: #F4F2EE; }   /* off-white mate */

            /* Encabezado de marca */
            .marca-titulo {
                font-size: 1.55rem; font-weight: 700; color: #2A2A28;
                letter-spacing: .3px; margin-bottom: 0;
            }
            .marca-sub { color: #7A766E; font-size: .9rem; margin-top: -4px; }

            /* Tarjetas (cards) */
            .tarjeta {
                background: #FFFFFF; border: 1px solid #E6E2DA;
                border-radius: 14px; padding: 18px 20px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.04);
            }

            /* Métricas (KPIs) de Streamlit */
            div[data-testid="stMetric"] {
                background: #FFFFFF; border: 1px solid #E6E2DA;
                border-radius: 14px; padding: 16px 18px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.04);
            }
            div[data-testid="stMetricLabel"] p {
                color: #7A766E; font-size: .82rem; font-weight: 600;
                text-transform: uppercase; letter-spacing: .4px;
            }
            div[data-testid="stMetricValue"] { color: #2F6F6A; font-weight: 700; }

            /* Botones */
            .stButton>button, .stFormSubmitButton>button {
                background: #2F6F6A; color: #FFFFFF; border: 0;
                border-radius: 10px; padding: 8px 18px; font-weight: 600;
            }
            .stButton>button:hover, .stFormSubmitButton>button:hover {
                background: #255853; color: #FFFFFF;
            }

            /* Encabezados de sección */
            h2, h3 { color: #2A2A28 !important; }

            /* Etiqueta de rol en la barra lateral */
            .chip {
                display:inline-block; background:#EDE8DF; color:#5A5650;
                border-radius:999px; padding:4px 12px; font-size:.78rem;
                font-weight:600; margin-top:6px;
            }

            /* Ocultar menú y footer de Streamlit para verse como app dedicada */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


# =============================================================================
# 3) DATOS SEMILLA EN MEMORIA (pandas.DataFrame)
#    -> En producción estos DataFrames se reemplazan por Google Sheets.
#    -> Los números de la obra de Tuxtla son REALES (archivo COB TUXTLA.xlsx).
# =============================================================================
def datos_proyectos() -> pd.DataFrame:
    """Catálogo maestro de obras (metadatos de cada proyecto)."""
    filas = [
        {
            "obra": "Remodelación Oficinas Tuxtla (TGZ01-TGZ02)",
            "cliente": "Impulsora de Transporte Mexicanos",
            "ubicacion": "Tuxtla Gutiérrez, Chiapas",
            "ingeniero": "Ing. Edwyn Patrón",
            "presupuesto": 1_508_203.07,
            "fecha_inicio": date(2026, 5, 12),
            "fecha_fin": date(2026, 7, 31),
        },
        {
            "obra": "Complejo Industrial Chiapas",
            "cliente": "Grupo Logístico del Sureste",
            "ubicacion": "Berriozábal, Chiapas",
            "ingeniero": "Ing. Carlos Díaz",
            "presupuesto": 4_250_000.00,
            "fecha_inicio": date(2026, 4, 1),
            "fecha_fin": date(2026, 10, 15),
        },
        {
            "obra": "Residencial Altabrisa",
            "cliente": "Inmobiliaria Altabrisa S.A.",
            "ubicacion": "Mérida, Yucatán",
            "ingeniero": "Arq. Héctor Rivas",
            "presupuesto": 2_980_000.00,
            "fecha_inicio": date(2026, 3, 10),
            "fecha_fin": date(2026, 9, 30),
        },
    ]
    return pd.DataFrame(filas)


def datos_etapas() -> dict:
    """Etapas de cada obra para el Diagrama de Gantt (inicio, fin, estado, avance)."""
    etapas = {
        "Remodelación Oficinas Tuxtla (TGZ01-TGZ02)": [
            ("Demolición y preliminares", "2026-05-12", "2026-05-20", "Completada", 100),
            ("Albañilería / Estructura",   "2026-05-18", "2026-06-10", "En proceso", 75),
            ("Plomería y Electricidad",    "2026-05-20", "2026-06-20", "En proceso", 60),
            ("Tablaroca y Pintura",        "2026-05-25", "2026-06-28", "En proceso", 45),
            ("Herrería y Cancelería",      "2026-06-01", "2026-07-10", "En proceso", 30),
            ("Acabados y Limpieza",        "2026-06-15", "2026-07-25", "Por iniciar", 5),
            ("Entrega",                    "2026-07-25", "2026-07-31", "Por iniciar", 0),
        ],
        "Complejo Industrial Chiapas": [
            ("Movimiento de tierras", "2026-04-01", "2026-04-25", "Completada", 100),
            ("Cimentación",           "2026-04-20", "2026-05-30", "Completada", 100),
            ("Estructura metálica",   "2026-05-25", "2026-07-15", "En proceso", 70),
            ("Cubiertas y muros",     "2026-07-01", "2026-08-20", "En proceso", 35),
            ("Instalaciones",         "2026-08-01", "2026-09-20", "Por iniciar", 0),
            ("Acabados y entrega",    "2026-09-15", "2026-10-15", "Por iniciar", 0),
        ],
        "Residencial Altabrisa": [
            ("Cimentación",        "2026-03-10", "2026-04-20", "Completada", 100),
            ("Estructura",         "2026-04-15", "2026-06-15", "Completada", 100),
            ("Albañilería y muros","2026-06-01", "2026-07-20", "En proceso", 80),
            ("Instalaciones",      "2026-06-20", "2026-08-10", "En proceso", 55),
            ("Acabados",           "2026-08-01", "2026-09-15", "Por iniciar", 10),
            ("Entrega",            "2026-09-15", "2026-09-30", "Por iniciar", 0),
        ],
    }
    salida = {}
    for obra, lista in etapas.items():
        df = pd.DataFrame(lista, columns=["etapa", "inicio", "fin", "estado", "avance"])
        df["inicio"] = pd.to_datetime(df["inicio"])
        df["fin"] = pd.to_datetime(df["fin"])
        salida[obra] = df
    return salida


def datos_curva_s() -> dict:
    """Curva S: avance programado vs avance real acumulado (%) por semana."""
    curvas = {
        "Remodelación Oficinas Tuxtla (TGZ01-TGZ02)": [
            ("2026-05-12", 5, 4), ("2026-05-19", 15, 12), ("2026-05-26", 28, 24),
            ("2026-06-02", 42, 38), ("2026-06-09", 55, 50), ("2026-06-16", 68, None),
            ("2026-06-23", 80, None), ("2026-06-30", 90, None), ("2026-07-07", 96, None),
            ("2026-07-14", 99, None), ("2026-07-31", 100, None),
        ],
        "Complejo Industrial Chiapas": [
            ("2026-04-01", 4, 5), ("2026-04-22", 18, 20), ("2026-05-13", 34, 33),
            ("2026-06-03", 50, 47), ("2026-06-24", 64, 58), ("2026-07-15", 76, None),
            ("2026-08-05", 86, None), ("2026-08-26", 93, None), ("2026-10-15", 100, None),
        ],
        "Residencial Altabrisa": [
            ("2026-03-10", 3, 3), ("2026-04-07", 16, 18), ("2026-05-05", 33, 35),
            ("2026-06-02", 52, 54), ("2026-06-30", 70, 68), ("2026-07-28", 84, None),
            ("2026-08-25", 94, None), ("2026-09-30", 100, None),
        ],
    }
    salida = {}
    for obra, lista in curvas.items():
        df = pd.DataFrame(lista, columns=["fecha", "programado", "real"])
        df["fecha"] = pd.to_datetime(df["fecha"])
        salida[obra] = df
    return salida


def datos_tareas() -> dict:
    """Cumplimiento de tareas por contratista / frente de trabajo."""
    tareas = {
        "Remodelación Oficinas Tuxtla (TGZ01-TGZ02)": [
            ("Albañilería", 12, 9), ("Tablaroca / Pintura", 20, 11),
            ("Plomería / Electricidad", 15, 9), ("Herrería", 8, 3),
        ],
        "Complejo Industrial Chiapas": [
            ("Cimentación", 10, 10), ("Estructura metálica", 18, 13),
            ("Cubiertas", 9, 3), ("Instalaciones", 12, 0),
        ],
        "Residencial Altabrisa": [
            ("Albañilería", 16, 13), ("Instalaciones", 14, 8),
            ("Acabados", 11, 1), ("Cancelería", 6, 0),
        ],
    }
    salida = {}
    for obra, lista in tareas.items():
        df = pd.DataFrame(lista, columns=["frente", "asignadas", "completadas"])
        df["pendientes"] = df["asignadas"] - df["completadas"]
        df["cumplimiento"] = (df["completadas"] / df["asignadas"] * 100).round(1)
        salida[obra] = df
    return salida


def datos_gastos() -> dict:
    """
    Gastos por categoría. Para la obra de Tuxtla son importes REALES del archivo
    COB TUXTLA.xlsx (insumos detallados + subtotales de cada rubro).
    """
    # --- Insumos reales (fecha, descripción, importe) de la obra Tuxtla ---
    insumos_tuxtla = [
        ("2026-05-12", "PANELTEK", 65330.38), ("2026-05-12", "EUROELECTRICA", 13037.86),
        ("2026-05-12", "ALFALUX", 3804.80), ("2026-05-13", "INTERCERAMIC", 34961.94),
        ("2026-05-15", "RENTA MAQ", 2990.40), ("2026-05-15", "COLORES LIQUIDOS", 15101.12),
        ("2026-05-15", "SILVA", 46644.86), ("2026-05-19", "PANELTEK", 5803.03),
        ("2026-05-20", "SILVA", 6793.94), ("2026-05-21", "MERCANTIL DEL CONSTRUCTOR", 4554.39),
        ("2026-05-21", "FERRETERIA", 6115.47), ("2026-05-22", "PANELTEK", 2628.41),
        ("2026-05-23", "CERCADOS DEL SURESTE", 40667.59), ("2026-05-25", "JOSE ANTONIO HERNANDEZ", 19305.00),
        ("2026-05-26", "COLORES LIQUIDOS", 7994.71), ("2026-05-27", "PANELTEK", 34122.66),
        ("2026-05-25", "HOMEDEPOT", 1971.47), ("2026-05-27", "HOMEDEPOT", 1250.48),
        ("2026-05-26", "HOMEDEPOT", 2452.30), ("2026-06-02", "HERRERIA", 1200.00),
    ]
    gastos = {}

    # ----------- OBRA TUXTLA (datos reales del Excel) -----------
    filas = []
    for f, desc, imp in insumos_tuxtla:
        filas.append({"fecha": f, "categoria": "Insumos / Materiales",
                      "concepto": desc, "importe": imp})
    # Subtotales reales de los demás rubros (resumidos en un renglón cada uno)
    resumen_rubros = [
        ("Contratistas (pagos)", "Anticipos y estimaciones", 159000.00, "2026-05-30"),
        ("Proveedores (pagos)", "Aluminios, cortinas, puertas", 102736.95, "2026-05-28"),
        ("Herramienta", "Renta andamios y rotomartillo", 3622.40, "2026-05-26"),
        ("Viáticos", "Hospedaje, despensa, servicios", 21393.20, "2026-05-27"),
        ("Comidas", "Comidas de supervisión", 3869.90, "2026-05-27"),
        ("Traslados", "Vuelos y transporte de personal", 26464.94, "2026-05-26"),
        ("Hospedaje", "Hotel City Express / Arq. Héctor", 10313.07, "2026-05-22"),
        ("Renta vehículos", "Gasolina", 882.02, "2026-05-23"),
    ]
    for cat, desc, imp, f in resumen_rubros:
        filas.append({"fecha": f, "categoria": cat, "concepto": desc, "importe": imp})
    gastos["Remodelación Oficinas Tuxtla (TGZ01-TGZ02)"] = filas

    # ----------- OBRAS DEMOSTRATIVAS (datos representativos) -----------
    gastos["Complejo Industrial Chiapas"] = [
        {"fecha": "2026-04-10", "categoria": "Insumos / Materiales", "concepto": "Acero estructural", "importe": 680000},
        {"fecha": "2026-05-05", "categoria": "Contratistas (pagos)", "concepto": "Cimentación", "importe": 520000},
        {"fecha": "2026-06-01", "categoria": "Contratistas (pagos)", "concepto": "Montaje estructura", "importe": 430000},
        {"fecha": "2026-05-20", "categoria": "Proveedores (pagos)", "concepto": "Lámina y cubiertas", "importe": 310000},
        {"fecha": "2026-04-15", "categoria": "Herramienta", "concepto": "Renta de grúa", "importe": 95000},
        {"fecha": "2026-05-10", "categoria": "Viáticos", "concepto": "Personal foráneo", "importe": 64000},
    ]
    gastos["Residencial Altabrisa"] = [
        {"fecha": "2026-03-20", "categoria": "Insumos / Materiales", "concepto": "Concreto y block", "importe": 540000},
        {"fecha": "2026-04-25", "categoria": "Contratistas (pagos)", "concepto": "Estructura", "importe": 410000},
        {"fecha": "2026-06-05", "categoria": "Contratistas (pagos)", "concepto": "Albañilería", "importe": 280000},
        {"fecha": "2026-06-15", "categoria": "Proveedores (pagos)", "concepto": "Aluminio y vidrio", "importe": 190000},
        {"fecha": "2026-05-12", "categoria": "Insumos / Materiales", "concepto": "Instalaciones", "importe": 160000},
        {"fecha": "2026-03-15", "categoria": "Viáticos", "concepto": "Supervisión", "importe": 38000},
    ]

    # Convertir cada lista a DataFrame con tipos correctos
    salida = {}
    for obra, lista in gastos.items():
        df = pd.DataFrame(lista)
        df["fecha"] = pd.to_datetime(df["fecha"])
        df["importe"] = df["importe"].astype(float)
        salida[obra] = df
    return salida


def datos_bitacora() -> pd.DataFrame:
    """Bitácora inicial de obra (notas diarias del personal de campo)."""
    filas = [
        {"fecha": date(2026, 6, 2), "obra": "Remodelación Oficinas Tuxtla (TGZ01-TGZ02)",
         "autor": "Ing. Edwyn Patrón", "nota": "Colocación de puerta de emergencia en TGZ01."},
        {"fecha": date(2026, 6, 1), "obra": "Remodelación Oficinas Tuxtla (TGZ01-TGZ02)",
         "autor": "Ing. Edwyn Patrón", "nota": "Avance de tablaroca al 45%. Falta material eléctrico."},
        {"fecha": date(2026, 6, 3), "obra": "Complejo Industrial Chiapas",
         "autor": "Ing. Carlos Díaz", "nota": "Montaje de estructura metálica eje 3 al 70%."},
    ]
    return pd.DataFrame(filas)


# =============================================================================
# 4) INICIALIZACIÓN DEL ESTADO (memoria de la sesión)
#    Se carga UNA sola vez; los cambios del usuario se guardan aquí.
# =============================================================================
def inicializar_estado() -> None:
    if "iniciado" not in st.session_state:
        st.session_state.proyectos = datos_proyectos()
        st.session_state.etapas = datos_etapas()
        st.session_state.curva_s = datos_curva_s()
        st.session_state.tareas = datos_tareas()
        st.session_state.gastos = datos_gastos()
        st.session_state.bitacora = datos_bitacora()
        st.session_state.iniciado = True


# =============================================================================
# 5) CONEXIÓN A GOOGLE SHEETS (PRODUCCIÓN — base de datos gratuita)
#    Esta función queda DOCUMENTADA y lista. Para activarla:
#    1) pip install st-gsheets-connection
#    2) Crea un Google Sheet con una pestaña por tabla (proyectos, etapas, etc.)
#    3) Pega la URL del Sheet en .streamlit/secrets.toml  (ver guía paso a paso)
#    4) Descomenta la línea correspondiente en cargar_datos().
# =============================================================================
def cargar_desde_gsheets():
    """
    Ejemplo de conexión a Google Sheets como base de datos en la nube (GRATIS).
    Mantén esta función como referencia; ya está lista para activarse.

    # --- Código de producción (descomentar para usarlo) ---
    # from streamlit_gsheets import GSheetsConnection
    #
    # conn = st.connection("gsheets", type=GSheetsConnection)
    #
    # # Cada worksheet de tu Google Sheet se lee como un DataFrame:
    # proyectos = conn.read(worksheet="proyectos")
    # etapas    = conn.read(worksheet="etapas")
    # gastos    = conn.read(worksheet="gastos")
    # tareas    = conn.read(worksheet="tareas")
    # bitacora  = conn.read(worksheet="bitacora")
    #
    # # Para GUARDAR cambios (por ejemplo, una nueva nota de bitácora):
    # conn.update(worksheet="bitacora", data=st.session_state.bitacora)
    #
    # return proyectos, etapas, gastos, tareas, bitacora

    Alternativa SIN librerías extra (solo lectura) usando una URL CSV pública:
        url = "https://docs.google.com/spreadsheets/d/TU_ID/export?format=csv&gid=0"
        df = pd.read_csv(url)
    """
    raise NotImplementedError(
        "Activa Google Sheets siguiendo la guía de implementación (sección PRODUCCIÓN)."
    )


# =============================================================================
# 6) SISTEMA MULTIUSUARIO (roles y permisos)
# =============================================================================
# Matriz de permisos por rol. True = permitido.
PERMISOS = {
    "Administrador":     {"ver": True, "editar_avance": True, "bitacora": True, "admin": True, "todas_obras": True},
    "Ingeniero de Obra": {"ver": True, "editar_avance": True, "bitacora": True, "admin": False, "todas_obras": False},
    "Cliente":           {"ver": True, "editar_avance": False, "bitacora": False, "admin": False, "todas_obras": True},
}


def puede(rol: str, accion: str) -> bool:
    """Devuelve True si el rol tiene permiso para la acción indicada."""
    return PERMISOS.get(rol, {}).get(accion, False)


def login_sidebar() -> tuple:
    """
    Login simple en la barra lateral: selector de rol.
    Para el Ingeniero, además se elige su nombre (define su obra asignada).
    Devuelve (rol, usuario).
    """
    st.sidebar.markdown("### 👤 Acceso")
    rol = st.sidebar.selectbox(
        "Selecciona tu rol",
        ["Administrador", "Ingeniero de Obra", "Cliente"],
    )

    if rol == "Ingeniero de Obra":
        ingenieros = sorted(st.session_state.proyectos["ingeniero"].unique())
        usuario = st.sidebar.selectbox("Tu nombre (ingeniero)", ingenieros)
    elif rol == "Administrador":
        usuario = "Administrador General"
    else:
        usuario = "Cliente"

    st.sidebar.markdown(f"<span class='chip'>Sesión: {rol}</span>", unsafe_allow_html=True)
    return rol, usuario


def obras_visibles(rol: str, usuario: str) -> list:
    """Lista de obras que el usuario puede ver según su rol."""
    proyectos = st.session_state.proyectos
    if puede(rol, "todas_obras"):
        return list(proyectos["obra"])
    # Ingeniero: solo sus obras asignadas
    asignadas = proyectos[proyectos["ingeniero"] == usuario]["obra"].tolist()
    return asignadas if asignadas else list(proyectos["obra"])


# =============================================================================
# 7) CÁLCULO DE INDICADORES CLAVE (KPIs)
# =============================================================================
def calcular_kpis(obra: str) -> dict:
    """Calcula los KPIs principales de la obra seleccionada."""
    proy = st.session_state.proyectos
    fila = proy[proy["obra"] == obra].iloc[0]

    # Avance general = promedio ponderado simple de las etapas
    etapas = st.session_state.etapas[obra]
    avance_general = round(etapas["avance"].mean(), 1)

    # Presupuesto: programado vs ejercido (suma de gastos)
    presupuesto = float(fila["presupuesto"])
    ejercido = float(st.session_state.gastos[obra]["importe"].sum())
    pct_ejercido = round(ejercido / presupuesto * 100, 1) if presupuesto else 0

    # Días: transcurridos y restantes
    fin = fila["fecha_fin"]
    fin = fin.date() if isinstance(fin, (datetime, pd.Timestamp)) else fin
    dias_restantes = (fin - HOY).days

    # Avance programado a la fecha (de la curva S)
    curva = st.session_state.curva_s[obra]
    pasadas = curva[curva["fecha"] <= pd.Timestamp(HOY)]
    prog_a_fecha = float(pasadas["programado"].iloc[-1]) if not pasadas.empty else float(curva["programado"].iloc[0])

    return {
        "avance_general": avance_general,
        "prog_a_fecha": prog_a_fecha,
        "presupuesto": presupuesto,
        "ejercido": ejercido,
        "pct_ejercido": pct_ejercido,
        "dias_restantes": dias_restantes,
        "cliente": fila["cliente"],
        "ubicacion": fila["ubicacion"],
        "ingeniero": fila["ingeniero"],
    }


# =============================================================================
# 8) GRÁFICAS INTERACTIVAS (Plotly)
# =============================================================================
def _layout_mate(fig, alto=380):
    """Aplica el estilo mate/minimalista común a todas las gráficas."""
    fig.update_layout(
        height=alto,
        margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#3A3A37", size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(gridcolor="#ECE8E0", zeroline=False)
    fig.update_yaxes(gridcolor="#ECE8E0", zeroline=False)
    return fig


def grafica_gantt(df_etapas: pd.DataFrame):
    """GRÁFICA 1 — Diagrama de Gantt interactivo de las etapas de la obra."""
    mapa_color = {
        "Completada": COLOR_OK,
        "En proceso": COLOR_PRIMARIO,
        "Por iniciar": COLOR_ACENTO,
    }
    fig = px.timeline(
        df_etapas,
        x_start="inicio",
        x_end="fin",
        y="etapa",
        color="estado",
        color_discrete_map=mapa_color,
        hover_data={"avance": True, "inicio": True, "fin": True},
        title="Cronograma de obra (Diagrama de Gantt)",
    )
    fig.update_yaxes(autorange="reversed")
    # Línea vertical de "HOY"
    fig.add_vline(x=pd.Timestamp(HOY), line_width=2, line_dash="dash", line_color=COLOR_ALERTA)
    return _layout_mate(fig, alto=420)


def grafica_curva_s(df_curva: pd.DataFrame):
    """GRÁFICA 2 — Curva S: Avance Programado vs Avance Real (% acumulado)."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_curva["fecha"], y=df_curva["programado"],
        name="Avance programado", mode="lines+markers",
        line=dict(color=COLOR_ACENTO, width=3),
        fill="tozeroy", fillcolor="rgba(201,132,43,0.10)",
    ))
    reales = df_curva.dropna(subset=["real"])
    fig.add_trace(go.Scatter(
        x=reales["fecha"], y=reales["real"],
        name="Avance real", mode="lines+markers",
        line=dict(color=COLOR_PRIMARIO, width=3),
        fill="tozeroy", fillcolor="rgba(47,111,106,0.12)",
    ))
    fig.update_layout(title="Curva S · Avance Programado vs Real",
                      yaxis_title="% acumulado")
    fig.add_vline(x=pd.Timestamp(HOY), line_width=2, line_dash="dash", line_color="#999")
    return _layout_mate(fig, alto=380)


def grafica_tareas(df_tareas: pd.DataFrame):
    """GRÁFICA 3 — Barras de cumplimiento de tareas por contratista / frente."""
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df_tareas["frente"], y=df_tareas["completadas"],
        name="Completadas", marker_color=COLOR_PRIMARIO,
    ))
    fig.add_trace(go.Bar(
        x=df_tareas["frente"], y=df_tareas["pendientes"],
        name="Pendientes", marker_color=COLOR_ACENTO,
    ))
    fig.update_layout(barmode="stack",
                      title="Cumplimiento de tareas por frente de trabajo",
                      yaxis_title="Número de tareas")
    return _layout_mate(fig, alto=380)


def grafica_presupuesto(df_gastos: pd.DataFrame):
    """GRÁFICA EXTRA — Gasto ejercido por categoría (control financiero)."""
    agrupado = df_gastos.groupby("categoria", as_index=False)["importe"].sum()
    agrupado = agrupado.sort_values("importe", ascending=True)
    fig = px.bar(
        agrupado, x="importe", y="categoria", orientation="h",
        title="Gasto ejercido por categoría",
        color_discrete_sequence=[COLOR_PRIMARIO],
        text="importe",
    )
    fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside")
    fig.update_layout(xaxis_title="Importe (MXN)", yaxis_title="")
    return _layout_mate(fig, alto=380)


# =============================================================================
# 9) VISTAS / PÁGINAS DE LA APLICACIÓN
# =============================================================================
def vista_dashboard(obra: str, rol: str) -> None:
    """Panel principal con KPIs y las tres gráficas obligatorias."""
    k = calcular_kpis(obra)

    st.subheader("📊 Panel general de la obra")
    st.caption(f"Cliente: **{k['cliente']}**  ·  Ubicación: **{k['ubicacion']}**  ·  "
               f"Responsable: **{k['ingeniero']}**")

    # --- KPIs (st.metric) ---
    c1, c2, c3, c4 = st.columns(4)
    delta_avance = round(k["avance_general"] - k["prog_a_fecha"], 1)
    c1.metric("% Avance general", f"{k['avance_general']}%",
              f"{delta_avance:+.1f}% vs programado")
    c2.metric("Presupuesto total", f"${k['presupuesto']:,.0f}")
    c3.metric("Ejercido", f"${k['ejercido']:,.0f}", f"{k['pct_ejercido']}% del total")
    estado_dias = "Vencida" if k["dias_restantes"] < 0 else "En tiempo"
    c4.metric("Días restantes", f"{k['dias_restantes']} días", estado_dias)

    st.markdown("---")

    # --- Gráfica 2 (Curva S) y Gráfica 3 (Tareas) lado a lado ---
    g1, g2 = st.columns(2)
    with g1:
        st.plotly_chart(grafica_curva_s(st.session_state.curva_s[obra]),
                        width="stretch")
    with g2:
        st.plotly_chart(grafica_tareas(st.session_state.tareas[obra]),
                        width="stretch")

    # --- Gráfica 1 (Gantt) a todo lo ancho ---
    st.plotly_chart(grafica_gantt(st.session_state.etapas[obra]),
                    width="stretch")


def vista_finanzas(obra: str) -> None:
    """Control financiero: presupuesto vs ejercido y detalle de gastos."""
    st.subheader("💰 Control financiero")
    k = calcular_kpis(obra)
    restante = k["presupuesto"] - k["ejercido"]

    c1, c2, c3 = st.columns(3)
    c1.metric("Presupuesto", f"${k['presupuesto']:,.2f}")
    c2.metric("Ejercido", f"${k['ejercido']:,.2f}", f"{k['pct_ejercido']}%")
    c3.metric("Disponible", f"${restante:,.2f}")

    st.plotly_chart(grafica_presupuesto(st.session_state.gastos[obra]),
                    width="stretch")

    st.markdown("#### Detalle de gastos")
    df = st.session_state.gastos[obra].copy()
    df = df.sort_values("fecha", ascending=False)
    df["fecha"] = df["fecha"].dt.strftime("%Y-%m-%d")
    df["importe"] = df["importe"].map(lambda x: f"${x:,.2f}")
    st.dataframe(df.rename(columns={
        "fecha": "Fecha", "categoria": "Categoría",
        "concepto": "Concepto", "importe": "Importe"
    }), width="stretch", hide_index=True)


def vista_avances_bitacora(obra: str, rol: str, usuario: str) -> None:
    """Formularios para registrar avance de etapas y notas de bitácora."""
    st.subheader("📝 Registro de avances y bitácora")

    if not puede(rol, "editar_avance"):
        st.info("Tu rol (**Cliente**) tiene acceso de solo lectura. "
                "Consulta el panel y las gráficas en las demás secciones.")
        return

    # ---------- FORMULARIO 1: actualizar avance de una etapa ----------
    st.markdown("#### Actualizar avance de una etapa")
    etapas = st.session_state.etapas[obra]
    with st.form("form_avance", clear_on_submit=False):
        etapa_sel = st.selectbox("Etapa", etapas["etapa"].tolist())
        avance_actual = int(etapas.loc[etapas["etapa"] == etapa_sel, "avance"].iloc[0])
        nuevo_avance = st.slider("Nuevo % de avance", 0, 100, avance_actual)
        nuevo_estado = st.selectbox(
            "Estado", ["Por iniciar", "En proceso", "Completada"],
            index=["Por iniciar", "En proceso", "Completada"].index(
                etapas.loc[etapas["etapa"] == etapa_sel, "estado"].iloc[0])
        )
        guardar = st.form_submit_button("💾 Guardar avance")

    if guardar:
        idx = etapas[etapas["etapa"] == etapa_sel].index
        st.session_state.etapas[obra].loc[idx, "avance"] = nuevo_avance
        st.session_state.etapas[obra].loc[idx, "estado"] = nuevo_estado
        st.success(f"Avance de «{etapa_sel}» actualizado a {nuevo_avance}% ({nuevo_estado}).")

    st.markdown("---")

    # ---------- FORMULARIO 2: nueva nota de bitácora ----------
    st.markdown("#### Nueva nota de bitácora")
    with st.form("form_bitacora", clear_on_submit=True):
        fecha_nota = st.date_input("Fecha", HOY)
        nota = st.text_area("Observaciones del día", height=110,
                            placeholder="Ej. Se concluyó colado de firme en zona TGZ01…")
        registrar = st.form_submit_button("➕ Registrar en bitácora")

    if registrar and nota.strip():
        nueva = pd.DataFrame([{
            "fecha": fecha_nota, "obra": obra, "autor": usuario, "nota": nota.strip()
        }])
        st.session_state.bitacora = pd.concat(
            [nueva, st.session_state.bitacora], ignore_index=True)
        st.success("Nota registrada en la bitácora.")

    # ---------- Historial de bitácora de esta obra ----------
    st.markdown("#### Historial de bitácora")
    bit = st.session_state.bitacora
    bit = bit[bit["obra"] == obra].copy()
    if bit.empty:
        st.caption("Sin notas registradas para esta obra todavía.")
    else:
        bit["fecha"] = pd.to_datetime(bit["fecha"]).dt.strftime("%Y-%m-%d")
        st.dataframe(
            bit[["fecha", "autor", "nota"]].rename(columns={
                "fecha": "Fecha", "autor": "Autor", "nota": "Nota"}),
            width="stretch", hide_index=True)


def vista_admin(rol: str) -> None:
    """Sección exclusiva del Administrador: alta de nuevas obras."""
    st.subheader("⚙️ Administración de proyectos")

    if not puede(rol, "admin"):
        st.warning("Esta sección es exclusiva del **Administrador**.")
        return

    st.markdown("#### Catálogo de obras")
    st.dataframe(st.session_state.proyectos, width="stretch", hide_index=True)

    st.markdown("#### Dar de alta una nueva obra")
    with st.form("form_nueva_obra", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            n_obra = st.text_input("Nombre de la obra")
            n_cliente = st.text_input("Cliente")
            n_ubicacion = st.text_input("Ubicación")
            n_ing = st.text_input("Ingeniero responsable")
        with col2:
            n_presu = st.number_input("Presupuesto (MXN)", min_value=0.0, step=10000.0)
            n_ini = st.date_input("Fecha de inicio", HOY)
            n_fin = st.date_input("Fecha de término", HOY + timedelta(days=90))
        crear = st.form_submit_button("🏗️ Crear obra")

    if crear and n_obra.strip():
        nueva = pd.DataFrame([{
            "obra": n_obra.strip(), "cliente": n_cliente, "ubicacion": n_ubicacion,
            "ingeniero": n_ing, "presupuesto": float(n_presu),
            "fecha_inicio": n_ini, "fecha_fin": n_fin,
        }])
        st.session_state.proyectos = pd.concat(
            [st.session_state.proyectos, nueva], ignore_index=True)

        # Estructuras vacías para la nueva obra (evita errores en las gráficas)
        st.session_state.etapas[n_obra.strip()] = pd.DataFrame([
            ("Cimentación", n_ini, n_ini + timedelta(days=20), "Por iniciar", 0),
            ("Estructura", n_ini + timedelta(days=15), n_ini + timedelta(days=50), "Por iniciar", 0),
            ("Acabados", n_ini + timedelta(days=45), n_fin, "Por iniciar", 0),
        ], columns=["etapa", "inicio", "fin", "estado", "avance"])
        st.session_state.curva_s[n_obra.strip()] = pd.DataFrame(
            {"fecha": pd.to_datetime([n_ini, n_fin]), "programado": [0, 100], "real": [0, None]})
        st.session_state.tareas[n_obra.strip()] = pd.DataFrame(
            {"frente": ["Albañilería"], "asignadas": [1], "completadas": [0],
             "pendientes": [1], "cumplimiento": [0.0]})
        st.session_state.gastos[n_obra.strip()] = pd.DataFrame(
            {"fecha": pd.to_datetime([n_ini]), "categoria": ["Insumos / Materiales"],
             "concepto": ["Registro inicial"], "importe": [0.0]})
        st.success(f"Obra «{n_obra.strip()}» creada correctamente.")


# =============================================================================
# 10) FUNCIÓN PRINCIPAL (arma toda la aplicación)
# =============================================================================
def main() -> None:
    inyectar_estilos()
    inicializar_estado()

    # --- Encabezado de marca (barra lateral) ---
    st.sidebar.markdown(
        "<p class='marca-titulo'>🏗️ Constructor PRO</p>"
        "<p class='marca-sub'>Control de Obras · SONA Constructora del Mayab</p>",
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("---")

    # --- Login y selección de obra ---
    rol, usuario = login_sidebar()
    st.sidebar.markdown("---")

    disponibles = obras_visibles(rol, usuario)
    obra = st.sidebar.selectbox("🏢 Obra activa", disponibles)

    # --- Menú de navegación según permisos ---
    secciones = ["Dashboard", "Finanzas", "Avances y Bitácora"]
    if puede(rol, "admin"):
        secciones.append("Administración")
    st.sidebar.markdown("---")
    seccion = st.sidebar.radio("📂 Navegación", secciones)

    # --- Encabezado superior ---
    st.markdown(f"## {obra}")
    st.caption(f"Sesión activa: **{usuario}** ({rol})  ·  Fecha: {HOY.strftime('%d/%m/%Y')}")
    st.markdown("---")

    # --- Enrutador de vistas ---
    if seccion == "Dashboard":
        vista_dashboard(obra, rol)
    elif seccion == "Finanzas":
        vista_finanzas(obra)
    elif seccion == "Avances y Bitácora":
        vista_avances_bitacora(obra, rol, usuario)
    elif seccion == "Administración":
        vista_admin(rol)

    # --- Pie de página ---
    st.sidebar.markdown("---")
    st.sidebar.caption("v1.0 · Demo con datos en memoria.\n"
                       "Para nube gratuita, conecta Google Sheets (ver guía).")


# Punto de entrada
if __name__ == "__main__":
    main()
