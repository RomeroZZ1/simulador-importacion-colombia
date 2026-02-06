# ==================================================
# CONFIGURACIÓN INICIAL
# ==================================================
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
from datetime import datetime

DB_NAME = "simulador_empresarial.db"

# ==================================================
# CONEXIÓN BD
# ==================================================
def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

# ==================================================
# CREAR TABLAS
# ==================================================
def crear_tablas():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        rol TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS simulaciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT,
        empresa text,
        fecha TEXT,
        tipo_mercancia TEXT,
        valor_cif REAL,
        impuestos REAL,
        costo_total REAL
    )
    """)

    conn.commit()
    conn.close()

# 👈⚠️ PRIMERO crear tablas
crear_tablas()

# ==================================================
# USUARIOS POR DEFECTO
# ==================================================
conn = get_connection()
cursor = conn.cursor()

cursor.execute(
    "INSERT OR IGNORE INTO usuarios (username, password, rol) VALUES (?, ?, ?)",
    ("admin", "admin123", "admin")
)

cursor.execute(
    "INSERT OR IGNORE INTO usuarios (username, password, rol) VALUES (?, ?, ?)",
    ("usuario", "user123", "usuario")
)

conn.commit()
conn.close()


st.set_page_config(
    page_title="Simulador Importación Colombia",
    page_icon="📦",
    layout="wide"
)

# ==================================================
# SESSION STATE GLOBAL
# ==================================================
if "pagina" not in st.session_state:
    st.session_state.pagina = "inicio"

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False
    st.session_state.usuario = None
    st.session_state.rol = None

if "historial" not in st.session_state:
    st.session_state.historial = []

# ==================================================
# FUNCIONES
# ==================================================
def pagina_inicio():
    st.markdown("""
    <style>
    .hero {
        background: linear-gradient(135deg, #0d6efd, #084298);
        padding: 60px;
        border-radius: 18px;
        color: white;
        text-align: center;
    }
    .hero h1 { font-size: 46px; }
    .hero p { font-size: 20px; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hero">
        <h1>📦 Simulador Empresarial de Importación</h1>
        <p>Cálculo de costos de importación bajo normativa colombiana</p>
        <p><b>Herramienta profesional para análisis financiero y logístico</b></p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    col1, col2, col3 = st.columns(3)
    col1.metric("🌎 País", "Colombia")
    col2.metric("📑 Normativa", "DIAN")
    col3.metric("💼 Uso", "Empresarial")

    st.divider()

    st.warning(
        "⚠️ Este simulador es informativo y no reemplaza asesoría legal, "
        "aduanera ni tributaria especializada."
    )

    if st.button("🔐 Ingresar al sistema"):
        st.session_state.pagina = "login"
        st.rerun()


def login():
    st.subheader("🔐 Inicio de sesión")

    usuario = st.text_input("Usuario")
    password = st.text_input("Contraseña", type="password")

    if st.button("Ingresar"):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT rol FROM usuarios WHERE username=? AND password=?",
            (usuario, password)
        )
        result = cursor.fetchone()
        conn.close()

        if result:
            st.session_state.autenticado = True
            st.session_state.usuario = usuario
            st.session_state.rol = result[0]
            st.session_state.pagina = "app"
            st.rerun()
        else:
            st.error("❌ Usuario o contraseña incorrectos")

# ==================================================
# NAVEGACIÓN
# ==================================================
if st.session_state.pagina == "inicio":
    pagina_inicio()
    st.stop()

if st.session_state.pagina == "login":
    login()
    st.stop()

if not st.session_state.autenticado:
    login()
    st.stop()

# ==================================================
# SIDEBAR SESIÓN
# ==================================================
with st.sidebar:
    st.markdown("### 👤 Sesión activa")
    st.write(f"Usuario: **{st.session_state.usuario}**")
    st.write(f"Rol: **{st.session_state.rol}**")

    if st.button("Cerrar sesión"):
        st.session_state.clear()
        st.rerun()

# ==================================================
# ESTILOS
# ==================================================
st.markdown("""
<style>
.card {
    background-color: #f8f9fa;
    padding: 20px;
    border-radius: 12px;
    margin-bottom: 20px;
}
.title {
    text-align: center;
    font-size: 42px;
    font-weight: 700;
}
.subtitle {
    text-align: center;
    color: #6c757d;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# TÍTULO
# ==================================================
st.markdown("<div class='title'>📦 Simulador de Costos de Importación</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Modelo referencial – Colombia</div>", unsafe_allow_html=True)
st.divider()

# ==================================================
# PARÁMETROS
# ==================================================
st.sidebar.header("⚙️ Parámetros")
arancel_pct = st.sidebar.selectbox("Arancel (%)", [0, 5, 10, 15, 40])
iva_aplica = st.sidebar.checkbox("Aplicar IVA (19%)", value=True)

empresa = st.sidebar.text_input(
    "🏢 Empresa",
    placeholder="Ej: Importadora ABC SAS"
)

# ==================================================
# DATOS DE ENTRADA
# ==================================================
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("🧾 Datos de la mercancía")

c1, c2, c3, c4 = st.columns(4)

with c1:
    tipo_mercancia = st.selectbox(
        "Tipo de mercancía",
        ["General", "Tecnología", "Alimentos", "Textil", "Maquinaria"]
    )

with c2:
    valor = st.number_input("Valor mercancía (USD)", value=10000.0, step=500.0)

with c3:
    gastos_origen = st.number_input("Gastos en origen (USD)", value=300.0, step=50.0)

with c4:
    flete = st.number_input("Flete internacional (USD)", value=1200.0, step=100.0)

st.markdown("</div>", unsafe_allow_html=True)

# ==================================================
# LOGÍSTICA
# ==================================================
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("🚢 Logística")

l1, l2, l3 = st.columns(3)

with l1:
    volumen = st.number_input("Volumen (m³)", value=5.0, step=0.5)

with l2:
    seguro = (valor + gastos_origen + flete) * 0.005
    st.metric("Seguro (0.5%)", f"${seguro:,.2f}")

with l3:
    gastos_destino = volumen * 50
    st.metric("Gastos destino", f"${gastos_destino:,.2f}")

st.markdown("</div>", unsafe_allow_html=True)

# ==================================================
# VALIDACIONES
# ==================================================
if valor <= 0 or flete <= 0 or volumen <= 0:
    st.error("❌ Valores inválidos. Revise los datos.")
    st.stop()

if flete > valor:
    st.warning("⚠️ El flete supera el valor de la mercancía.")

if tipo_mercancia == "Alimentos":
    iva_aplica = False
    st.info("ℹ️ Algunos alimentos están exentos de IVA.")

# ==================================================
# CÁLCULOS
# ==================================================
cif = valor + gastos_origen + flete + seguro
arancel = cif * (arancel_pct / 100)
iva = (cif + arancel) * 0.19 if iva_aplica else 0

aduana = 70
transporte = volumen * 70
costo_total = cif + arancel + iva + gastos_destino + aduana + transporte

# ==================================================
# RESULTADOS
# ==================================================
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📊 Resultados")

r1, r2, r3 = st.columns(3)
r1.metric("Valor CIF", f"${cif:,.2f}")
r2.metric("Impuestos", f"${(arancel + iva):,.2f}")
r3.metric("Costo Total", f"${costo_total:,.2f}")

st.markdown("</div>", unsafe_allow_html=True)

# ==================================================
# GUARDAR SIMULACIÓN
# ==================================================
if st.button("💾 Guardar simulación"):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
INSERT INTO simulaciones
(usuario, empresa, fecha, tipo_mercancia, valor_cif, impuestos, costo_total)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    st.session_state.usuario,
    empresa,
    datetime.now().strftime("%Y-%m-%d %H:%M"),
    tipo_mercancia,
    round(cif, 2),
    round(arancel + iva, 2),
    round(costo_total, 2)
    ))


    conn.commit()
    conn.close()
    st.success("✅ Simulación guardada correctamente")

conn = get_connection()

empresas = pd.read_sql_query(
    "SELECT DISTINCT empresa FROM simulaciones WHERE usuario=?",
    conn,
    params=(st.session_state.usuario,)
)["empresa"].dropna().tolist()

conn.close()

empresas = ["Todas"] + empresas

empresa_filtro = st.sidebar.selectbox(
    "🏢 Filtrar historial por empresa",
    empresas
)

# ==================================================
# HISTORIAL POR USUARIO
# ==================================================
st.subheader("🗂️ Historial de simulaciones")

conn = get_connection()

if empresa_filtro == "Todas":
    df_hist = pd.read_sql_query("""
        SELECT fecha, empresa, tipo_mercancia, valor_cif, impuestos, costo_total
        FROM simulaciones
        WHERE usuario=?
        ORDER BY fecha DESC
    """, conn, params=(st.session_state.usuario,))
else:
    df_hist = pd.read_sql_query("""
        SELECT fecha, empresa, tipo_mercancia, valor_cif, impuestos, costo_total
        FROM simulaciones
        WHERE usuario=? AND empresa=?
        ORDER BY fecha DESC
    """, conn, params=(st.session_state.usuario, empresa_filtro))

conn.close()

if df_hist.empty:
    st.info("ℹ️ No hay simulaciones para este filtro.")
else:
    st.dataframe(df_hist, use_container_width=True)
    
# ==================================================
# GRÁFICO DE BARRAS POR SIMULACIÓN
# ==================================================
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📊 Distribución de costos de la simulación (USD)")

df_grafico = pd.DataFrame({
    "Concepto": [
        "Valor CIF",
        "Arancel",
        "IVA",
        "Gastos destino",
        "Aduana",
        "Transporte"
    ],
    "Valor (USD)": [
        cif,
        arancel,
        iva,
        gastos_destino,
        aduana,
        transporte
    ]
})

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(df_grafico["Concepto"], df_grafico["Valor (USD)"])
ax.set_ylabel("USD")
ax.set_xlabel("Concepto de costo")
ax.set_title("Composición del costo total de importación")

plt.xticks(rotation=30)
plt.tight_layout()

st.pyplot(fig)
st.markdown("</div>", unsafe_allow_html=True)

# ==================================================
# EXPORTAR SIMULACIÓN A CSV
# ==================================================
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📄 Exportar simulación")

df_export = pd.DataFrame([{
    "Fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "Usuario": st.session_state.usuario,
    "Tipo mercancía": tipo_mercancia,
    "Valor mercancía (USD)": valor,
    "Gastos origen (USD)": gastos_origen,
    "Flete internacional (USD)": flete,
    "Seguro (USD)": seguro,
    "Valor CIF (USD)": cif,
    "Arancel (USD)": arancel,
    "IVA (USD)": iva,
    "Gastos destino (USD)": gastos_destino,
    "Aduana (USD)": aduana,
    "Transporte interno (USD)": transporte,
    "Costo total (USD)": costo_total
}])

csv = df_export.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Descargar simulación en CSV",
    data=csv,
    file_name="simulacion_importacion_colombia.csv",
    mime="text/csv"
)
# ==================================================
# AVISO LEGAL
# ==================================================
st.divider()    
st.warning(
    "⚠️ Este simulador es informativo y no reemplaza asesoría "
    "aduanera, tributaria ni legal."
)
st.caption("Simulador Importación Colombia – Versión empresarial 1.0")
