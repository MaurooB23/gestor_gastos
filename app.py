from datetime import date

import streamlit as st

from main import (
    CATEGORIAS,
    MAX_DESCRIPCION,
    MONTO_ALTO,
    es_duplicado,
    escribir_gasto,
    leer_gastos,
)

st.set_page_config(page_title="Gestor de gastos", page_icon="💰", layout="wide")

CONFIG_COLUMNAS = {
    "monto": st.column_config.NumberColumn("Monto", format="$%.2f"),
}


def preparar_tabla(datos):
    """Ordena los gastos del más nuevo al más viejo y deja la fecha sin hora."""
    tabla = datos.sort_values("fecha", ascending=False).copy()
    tabla["fecha"] = tabla["fecha"].dt.date
    return tabla


def pantalla_reportes():
    st.title("📊 Reportes")

    df = leer_gastos()

    if df.empty:
        st.info("Todavía no hay gastos cargados.")
        return

    # --- Resumen general ---
    total = df["monto"].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total gastado", f"${total:,.2f}")
    col2.metric("Cantidad de gastos", len(df))
    col3.metric("Gasto promedio", f"${df['monto'].mean():,.2f}")
    col4.metric("Gasto más alto", f"${df['monto'].max():,.2f}")

    # --- Secciones ---
    tab_categoria, tab_mes, tab_todos = st.tabs(
        ["Por categoría", "Por mes", "Todos los gastos"]
    )

    with tab_categoria:
        por_categoria = (
            df.groupby("categoria")["monto"].sum().sort_values(ascending=False)
        )
        st.bar_chart(por_categoria)

        tabla_categoria = por_categoria.to_frame("Monto")
        tabla_categoria["Porcentaje"] = (
            tabla_categoria["Monto"] / total * 100
        ).round(2)
        st.dataframe(tabla_categoria)

    with tab_mes:
        mes = df["fecha"].dt.to_period("M").astype(str)
        por_mes = df.groupby(mes)["monto"].sum()
        st.bar_chart(por_mes)

        st.subheader("Detalle de un mes")
        mes_elegido = st.selectbox(
            "Elegí un mes", sorted(por_mes.index, reverse=True)
        )
        df_mes = df[mes == mes_elegido]

        st.metric("Total del mes", f"${df_mes['monto'].sum():,.2f}")
        st.dataframe(
            preparar_tabla(df_mes), hide_index=True, column_config=CONFIG_COLUMNAS
        )

    with tab_todos:
        st.dataframe(
            preparar_tabla(df), hide_index=True, column_config=CONFIG_COLUMNAS
        )


def pantalla_cargar():
    st.title("➕ Cargar un gasto")

    with st.form("form_gasto"):
        fecha = st.date_input(
            "Fecha", value=date.today(), max_value=date.today(), format="YYYY-MM-DD"
        )
        monto = st.number_input(
            "Monto ($)", min_value=0.0, value=0.0, step=100.0, format="%.2f"
        )
        categoria = st.selectbox("Categoría", list(CATEGORIAS.values()))
        descripcion = st.text_input(
            "Descripción (opcional)", max_chars=MAX_DESCRIPCION
        )
        confirmar_alto = st.checkbox(
            f"Confirmo el monto (obligatorio desde ${MONTO_ALTO:,.0f})"
        )
        confirmar_duplicado = st.checkbox(
            "Guardar igualmente si parece un gasto duplicado"
        )
        enviado = st.form_submit_button("Guardar gasto")

    if not enviado:
        return

    gasto = {
        "fecha": fecha,
        "monto": round(monto, 2),
        "categoria": categoria,
        "descripcion": descripcion.strip() or "Sin Descripcion",
    }

    if gasto["monto"] <= 0:
        st.error("El monto debe ser mayor a 0.")
    elif gasto["monto"] >= MONTO_ALTO and not confirmar_alto:
        st.warning(
            f"Monto alto (${gasto['monto']:,.2f}). "
            "Marcá la casilla de confirmación y volvé a guardar."
        )
    elif es_duplicado(gasto, leer_gastos()) and not confirmar_duplicado:
        st.warning(
            "Posible gasto duplicado (misma fecha, monto y categoría). "
            "Marcá \"Guardar igualmente\" y volvé a guardar."
        )
    else:
        ok, mensaje = escribir_gasto(gasto)
        if ok:
            st.success(mensaje)
        else:
            st.error(mensaje)


st.sidebar.title("💰 Gestor de gastos")
seccion = st.sidebar.radio("Ir a", ["📊 Reportes", "➕ Cargar gasto"])

if seccion == "📊 Reportes":
    pantalla_reportes()
else:
    pantalla_cargar()