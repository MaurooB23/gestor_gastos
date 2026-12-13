from datetime import date

import streamlit as st

from main import (
    CATEGORIAS,
    MAX_DESCRIPCION,
    MONTO_ALTO,
    es_duplicado,
    escribir_gasto,
    filtrar_gastos,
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


def a_csv(tabla, index=False):
    """Convierte una tabla de Pandas en bytes CSV (UTF-8 con BOM, para que Excel lea bien las tildes)."""
    return tabla.to_csv(index=index).encode("utf-8-sig")


def pantalla_reportes():
    st.title("📊 Reportes")

    df = leer_gastos()

    if df.empty:
        st.info("Todavía no hay gastos cargados.")
        return

    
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
        por_categoria = (
            df.groupby("categoria")["monto"].sum().sort_values(ascending=False)
        )
        st.bar_chart(por_categoria)

        tabla_categoria = por_categoria.to_frame("Monto")
        tabla_categoria["Porcentaje"] = (
            tabla_categoria["Monto"] / total * 100
        ).round(2)
        st.dataframe(tabla_categoria)

        st.download_button(
            "⬇️ Descargar resumen por categoría (CSV)",
            data=a_csv(tabla_categoria, index=True),
            file_name="resumen_por_categoria.csv",
            mime="text/csv",
        )

    with tab_mes:
        mes = df["fecha"].dt.to_period("M").astype(str)
        por_mes = df.groupby(mes)["monto"].sum()
        st.bar_chart(por_mes)

        tabla_mes = por_mes.rename_axis("mes").to_frame("Monto")
        st.download_button(
            "⬇️ Descargar resumen por mes (CSV)",
            data=a_csv(tabla_mes, index=True),
            file_name="resumen_por_mes.csv",
            mime="text/csv",
        )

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
        st.subheader("Filtros")

        fecha_min = df["fecha"].min().date()
        fecha_max = df["fecha"].max().date()
        todas_las_categorias = sorted(df["categoria"].unique())

        col_a, col_b = st.columns(2)
        rango = col_a.date_input(
            "Rango de fechas",
            value=(fecha_min, fecha_max),
            min_value=fecha_min,
            max_value=fecha_max,
            format="YYYY-MM-DD",
        )
        categorias = col_b.multiselect(
            "Categorías",
            options=todas_las_categorias,
            default=todas_las_categorias,
        )

        col_c, col_d = st.columns(2)
        monto_min = col_c.number_input(
            "Monto mínimo ($)", min_value=0.0, value=0.0, step=100.0, format="%.2f"
        )
        monto_max = col_d.number_input(
            "Monto máximo ($)",
            min_value=0.0,
            value=float(df["monto"].max()),
            step=100.0,
            format="%.2f",
        )

        if len(rango) != 2:
            st.info("Elegí la fecha de inicio y la de fin para filtrar.")
        else:
            desde, hasta = rango
            filtrado = filtrar_gastos(df, desde, hasta, categorias, monto_min, monto_max)

            if filtrado.empty:
                st.warning("No hay gastos que cumplan con los filtros.")
            else:
                tabla = preparar_tabla(filtrado)
                st.caption(
                    f"{len(filtrado)} gastos · Total: ${filtrado['monto'].sum():,.2f}"
                )
                st.dataframe(tabla, hide_index=True, column_config=CONFIG_COLUMNAS)
                st.download_button(
                    "⬇️ Descargar gastos filtrados (CSV)",
                    data=a_csv(tabla),
                    file_name="gastos_filtrados.csv",
                    mime="text/csv",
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


st.sidebar.title(" Gestor de gastos")
seccion = st.sidebar.radio("Ir a", ["📊 Reportes", "➕ Cargar gasto"])

if seccion == "📊 Reportes":
    pantalla_reportes()
else:
    pantalla_cargar()