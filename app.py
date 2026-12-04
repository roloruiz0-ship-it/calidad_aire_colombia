import streamlit as st
import pandas as pd
import plotly.express as px
import unicodedata
import re
from scipy.stats import chi2_contingency

# =====================================================
# 1. CONFIGURACIÓN GENERAL Y CONSTANTES NORMATIVAS
# =====================================================

st.set_page_config(
    page_title="Calidad del Aire en Colombia",
    page_icon="🌎",
    layout="wide"
)

# Límites máximos permisibles anuales - Resolución 2254 de 2017 (Colombia) en µg/m³
LIMITES_ANUALES_COL = {
    "PM10": 50.0,
    "PM2.5": 25.0,
    "NO2": 60.0,
    "SO2": 50.0
}

NOMBRES_DEPARTAMENTOS = {
    "amazonas": "Amazonas",
    "antioquia": "Antioquia",
    "arauca": "Arauca",
    "atlantico": "Atlántico",
    "bogota": "Bogotá, D.C.",
    "bogota, d.c": "Bogotá, D.C.",
    "bolivar": "Bolívar",
    "boyaca": "Boyacá",
    "caldas": "Caldas",
    "caqueta": "Caquetá",
    "casanare": "Casanare",
    "cauca": "Cauca",
    "cesar": "Cesar",
    "choco": "Chocó",
    "cordoba": "Córdoba",
    "cundinamarca": "Cundinamarca",
    "guainia": "Guainía",
    "guaviare": "Guaviare",
    "huila": "Huila",
    "guajira": "La Guajira",
    "la guajira": "La Guajira",
    "magdalena": "Magdalena",
    "meta": "Meta",
    "narino": "Nariño",
    "norte de santander": "Norte de Santander",
    "putumayo": "Putumayo",
    "quindio": "Quindío",
    "risaralda": "Risaralda",
    "san andres": "San Andrés",
    "santander": "Santander",
    "sucre": "Sucre",
    "tolima": "Tolima",
    "valle del cauca": "Valle del Cauca",
    "vaupes": "Vaupés",
    "vichada": "Vichada"
}

# =====================================================
# 2. FUNCIONES DE LIMPIEZA Y CARGA (OPTIMIZADAS)
# =====================================================

def clave_normalizada(valor):
    texto = str(valor).replace("\u00a0", " ")
    texto = re.sub(r"\s+", " ", texto).strip().lower().rstrip(".")
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )

def limpiar_departamentos_rapido(serie):
    """Normaliza departamentos operando solo sobre valores únicos para mayor velocidad."""
    unicos = serie.dropna().unique()
    mapa_reemplazo = {
        val: NOMBRES_DEPARTAMENTOS.get(clave_normalizada(val), str(val).strip().title())
        for val in unicos
    }
    return serie.map(mapa_reemplazo)

@st.cache_data
def cargar_datos():
    datos = pd.read_csv("dataset.csv", encoding="utf-8-sig")
    datos.columns = datos.columns.str.strip()

    columnas_requeridas = [
        "Nombre del Departamento",
        "Variable",
        "Promedio",
        "Año",
        "Tipo de Estación"
    ]

    faltantes = [col for col in columnas_requeridas if col not in datos.columns]
    if faltantes:
        raise ValueError("Faltan columnas en el CSV: " + ", ".join(faltantes))

    datos["Nombre del Departamento"] = limpiar_departamentos_rapido(
        datos["Nombre del Departamento"]
    )

    for columna in ["Variable", "Tipo de Estación"]:
        datos[columna] = datos[columna].astype("string").str.strip()

    columnas_numericas = [
        "Promedio", "Suma", "No. de datos", "Mediana",
        "Percentil 98", "Máximo", "Mínimo",
        "Excedencias limite actual",
        "Porcentaje excedencias limite actual",
        "Días de excedencias", "Año"
    ]

    for columna in columnas_numericas:
        if columna in datos.columns:
            datos[columna] = pd.to_numeric(
                datos[columna].astype("string").str.replace(",", "", regex=False),
                errors="coerce"
            )

    return datos

@st.cache_data
def convertir_a_csv(dataframe):
    return dataframe.to_csv(index=False).encode("utf-8-sig")

# =====================================================
# 3. INICIALIZACIÓN DE DATOS
# =====================================================

try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("No se encontró `dataset.csv`. Verifica que esté en la misma carpeta que `app.py`.")
    st.stop()
except Exception as error:
    st.error(f"No fue posible cargar el dataset: {error}")
    st.stop()

# =====================================================
# 4. BARRA LATERAL (FILTROS)
# =====================================================

st.sidebar.header("🔎 Filtros del análisis")

departamentos = sorted(df["Nombre del Departamento"].dropna().unique().tolist())
variables = sorted(df["Variable"].dropna().unique().tolist())
anios = sorted(df["Año"].dropna().astype(int).unique().tolist())

departamento_sel = st.sidebar.selectbox(
    "Departamento",
    ["Todos"] + departamentos
)

variables_sel = st.sidebar.multiselect(
    "Contaminantes o variables",
    options=variables,
    default=[v for v in ["PM10", "PM2.5"] if v in variables]
)

anio_sel = st.sidebar.selectbox(
    "Año",
    ["Todos"] + anios
)

# Validación de selección vacía
if not variables_sel:
    st.warning("⚠️ Por favor, selecciona al menos un contaminante en el panel izquierdo para visualizar los resultados.")
    st.stop()

# Aplicar filtros en una sola operación vectorizada
mask = df["Variable"].isin(variables_sel)

if departamento_sel != "Todos":
    mask &= (df["Nombre del Departamento"] == departamento_sel)

if anio_sel != "Todos":
    mask &= (df["Año"] == anio_sel)

# Slider dinámico basado en las variables/filtros actuales
promedios_sub = df.loc[mask, "Promedio"].dropna()
if promedios_sub.empty:
    st.warning("No hay registros numéricos válidos para esta combinación de filtros.")
    st.stop()

min_val, max_val = float(promedios_sub.min()), float(promedios_sub.max())
if min_val < max_val:
    rango_promedio = st.sidebar.slider(
        "Rango del promedio anual (µg/m³)",
        min_value=min_val,
        max_value=max_val,
        value=(min_val, max_val)
    )
    mask &= df["Promedio"].between(rango_promedio[0], rango_promedio[1])
else:
    st.sidebar.caption(f"Valor único disponible: {min_val:.2f} µg/m³")

df_filtrado = df.loc[mask].copy()

if df_filtrado.empty:
    st.warning("Ningún registro cumple con el rango seleccionado.")
    st.stop()

# =====================================================
# 5. ENCABEZADO Y KPIs PRINCIPALES
# =====================================================

st.title("🌎 Análisis de la calidad del aire en Colombia")
st.markdown(
    "Exploración interactiva de registros de estaciones de monitoreo ambiental — "
    "**Promedios anuales frente a la Resolución 2254 de 2017**."
)

# KPIs contextualizados
col1, col2, col3, col4 = st.columns(4)
col1.metric("Registros analizados", f"{len(df_filtrado):,}", f"De {len(df):,} totales")
col2.metric("Departamentos activos", f"{df_filtrado['Nombre del Departamento'].nunique()}")

# Mostrar promedios específicos si PM10 o PM2.5 están presentes (evita promediar contaminantes distintos)
pm10_df = df_filtrado[df_filtrado["Variable"].str.upper() == "PM10"]
pm25_df = df_filtrado[df_filtrado["Variable"].str.upper() == "PM2.5"]

if not pm10_df.empty:
    prom_pm10 = pm10_df["Promedio"].mean()
    col3.metric(
        "Promedio PM10",
        f"{prom_pm10:.1f} µg/m³",
        delta=f"{prom_pm10 - LIMITES_ANUALES_COL['PM10']:+.1f} vs norma (50)",
        delta_color="inverse"
    )
else:
    col3.metric("Contaminante principal", variables_sel[0])

if not pm25_df.empty:
    prom_pm25 = pm25_df["Promedio"].mean()
    col4.metric(
        "Promedio PM2.5",
        f"{prom_pm25:.1f} µg/m³",
        delta=f"{prom_pm25 - LIMITES_ANUALES_COL['PM2.5']:+.1f} vs norma (25)",
        delta_color="inverse"
    )
else:
    col4.metric("Promedio general", f"{df_filtrado['Promedio'].mean():.1f} µg/m³")

st.divider()

# =====================================================
# 6. PESTAÑAS DEL DASHBOARD
# =====================================================

tab_graficos, tab_tiempo, tab_estadistica, tab_datos, tab_narrativa = st.tabs([
    "📊 Comparativa Departamental",
    "📈 Evolución Temporal",
    "🧪 Análisis Estadístico",
    "📋 Datos y Descarga",
    "📝 Resumen Ejecutivo"
])

# --- TAB 1: COMPARATIVA POR DEPARTAMENTO ---
with tab_graficos:
    st.subheader("Concentración promedio por departamento")
    st.caption("La línea punteada roja indica el límite máximo permisible anual según la Resolución 2254 de 2017.")

    # Graficar dinámicamente hasta 2 contaminantes seleccionados (priorizando PM10 y PM2.5 si están)
    vars_a_graficar = sorted(
        variables_sel,
        key=lambda x: (0 if x.upper() == "PM10" else 1 if x.upper() == "PM2.5" else 2, x)
    )

    cols_graf = st.columns(min(len(vars_a_graficar), 2))

    for idx, var in enumerate(vars_a_graficar[:2]):
        datos_var = df_filtrado[df_filtrado["Variable"] == var]
        resumen_var = (
            datos_var.groupby("Nombre del Departamento", as_index=False)["Promedio"]
            .mean()
            .sort_values("Promedio", ascending=True)
        )

        with cols_graf[idx]:
            if not resumen_var.empty:
                fig = px.bar(
                    resumen_var,
                    x="Promedio",
                    y="Nombre del Departamento",
                    orientation="h",
                    text_auto=".1f",
                    title=f"Promedio de {var} por departamento",
                    labels={"Promedio": f"Concentración ({var}) [µg/m³]", "Nombre del Departamento": ""},
                    color="Promedio",
                    color_continuous_scale="YlOrRd" if var.upper() in ["PM10", "PM2.5"] else "Blues"
                )
                fig.update_layout(coloraxis_showscale=False, height=max(400, len(resumen_var) * 24))

                limite = LIMITES_ANUALES_COL.get(var.upper())
                if limite:
                    fig.add_vline(
                        x=limite,
                        line_dash="dash",
                        line_color="red",
                        annotation_text=f"Límite anual ({limite})",
                        annotation_position="top right"
                    )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info(f"Sin datos de {var} para los filtros actuales.")

    if len(vars_a_graficar) > 2:
        st.info("Mostrando los 2 primeros contaminantes seleccionados. Ajusta el filtro lateral para visualizar otros.")

# --- TAB 2: EVOLUCIÓN TEMPORAL ---
with tab_tiempo:
    st.subheader("Comportamiento histórico a lo largo de los años")
    if df_filtrado["Año"].nunique() > 1:
        df_anual = (
            df_filtrado.groupby(["Año", "Variable"], as_index=False)["Promedio"]
            .mean()
            .sort_values("Año")
        )
        fig_ts = px.line(
            df_anual,
            x="Año",
            y="Promedio",
            color="Variable",
            markers=True,
            title="Tendencia del promedio anual por contaminante",
            labels={"Promedio": "Concentración promedio (µg/m³)", "Año": "Año de monitoreo"}
        )
        fig_ts.update_xaxes(dtick=1)
        st.plotly_chart(fig_ts, use_container_width=True)
    else:
        st.info("Selecciona 'Todos' en el filtro de **Año** para visualizar la tendencia histórica completa.")

# --- TAB 3: ANÁLISIS ESTADÍSTICO CHI-CUADRADO ---
with tab_estadistica:
    st.subheader("Relación entre tipo de contaminante y tipo de estación")
    st.markdown(
        "Evaluamos mediante la **prueba Chi-cuadrado** si el contaminante monitoreado depende "
        "del tipo de estación (por ejemplo: tráfico, fondo, industrial)."
    )

    datos_chi2 = df_filtrado[["Variable", "Tipo de Estación"]].dropna()

    with st.expander("🔍 Ver auditoría de calidad de datos para la prueba"):
        c_aud1, c_aud2, c_aud3 = st.columns(3)
        c_aud1.metric("Registros válidos", f"{len(datos_chi2):,}")
        c_aud2.metric("Sin tipo de estación", f"{df_filtrado['Tipo de Estación'].isna().sum():,}")
        c_aud3.metric("Sin contaminante", f"{df_filtrado['Variable'].isna().sum():,}")

    chi2_val, p_valor, grados_libertad = None, None, None

    if len(datos_chi2) > 0:
        tabla_contingencia = pd.crosstab(
            datos_chi2["Variable"],
            datos_chi2["Tipo de Estación"]
        )

        if tabla_contingencia.shape[0] >= 2 and tabla_contingencia.shape[1] >= 2:
            chi2_val, p_valor, grados_libertad, _ = chi2_contingency(tabla_contingencia)

            c1, c2, c3 = st.columns(3)
            c1.metric("Estadístico Chi-cuadrado", f"{chi2_val:,.2f}")
            c2.metric("Valor p", f"{p_valor:.4e}")
            c3.metric("Grados de libertad", grados_libertad)

            if p_valor < 0.05:
                st.success(
                    "**Interpretación práctica:** Existe una asociación estadísticamente significativa "
                    "(p < 0.05). Esto significa que el tipo de contaminante registrado **sí varía según "
                    "el tipo de estación** y no se debe al azar."
                )
            else:
                st.info(
                    "**Interpretación práctica:** No hay evidencia suficiente (p ≥ 0.05) para afirmar "
                    "que el contaminante dependa del tipo de estación en este subconjunto."
                )

            st.markdown("#### Distribución de registros (Tabla de contingencia)")
            st.dataframe(tabla_contingencia, use_container_width=True)
        else:
            st.info(
                "Se requieren al menos **2 contaminantes** y **2 tipos de estación** distintos "
                "en los filtros para ejecutar la prueba estadística."
            )
    else:
        st.info("No hay registros completos para realizar la prueba.")

# --- TAB 4: DATOS Y DESCARGA ---
with tab_datos:
    st.subheader("Explorador de registros filtrados")

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Año": st.column_config.NumberColumn("Año", format="%d"),
            "Promedio": st.column_config.NumberColumn("Promedio (µg/m³)", format="%.2f"),
            "Máximo": st.column_config.NumberColumn("Máximo", format="%.2f"),
            "Mínimo": st.column_config.NumberColumn("Mínimo", format="%.2f"),
            "Porcentaje excedencias limite actual": st.column_config.NumberColumn(
                "% Excedencias", format="%.1f%%"
            )
        }
    )

    st.download_button(
        label="⬇️ Descargar subconjunto actual en CSV",
        data=convertir_a_csv(df_filtrado),
        file_name="datos_calidad_aire_filtrados.csv",
        mime="text/csv"
    )

# --- TAB 5: NARRATIVA DINÁMICA PARA AUDIENCIA NO TÉCNICA ---
with tab_narrativa:
    st.subheader("Hallazgos clave según tu selección actual")

    # Cálculo dinámico de hallazgos según filtros vigentes
    alcance_geo = f"el departamento de **{departamento_sel}**" if departamento_sel != "Todos" else "**toda Colombia**"
    alcance_tiempo = f"el año **{anio_sel}**" if anio_sel != "Todos" else f"el periodo **{int(df_filtrado['Año'].min())}–{int(df_filtrado['Año'].max())}**"

    st.markdown(f"""
    #### 1. ¿Qué estamos analizando?
    Se están evaluando **{len(df_filtrado):,} registros** de estaciones de monitoreo en {alcance_geo} durante {alcance_tiempo}, 
    enfocados en las variables: **{", ".join(variables_sel)}**.
    """)

    # Hallazgos dinámicos de ranking
    hallazgos_ranking = []
    for var in ["PM10", "PM2.5"]:
        sub = df_filtrado[df_filtrado["Variable"].str.upper() == var]
        if not sub.empty:
            top_deptos = (
                sub.groupby("Nombre del Departamento")["Promedio"]
                .mean()
                .sort_values(ascending=False)
            )
            lider = top_deptos.index[0]
            val_lider = top_deptos.iloc[0]
            limite = LIMITES_ANUALES_COL[var]
            estado = "supera" if val_lider > limite else "se mantiene dentro de"
            otros = ", ".join(top_deptos.index[1:4].tolist())

            texto_var = f"- **{var}:** El promedio más alto se registra en **{lider}** ({val_lider:.1f} µg/m³), lo cual **{estado}** el límite anual nacional de {limite:.0f} µg/m³."
            if otros:
                texto_var += f" Le siguen en concentración: *{otros}*."
            hallazgos_ranking.append(texto_var)

    # Hallazgo dinámico de chi-cuadrado
    texto_chi = ""
    if p_valor is not None:
        if p_valor < 0.05:
            texto_chi = (
                f"- **Relación con el entorno:** Con **{len(datos_chi2):,} registros**, se confirma estadísticamente "
                f"(p = {p_valor:.4f}) que los contaminantes predominantes cambian según el tipo de estación de monitoreo."
            )
        else:
            texto_chi = (
                f"- **Relación con el entorno:** Con **{len(datos_chi2):,} registros**, no se detecta una diferencia "
                f"estadísticamente significativa (p = {p_valor:.4f}) entre los tipos de estación."
            )

    st.markdown("#### 2. ¿Qué muestran los datos?")
    if hallazgos_ranking or texto_chi:
        for linea in hallazgos_ranking:
            st.markdown(linea)
        if texto_chi:
            st.markdown(texto_chi)
    else:
        st.markdown(
            f"- El promedio general para las variables seleccionadas es de **{df_filtrado['Promedio'].mean():.2f} µg/m³**."
        )

st.info(
    "**📊 Concentración de los incumplimientos:** Existe una relación muy estrecha entre "
    "la cantidad de días que se rebasa la norma y el volumen total de excedencias registradas. "
    "En términos de gestión, esto indica que los lugares o periodos con mayor número de días "
    "afectados no presentan incumplimientos aislados o marginales, sino una alta acumulación "
    "de eventos fuera de norma, lo que permite usar cualquiera de los dos indicadores como "
    "señal confiable para priorizar zonas de control."
)

    st.markdown("""
    #### 3. ¿Qué significa y qué se recomienda?
    - **Priorización territorial:** Concentrar las estrategias de control de emisiones (transporte, industria y quemas) en los territorios que superan los umbrales de la Resolución 2254 de 2017.
    - **Interpretación cautelosa:** Una asociación estadística entre el tipo de estación y el contaminante indica dónde se detecta más cada sustancia, pero no demuestra por sí sola su fuente exacta de origen.
    - **Continuidad del monitoreo:** Mantener la cobertura y calidad de reporte de las estaciones para evaluar el impacto real de las políticas ambientales a lo largo del tiempo.
    """)

# =====================================================
# PIE DE PÁGINA
# =====================================================

st.divider()
st.caption(
    "Fuente: Datos abiertos de calidad del aire en Colombia (SISAIRE / IDEAM). "
    "Referencia normativa: Resolución 2254 de 2017."
)