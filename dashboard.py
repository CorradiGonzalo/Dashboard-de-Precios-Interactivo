import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(page_title="Monitor de Precios", layout="wide")

#Simulacion de datos

@st.cache_data #para que no cargue los datos cada vez que iniciamos
def cargar_datos():
    fechas = pd.date_range(end=datetime.today(), periods=30)

    datos = pd.DataFrame({
        "Fecha": fechas,
        "Laptop Gamer": np.random.uniform(800, 1200, 30),
        "Monitor 4K": np.random.uniform(300, 450, 30),    
        "Auriculares Sony": np.random.uniform(50, 100, 30),
    })


    datos.set_index("Fecha", inplace=True)
    return datos

df = cargar_datos()

#barra lateral
st.sidebar.header("Subir Excel")
archivo_subido = st.sidebar.file_uploader("Sube tu Excel (.xlsx)", type=["xlsx"])
st.sidebar.divider()


st.sidebar.header("Filtros")
st.sidebar.write("Controladores de Dashboard")


#Seleccion de datos
if archivo_subido is not None:
    try:
        df_nuevo = pd.read_excel(archivo_subido)

        if 'Fecha' in df_nuevo.columns:
            df['Fecha'] = pd.to_datetime(df['Fecha'])
            df.set_index('Fecha', inplace=True)
            st.success("Archivo cargado correctamente.")
        else:
            st.warning("El excel debe tener una columna llamada 'Fecha'.")
        df = df_nuevo
    except Exception as e:
        st.error(f"Error al leer el archivo: {e}")

    else:
        st.info("Estas viendo datos de demostracion. Sube un excel para ver tus productos reales.")
#Selector de Productos
if df is not None:
    productos_disponibles = df.columns.to_list()

    productos_seleccionados = st.sidebar.multiselect(
        "Selecciona Productos:",
        options = productos_disponibles,
        default = productos_disponibles
    )

#Mostrar/Ocultar datos crudos

mostrar_tabla = st.sidebar.checkbox("Ver tabla de Datos", value=False)


#Main
st.title("Tablero de Control: Evolucion de Precios")
st.markdown("""
Esta aplicación permite visualizar la **volatilidad de precios** de productos tecnologicos rastreados por nuestro *Bot de Scraping*.
            """)

#KPI's
if productos_seleccionados:
    prod_principal = productos_seleccionados[0]
    precio_actual = df[prod_principal].iloc[-1]
    col1, col2, col3 = st.columns(3)
    if len(df) >= 2:
        precio_ayer = df[prod_principal].iloc[-2]
        diferencia = precio_actual - precio_ayer
        
        col1.metric(
            label=f"Precio Actual ({prod_principal})", 
            value=f"${precio_actual:.2f}", 
            delta=f"{diferencia:.2f}"
        )
    else:
        col1.metric(
            label=f"Precio Actual ({prod_principal})", 
            value=f"${precio_actual:.2f}"
        )
st.divider()

if productos_seleccionados:
    st.subheader("Tendencia de Precios (Ultimos 30 dias)")
    st.line_chart(df[productos_seleccionados])
else:
    st.warning("Por favor, selecciona al menos un producto en la barra lateral.")

#Tabla de datos
if mostrar_tabla:
    st.subheader("Datos Detallados")
    st.dataframe(df)

    