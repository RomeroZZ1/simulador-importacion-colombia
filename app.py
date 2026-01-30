import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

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
    help="Según subpartida arancelaria"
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

c1, c2, c3 = st.columns(3)

with c1:
    valor = st.number_input("Valor mercancía (USD)", value=10000.0, step=500.0)

with c2:
    gastos_origen = st.number_input("Gastos en origen (USD)", value=300.0, step=50.0)

with c3:
    flete = st.number_input("Flete internacional (USD)", value=1200.0, step=100.0)

st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------
# LOGÍSTICA
# --------------------------------------------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("🚢 Logística")

c1, c2, c3 = st.columns(3)

with c1:
    volumen = st.number_input("Volumen (m³)", value=5.0, step=0.5)

with c2:
    seguro = (valor + gastos_origen + flete) * 0.005
    st.metric("Seguro (0.5%)", f"${seguro:,.2f}")

with c3:
    gastos_destino = volumen * 50
    st.metric("Gastos destino (USD)", f"${gastos_destino:,.2f}")

st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------
# CÁLCULOS COLOMBIA
# --------------------------------------------------
cif = valor + gastos_origen + flete + seguro
arancel = cif * (arancel_pct / 100)
iva = (cif + arancel) * 0.19 if iva_aplica else 0

aduana = 70
transporte = volumen * 70

costo_total = cif + arancel + iva + gastos_destino + aduana + transporte

# --------------------------------------------------
# RESULTADOS
# --------------------------------------------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📊 Resultado")

r1, r2, r3 = st.columns(3)

r1.metric("Valor CIF", f"${cif:,.2f}")
r2.metric("Impuestos", f"${(arancel + iva):,.2f}")
r3.metric("Costo total", f"${costo_total:,.2f}")

st.markdown("</div>", unsafe_allow_html=True)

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


# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.divider()
st.caption("Simulador académico | Valores estimados | No reemplaza asesoría DIAN")
