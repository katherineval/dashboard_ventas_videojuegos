import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de la página
st.set_page_config(page_title="Dashboard Ventas Videojuegos", page_icon="🎮", layout=   "wide")

# Título
st.title("🎮 Dashboard de Ventas de Videojuegos")

# Cargar datos
@st.cache_data
def load_data():
    file_path = "Ventas Videojuegos.xlsx"
    df = pd.read_excel(file_path)
    # Limpieza básica
    df = df.dropna(subset=['Año'])  # Eliminar filas sin año
    df['Año'] = df['Año'].astype(int)
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error al cargar el archivo: {e}")
    st.stop()

# Sidebar - Filtros
st.sidebar.header("Filtros")

# Filtro Año
min_year = int(df['Año'].min())
max_year = int(df['Año'].max())
selected_years = st.sidebar.slider("Selecciona el rango de años", min_year, max_year, (min_year, max_year))

# Filtro Plataforma
all_platforms = df['Plataforma'].unique().tolist()
selected_platforms = st.sidebar.multiselect("Selecciona Plataforma(s)", all_platforms, default=all_platforms[:7])

# Filtro Género
all_genres = df['Genero'].unique().tolist()
selected_genres = st.sidebar.multiselect("Selecciona Género(s)", all_genres, default=all_genres)

# Aplicar filtros
df_filtered = df[
    (df['Año'] >= selected_years[0]) & 
    (df['Año'] <= selected_years[1]) &
    (df['Plataforma'].isin(selected_platforms)) &
    (df['Genero'].isin(selected_genres))
]

if df_filtered.empty:
    st.warning("No hay datos para los filtros seleccionados.")
    st.stop()

# KPIs
col1, col2, col3, col4 = st.columns(4)

total_sales = df_filtered['Ventas Global'].sum()
top_game = df_filtered.loc[df_filtered['Ventas Global'].idxmax(), 'Nombre']
top_publisher = df_filtered.groupby('Editorial')['Ventas Global'].sum().idxmax()
total_games = len(df_filtered)

col1.metric("Ventas Totales Globales", f"{total_sales:,.2f} M")
col2.metric("Juego Más Vendido", top_game)
col3.metric("Editorial Top", top_publisher)
col4.metric("Total Juegos", total_games)

st.markdown("---")

# Gráficos
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Ventas Globales por Año")
    sales_by_year = df_filtered.groupby('Año')['Ventas Global'].sum().reset_index()
    fig_year = px.bar(sales_by_year, x='Año', y='Ventas Global', title="Ventas por Año", color_discrete_sequence=['#4C78A8'])
    st.plotly_chart(fig_year, use_container_width=True)

with col_right:
    st.subheader("Ventas Globales por Género")
    sales_by_genre = df_filtered.groupby('Genero')['Ventas Global'].sum().reset_index()
    fig_genre = px.pie(sales_by_genre, values='Ventas Global', names='Genero', title="Distribución por Género", hole=0.4)
    st.plotly_chart(fig_genre, use_container_width=True)

st.subheader("Top 10 Juegos por Ventas Globales")
top_10_games = df_filtered.nlargest(10, 'Ventas Global')
fig_top10 = px.bar(top_10_games, x='Ventas Global', y='Nombre', orientation='h', title="Top 10 Juegos", color='Ventas Global', color_continuous_scale='Viridis')
fig_top10.update_layout(yaxis={'categoryorder':'total ascending'})
st.plotly_chart(fig_top10, use_container_width=True)

st.markdown("---")
st.subheader("Datos Detallados")
st.dataframe(df_filtered)
