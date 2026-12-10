import streamlit as st

from main import leer_gastos

st.set_page_config(page_title="Gestor de gastos", page_icon="💰", layout="wide")


def preparar_tabla(datos):
    """Ordena los gastos del más nuevo al más viejo y deja la fecha sin hora."""
    tabla = datos.sort_values("fecha", ascending=False).copy()
    tabla["fecha"] = tabla["fecha"].dt.date
    return tabla


CONFIG_COLUMNAS = {
    "monto": st.column_config.NumberColumn("Monto", format="$%.2f"),
}

st.title("💰 Gestor de gastos personales")

df = leer_gastos()

if df.empty:
    st.info("Todavía no hay gastos cargados.")
    st.stop()


total = df["monto"].sum()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total gastado", f"${total:,.2f}")
col2.metric("Cantidad de gastos", len(df))
col3.metric("Gasto promedio", f"${df['monto'].mean():,.2f}")
col4.metric("Gasto más alto", f"${df['monto'].max():,.2f}")


tab_categoria, tab_mes, tab_todos = st.tabs(
    ["Por categoría", "Por mes", "Todos los gastos"]
)

with tab_categoria:
    por_categoria = df.groupby("categoria")["monto"].sum().sort_values(ascending=False)
    st.bar_chart(por_categoria)

    tabla_categoria = por_categoria.to_frame("Monto")
    tabla_categoria["Porcentaje"] = (tabla_categoria["Monto"] / total * 100).round(2)
    st.dataframe(tabla_categoria)

with tab_mes:
    mes = df["fecha"].dt.to_period("M").astype(str)
    por_mes = df.groupby(mes)["monto"].sum()
    st.bar_chart(por_mes)

    st.subheader("Detalle de un mes")
    mes_elegido = st.selectbox("Elegí un mes", sorted(por_mes.index, reverse=True))
    df_mes = df[mes == mes_elegido]

    st.metric("Total del mes", f"${df_mes['monto'].sum():,.2f}")
    st.dataframe(preparar_tabla(df_mes), hide_index=True, column_config=CONFIG_COLUMNAS)

with tab_todos:
    st.dataframe(preparar_tabla(df), hide_index=True, column_config=CONFIG_COLUMNAS)