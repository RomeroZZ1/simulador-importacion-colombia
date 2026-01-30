import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt


# --------------------------------------------------
# INICIALIZAR SESSION STATE
# --------------------------------------------------
if "historial" not in st.session_state:
    st.session_state.historial = []

# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------
st.set_page_config(
    page_title="Simulador Importación Colombia",
    page_icon="📦",
    layout="wide"
)

# --------------------------------------------------
# ESTILOS
# --------------------------------------------------
st.markdown("""
<style>
.card {
    background-color: #f8f9fa;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 4px 10px rgba(0,0,0,0.05);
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
footer {
    text-align: center;
    font-size: 12px;
    color: {COLOR_TEXTO};
    margin-top: 40px;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# TÍTULO
# --------------------------------------------------
st.markdown("<div class='title'>📦 Simulador de Costos de Importación – Colombia</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Cálculo referencial según normativa colombiana</div>", unsafe_allow_html=True)

st.divider()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
st.sidebar.header("⚙️ Parámetros")

arancel_pct = st.sidebar.selectbox(
    "Arancel (%)",
    [0, 5, 10, 15, 40],
    help="Porcentaje aplicado según la subpartida arancelaria definida por la DIAN"
)

iva_aplica = st.sidebar.checkbox(
    "Aplicar IVA (19%)",
    value=True
)

# --------------------------------------------------
# DATOS DE ENTRADA
# --------------------------------------------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("🧾 Datos de la mercancía")
st.caption(
    "Ingrese los valores base declarados o estimados para realizar el cálculo del costo de importación."
)

with st.expander("❓ Ayuda sobre estos datos"):
    st.write("""
    • **Valor mercancía:** Precio del producto según factura comercial.  
    • **Gastos en origen:** Costos previos al embarque (manejos, embalaje, documentación).  
    • **Flete internacional:** Transporte desde el país de origen hasta Colombia.
    """)


c1, c2, c3, c4 = st.columns(4)

with c1:
    tipo_mercancia = st.selectbox(
        "Tipo de mercancía",
        ["General", "Tecnología", "Alimentos", "Textil", "Maquinaria"],
        help="Clasificación general para aplicar reglas tributarias y advertencias"
    )

with c2:
    valor = st.number_input(
        "Valor mercancía (USD)",
        value=10000.0,
        step=500.0
    )

with c3:
    gastos_origen = st.number_input(
        "Gastos en origen (USD)",
        value=300.0,
        step=50.0
    )

with c4:
    flete = st.number_input(
        "Flete internacional (USD)",
        value=1200.0,
        step=100.0
    )

st.markdown("</div>", unsafe_allow_html=True)


st.info(
    "ℹ️ Los valores calculados en esta sección son estimados y pueden variar "
    "según la subpartida arancelaria, el origen de la mercancía y la normativa vigente."
)

# --------------------------------------------------
# LOGÍSTICA
# --------------------------------------------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("🚢 Logística")

c1, c2, c3 = st.columns(3)

with c1:
    volumen = st.number_input(
        "Volumen (m³)",
        value=5.0,
        step=0.5,
        help="Volumen total de la carga en metros cúbicos (CBM)"
    )

with c2:
    seguro = (valor + gastos_origen + flete) * 0.005
    st.metric(
        "Seguro (0.5%)",
        f"${seguro:,.2f}",
        help="Seguro estimado sobre el valor CIF según práctica común"
    )

with c3:
    gastos_destino = volumen * 50
    st.metric(
        "Gastos destino (USD)",
        f"${gastos_destino:,.2f}",
        help="Costos promedio en puerto colombiano por m³"
    )

st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------
# VALIDACIONES DE NEGOCIO
# --------------------------------------------------
if valor <= 0:
    st.error("❌ El valor de la mercancía debe ser mayor a cero.")
    st.stop()

if flete <= 0:
    st.error("❌ El flete internacional debe ser mayor a cero.")
    st.stop()

if flete > valor:
    st.warning("⚠️ El flete es mayor al valor de la mercancía. Verifique si el dato es correcto.")

if volumen <= 0:
    st.error("❌ El volumen debe ser mayor a cero.")
    st.stop()

# --------------------------------------------------
# REGLAS POR TIPO DE MERCANCÍA
# --------------------------------------------------
if tipo_mercancia == "Alimentos":
    st.info("ℹ️ Algunos alimentos pueden estar exentos de IVA según normativa colombiana.")
    iva_aplica = False

elif tipo_mercancia == "Tecnología":
    st.info("ℹ️ Los productos tecnológicos normalmente causan IVA del 19%.")

elif tipo_mercancia == "Textil":
    st.warning("⚠️ El sector textil suele manejar aranceles elevados. Verifique la subpartida.")

elif tipo_mercancia == "Maquinaria":
    st.info("ℹ️ Algunas maquinarias pueden tener beneficios arancelarios por inversión.")

# --------------------------------------------------
# CÁLCULOS COLOMBIA
# --------------------------------------------------


 
cif = valor + gastos_origen + flete + seguro
arancel = cif * (arancel_pct / 100)
iva = (cif + arancel) * 0.19 if iva_aplica else 0

aduana = 70
transporte = volumen * 70

costo_total = cif + arancel + iva + gastos_destino + aduana + transporte

st.session_state.historial.append({
    "Fecha": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
    "Tipo de mercancía": tipo_mercancia,
    "Valor CIF": round(cif, 2),
    "Impuestos": round(arancel + iva, 2),
    "Costo Total USD": round(costo_total, 2)
})


# --------------------------------------------------
# RESULTADOS
# --------------------------------------------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📊 Resultado")
with st.expander("❓ ¿Qué es el valor CIF?"):
    st.write(
        "El valor CIF corresponde al valor de la mercancía, "
        "más los gastos en origen, flete internacional y seguro."
    )

r1, r2, r3 = st.columns(3)

r1.metric("Valor CIF", f"${cif:,.2f}")
r2.metric("Impuestos", f"${(arancel + iva):,.2f}")
r3.metric("Costo total", f"${costo_total:,.2f}")

st.markdown("</div>", unsafe_allow_html=True)
# --------------------------------------------------

# SESSION STATE - HISTORIAL
# --------------------------------------------------
if "historial" not in st.session_state:
    st.session_state.historial = []
# --------------------------------------------------

# GRÁFICO
# --------------------------------------------------
st.subheader("📈 Distribución de costos")

costos = {
    "CIF": cif,
    "Arancel": arancel,
    "IVA": iva,
    "Destino": gastos_destino,
    "Aduana": aduana,
    "Transporte": transporte
}

fig, ax = plt.subplots()
ax.bar(costos.keys(), costos.values())
plt.xticks(rotation=30)
st.pyplot(fig)

# --------------------------------------------------
# COMPARACIÓN DE ESCENARIOS
# --------------------------------------------------
st.subheader("🧪 Comparación de escenarios")

escenarios = pd.DataFrame({
    "Escenario": ["Económico", "Actual", "Costoso"],
    "Costo Total USD": [
        costo_total * 0.85,
        costo_total,
        costo_total * 1.25
    ]
})

st.dataframe(escenarios, use_container_width=True)

# --------------------------------------------------
# HISTORIAL DE SIMULACIONES
# --------------------------------------------------
st.subheader("🕘 Historial de simulaciones")

if len(st.session_state.historial) > 0:
    df_historial = pd.DataFrame(st.session_state.historial)
    st.dataframe(df_historial, use_container_width=True)
else:
    st.info("Aún no hay simulaciones registradas en esta sesión.")


# --------------------------------------------------
# EXPORTAR EXCEL
# --------------------------------------------------

st.subheader("📄 Exportar reporte para Excel")

df_export = pd.DataFrame([
    ["DATOS GENERALES", ""],
    ["Valor mercancía (USD)", valor],
    ["Gastos en origen (USD)", gastos_origen],
    ["Flete internacional (USD)", flete],
    ["Seguro (0.5%)", seguro],
    ["", ""],
    ["CÁLCULO TRIBUTARIO (COLOMBIA)", ""],
    ["Valor CIF", cif],
    [f"Arancel ({arancel_pct}%)", arancel],
    ["IVA (19%)", iva],
    ["", ""],
    ["COSTOS LOGÍSTICOS", ""],
    ["Gastos en destino", gastos_destino],
    ["Aduana", aduana],
    ["Transporte terrestre", transporte],
    ["", ""],
    ["TOTAL IMPORTACIÓN", costo_total]
], columns=["Concepto", "Valor USD"])

csv = df_export.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Descargar reporte (CSV – Excel)",
    data=csv,
    file_name="reporte_importacion_colombia.csv",
    mime="text/csv"
)

st.divider()
# --------------------------------------------------
# AVISO LEGAL Y ALCANCE
# --------------------------------------------------
st.subheader("⚖️ Aviso legal y alcance del simulador")

with st.expander("Ver aviso legal completo"):
    st.markdown("""
    **Este simulador de costos de importación es una herramienta de apoyo referencial**, 
    diseñada para estimar costos asociados a procesos de importación hacia Colombia, 
    con base en supuestos generales de la normativa vigente.

    ### Alcance
    - Calcula valores estimados de **CIF, arancel, IVA y costos logísticos**.
    - Permite **comparar escenarios** y generar reportes para análisis interno.
    - Está orientado a **análisis preliminar y toma de decisiones financieras**.

    ### Limitaciones
    - **No constituye una liquidación oficial** ante la DIAN.
    - **No reemplaza** la asesoría de un agente de aduanas, contador o asesor tributario.
    - Las tarifas pueden variar según:
        - Subpartida arancelaria
        - Régimen de importación
        - Tratados de libre comercio (TLC)
        - Tipo y naturaleza de la mercancía

    ### Responsabilidad
    El uso de este simulador es responsabilidad exclusiva del usuario.  
    La empresa desarrolladora **no asume responsabilidad legal, tributaria o aduanera** 
    por decisiones tomadas con base en los resultados aquí presentados.

    > Herramienta de uso **informativo y empresarial**.
    """)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.divider()
st.warning(
    "⚠️ Este simulador es de carácter informativo. "
    "No reemplaza asesoría aduanera, tributaria ni legal."
)

st.caption("Simulador | Valores estimados | No reemplaza asesoría DIAN")
st.divider()
st.markdown(f"<footer>Simulador Importación Colombia – versión 1.0</footer>", unsafe_allow_html=True)

