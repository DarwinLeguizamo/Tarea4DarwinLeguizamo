"""
Dashboard interactivo de la rotación de personal del data set IBM HR Analytics Employee Attrition
Darwin Camilo Leguizamo Suarez - Grupo 32
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from scipy import stats

# 1. Configuración general

st.set_page_config(page_title="Rotación de personal - IBM HR", layout="wide")
sns.set_theme(style="whitegrid")

st.markdown(
    """
    <style>
    [data-testid="stSlider"] { filter: hue-rotate(220deg); }
    [data-testid="stMultiSelect"] { filter: hue-rotate(220deg); }
    </style>
    """,
    unsafe_allow_html=True,
)

ARCHIVO = "dataset.csv"
COLORES = {"Se quedó": "#2b5c8f", "Se fue": "#e74c3c"}  # azul para se quedó y rojo para se fue
ORDEN_EDAD = ["18-29", "30-39", "40-49", "50-60"]  # mismos rangos utilizados en la Tarea 3

DEPARTAMENTOS = {
    "Research & Development": "Investigación y desarrollo",
    "Sales": "Ventas",
    "Human Resources": "Recursos humanos",
}
CARGOS = {
    "Sales Executive": "Ejecutivo en ventas",
    "Research Scientist": "Cientifico investigador",
    "Laboratory Technician": "Tecnico del laboratorio",
    "Manufacturing Director": "Director de manufactura",
    "Healthcare Representative": "Representante de salud",
    "Manager": "Gerente",
    "Sales Representative": "Representante de ventas",
    "Research Director": "Director de investigación",
    "Human Resources": "Recursos humanos",
}

# 2. Carga de datos

@st.cache_data
def cargar_datos():
    df = pd.read_csv(ARCHIVO)
    df["Rotación"] = df["Attrition"].map({"Yes": "Se fue", "No": "Se quedó"})
    df["Horas extra"] = df["OverTime"].map({"Yes": "Sí", "No": "No"})
    df["Departamento"] = df["Department"].map(DEPARTAMENTOS)
    df["Cargo"] = df["JobRole"].map(CARGOS)
    df["Rotacion_pct"] = (df["Attrition"] == "Yes").astype(int) * 100
    df["GrupoEdad"] = pd.cut(df["Age"], bins=[17, 29, 39, 49, 60], labels=ORDEN_EDAD)
    return df


df = cargar_datos()


# 3. Funciones de graficos

def mostrar(fig):
    st.pyplot(fig)
    plt.close(fig)


def grafico_cargos(d):
    """Grafico 1 de mi tarea 3, empleados por cargo"""
    orden = d["Cargo"].value_counts().index
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.countplot(data=d, y="Cargo", order=orden, color="#2b5c8f", ax=ax)
    for contenedor in ax.containers:
        ax.bar_label(contenedor, padding=3, fontsize=9)
    ax.set_title("Empleados hay en cada cargo", fontweight="bold")
    ax.set_xlabel("Número de empleados")
    ax.set_ylabel("")
    fig.tight_layout()
    return fig


def grafico_ingreso_rotacion(d):
    """Grafico 2 de mi tarea 3, ingreso mensual segun si se fue o se quedo"""
    orden = [g for g in ["Se quedó", "Se fue"] if g in d["Rotación"].unique()]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.boxplot(
        data=d, x="Rotación", y="MonthlyIncome", order=orden, hue="Rotación",
        hue_order=orden, palette=COLORES, legend=False, showmeans=True,
        meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": "black", "markersize": 7},
        ax=ax,
    )
    ax.set_title("¿Ganan menos quienes se van?", fontweight="bold")
    ax.set_xlabel("Situación del empleado")
    ax.set_ylabel("Ingreso mensual")
    fig.tight_layout()
    return fig


def grafico_tasa_horas_extra(d):
    """Gráfico 7 de mi tarea 3, porcentaje de salidas por departamento y horas extra"""
    t = d.groupby(["Departamento", "Horas extra"])["Rotacion_pct"].mean().reset_index()
    orden = [h for h in ["No", "Sí"] if h in t["Horas extra"].unique()]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.barplot(
        data=t, x="Departamento", y="Rotacion_pct", hue="Horas extra", hue_order=orden,
        palette={"No": "#2b5c8f", "Sí": "#e67e22"}, ax=ax,
    )
    for contenedor in ax.containers:
        ax.bar_label(contenedor, fmt="%.1f%%", padding=3, fontsize=9)
    ax.set_title("De cada 100 empleados cuantos se van segun sus horas extra", fontweight="bold")
    ax.set_xlabel("Departamento")
    ax.set_ylabel("Porcentaje de empleados que dejarón la empresa")
    ax.legend(title="¿Trabaja horas extra?")
    fig.tight_layout()
    return fig


def grafico_experiencia_ingreso(d):
    """Gráfico 4 de mi tarea 3, experiencia vs ingreso"""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.scatterplot(
        data=d, x="TotalWorkingYears", y="MonthlyIncome", hue="Rotación",
        palette=COLORES, alpha=0.55, edgecolor=None, ax=ax,
    )
    if len(d) > 2 and d["TotalWorkingYears"].nunique() > 1:
        m, b = np.polyfit(d["TotalWorkingYears"], d["MonthlyIncome"], 1)
        xs = np.linspace(d["TotalWorkingYears"].min(), d["TotalWorkingYears"].max(), 50)
        ax.plot(xs, m * xs + b, color="black", linestyle="--", linewidth=2, label="Tendencia general")
    ax.set_title("Más años de experiencia, mayor ingreso", fontweight="bold")
    ax.set_xlabel("Años totales de experiencia laboral")
    ax.set_ylabel("Ingreso mensual")
    ax.legend(title="Situación", frameon=True)
    fig.tight_layout()
    return fig


def grafico_violin_edad(d):
    """Gráfico 5 de mi tarea 3, ingreso mensual por grupo de edad y rotación"""
    grupos = set(d["GrupoEdad"].astype(str))
    orden = [g for g in ORDEN_EDAD if g in grupos]
    niveles = [n for n in ["Se quedó", "Se fue"] if n in set(d["Rotación"])]
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.violinplot(
        data=d, x="GrupoEdad", y="MonthlyIncome", hue="Rotación", order=orden, hue_order=niveles,
        split=len(niveles) == 2, inner="quart", cut=0, palette=COLORES, ax=ax,
    )
    ax.set_title("Ingreso mensual por edad: izquierda se quedó y derecha se fue", fontweight="bold")
    ax.set_xlabel("Grupo de edad")
    ax.set_ylabel("Ingreso mensual")
    ax.legend(title="Situación", frameon=True)
    fig.tight_layout()
    return fig


# 3.1 Textos de los gráficos

def texto_guia(con_filtros):
    st.markdown(f"**Con los filtros actuales:** {con_filtros}")


def frase_cargos(d):
    vc = d["Cargo"].value_counts()
    if len(vc) == 1:
        n = vc.iloc[0]
        return f"Solo queda un cargo: {vc.index[0]} ({n} {'empleado' if n == 1 else 'empleados'})."
    return (
        f"El cargo con mas empleados es {vc.index[0]} ({vc.iloc[0]}) "
        f"y el que tiene menos es {vc.index[-1]} ({vc.iloc[-1]})."
    )


def frase_ingreso(d):
    g = d.groupby("Rotación")["MonthlyIncome"].agg(["mean", "median"])
    if "Se fue" in g.index and "Se quedó" in g.index:
        return (
            f"Quienes se fueron ganan en promedio {g.loc['Se fue', 'mean']:,.0f} y quienes se quedaron "
            f"{g.loc['Se quedó', 'mean']:,.0f}. El valor del medio o mediana es "
            f"{g.loc['Se fue', 'median']:,.0f} frente a {g.loc['Se quedó', 'median']:,.0f}."
        )
    quienes = "se fueron" if g.index[0] == "Se fue" else "se quedaron"
    return f"Solo hay empleados que {quienes}, así que no se pueden comparar los dos grupos."


def frase_horas_extra(d):
    t = d.groupby("Horas extra")["Rotacion_pct"].mean()
    if "Sí" in t.index and "No" in t.index:
        return (
            f"Entre quienes hacen horas extra se fue el {t['Sí']:.1f} % "
            f"y entre quienes no las hacen, el {t['No']:.1f} %."
        )
    con_o_sin = "con" if t.index[0] == "Sí" else "sin"
    return (
        f"Solo hay empleados {con_o_sin} horas extra y entre ellos se fue el {t.iloc[0]:.1f} %. "
        "Pon el filtro de horas extra en 'Todos' para comparar."
    )


def frase_experiencia(d):
    if len(d) < 3 or d["TotalWorkingYears"].nunique() < 2 or d["MonthlyIncome"].nunique() < 2:
        return "Hay muy pocos datos para ver una tendencia."
    r = d["TotalWorkingYears"].corr(d["MonthlyIncome"])  # con todos los empleados donde r = 0.77
    if r >= 0.6:
        return "La línea sube de forma clara: a más años de experiencia, el ingreso suele ser mayor."
    if r >= 0.3:
        return "La línea sube de forma moderada: con más experiencia el ingreso tiende a subir, pero hay mucha diferencia entre personas."
    if r > -0.3:
        return "No se ve una tendencia clara entre experiencia e ingreso en este grupo."
    return "La línea baja: en este grupo entre más experiencia coincide con menor ingreso."


def frase_edad(d):
    t = d.groupby("GrupoEdad", observed=True)["Rotacion_pct"].agg(["mean", "count"])
    if len(t) < 2:
        return "Con estos filtros solo queda un grupo de edad, así que no se puede comparar."
    alto, bajo = t["mean"].idxmax(), t["mean"].idxmin()
    if alto == bajo:
        return "Todos los grupos de edad tienen el mismo porcentaje de salidas."
    texto = (
        f"El grupo con más salidas es el de {alto} años con {t.loc[alto, 'mean']:.1f} % "
        f"y el de menos salidas es el de {bajo} años con {t.loc[bajo, 'mean']:.1f} %."
    )
    if (t["count"] < 30).any():
        texto += " Algunos grupos tienen pocos empleados, así que esos porcentajes pueden variar mucho."
    return texto

# 4. Titulo

st.title("¿Por qué se van los empleados? Rotación de personal en IBM")
st.caption(
    "Análisis exploratorio del dataset IBM HR Analytics Employee Attrition & Performance de "
    "1.470 empleados."
)

# 5. Filtros

with st.sidebar:
    st.header("Darwin Leguizamo")
    st.header("Filtros")
   
    deptos_disponibles = sorted(df["Departamento"].unique())
    deptos = st.multiselect("Departamento", deptos_disponibles, default=deptos_disponibles)

    horas_extra = st.selectbox("Horas extras", ["Todos", "Sí", "No"])

    ing_min, ing_max = int(df["MonthlyIncome"].min()), int(df["MonthlyIncome"].max())
    rango_ingreso = st.slider("Ingreso mensual", ing_min, ing_max, (ing_min, ing_max), step=100)

    edad_min, edad_max = int(df["Age"].min()), int(df["Age"].max())
    rango_edad = st.slider("Edad (años)", edad_min, edad_max, (edad_min, edad_max))

filtrado = df[
    df["Departamento"].isin(deptos)
    & df["MonthlyIncome"].between(*rango_ingreso)
    & df["Age"].between(*rango_edad)
]
if horas_extra != "Todos":
    filtrado = filtrado[filtrado["Horas extra"] == horas_extra]

if filtrado.empty:
    st.warning("Con los filtros elegidos no hay empleados.")
    st.stop()

st.sidebar.success(f"{len(filtrado):,} de {len(df):,} empleados cumplen estos filtros")

# 6. Exploración de datos

st.header("1. Exploración de datos")

variables = {"Ingreso mensual": "MonthlyIncome", "Edad": "Age", "Años en la empresa": "YearsAtCompany"}
nombre_var = st.selectbox("Datos a resumir", list(variables.keys()))
serie = filtrado[variables[nombre_var]]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Empleados", f"{len(filtrado):,}")
c2.metric(f"Promedio de {nombre_var.lower()}", f"{serie.mean():,.1f}")
c3.metric("Variación entre empleados", f"{serie.std():,.1f}" if len(serie) > 1 else "—")
c4.metric("Porcentaje que se fue", f"{filtrado['Rotacion_pct'].mean():.1f}%")


tabla = filtrado[
    ["Age", "Departamento", "Cargo", "MonthlyIncome", "YearsAtCompany", "TotalWorkingYears", "Horas extra", "Rotación"]
].rename(columns={
    "Age": "Edad", "MonthlyIncome": "Ingreso mensual",
    "YearsAtCompany": "Años en la empresa", "TotalWorkingYears": "Años de experiencia",
})
st.dataframe(tabla, hide_index=True)
st.download_button(
    "Descargar esta tabla en formato CSV", tabla.to_csv(index=False).encode("utf-8"),
    file_name="empleados_filtrados.csv", mime="text/csv",
)

# 7. Visualizaciones

st.header("2. Visualizaciones")
st.caption("Todos los gráficos se actualizan en base a los filtros.")

# Fila 1: cargos 
f1a, f1b = st.columns(2)
with f1a:
    mostrar(grafico_cargos(filtrado))
    texto_guia(frase_cargos(filtrado))
with f1b:
    mostrar(grafico_ingreso_rotacion(filtrado))
    texto_guia(frase_ingreso(filtrado))

# Fila 2: horas extra 
f2a, f2b = st.columns(2)
with f2a:
    mostrar(grafico_tasa_horas_extra(filtrado))
    texto_guia(frase_horas_extra(filtrado))
with f2b:
    mostrar(grafico_experiencia_ingreso(filtrado))
    texto_guia(frase_experiencia(filtrado))

# Fila 3: violín por grupo de edad
mostrar(grafico_violin_edad(filtrado))
texto_guia(frase_edad(filtrado))

# 8. Validación estadística

st.header("3. Validación estadística")
st.write(
    "Para lograr estar seguros de que lo que estamos viendo en los gráficos no es pura casualidad, "
    "se realiza dos comprobaciones con los 1.470 empleados los cuales no dependen de los filtros."
)

ing_fue = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"]
ing_quedo = df.loc[df["Attrition"] == "No", "MonthlyIncome"]
t_stat, p_t = stats.ttest_ind(ing_fue, ing_quedo, equal_var=False)

cont = pd.crosstab(df["OverTime"], df["Attrition"])
chi2, p_chi, gl, _ = stats.chi2_contingency(cont)
tasa_ot_si = df.loc[df["OverTime"] == "Yes", "Rotacion_pct"].mean()
tasa_ot_no = df.loc[df["OverTime"] == "No", "Rotacion_pct"].mean()

v1, v2 = st.columns(2)
with v1:
    st.subheader("Ingreso y salida de la empresa")
    m1, m2 = st.columns(2)
    m1.metric("Ingreso promedio de quienes se fueron", f"{ing_fue.mean():,.0f}")
    m2.metric("Ingreso promedio de quienes se quedaron", f"{ing_quedo.mean():,.0f}")
    if p_t < 0.05:
        st.write(
            f"Quienes se fueron ganaban en promedio unos {ing_quedo.mean() - ing_fue.mean():,.0f} menos al mes, "
            "lo cual es una diferencia grande para decir que es pura casualidad."
        )
    else:
        st.info("La diferencia de ingreso entre quienes se fueron y quienes se quedaron podría ser casualidad.")
with v2:
    st.subheader("Horas extras y salida de la empresa")
    m3, m4 = st.columns(2)
    m3.metric("Se fue, con horas extra", f"{tasa_ot_si:.1f}%")
    m4.metric("Se fue, sin horas extra", f"{tasa_ot_no:.1f}%")
    if p_chi < 0.05:
        st.write(
            "Las salidas son claramente más frecuentes entre quienes trabajan horas extra, "
            "lo cual tampoco parece una casualidad."
        )
    else:
        st.info("La diferencia entre quienes hacen y no hacen horas extra podría ser casualidad.")

with st.expander("Ver detalle técnico"):
    st.write(
        f"- Comparación de ingresos en t de Welch: t = {t_stat:.2f}, "
        f"p {'< 0.001' if p_t < 0.001 else f'= {p_t:.3f}'}."
    )
    st.write(
        f"- Horas extra y salida en chi-cuadrado: chi² = {chi2:.2f}, {gl} grado de libertad, "
        f"p {'< 0.001' if p_chi < 0.001 else f'= {p_chi:.3f}'}."
    )
    st.write("Se utilizo un nivel de significancia del 0.05.")


# 9. Hallazgos

st.header("4. Hallazgos o lo que le diría al gerente")

total = len(df)
tasa_global = df["Rotacion_pct"].mean()
tasa_joven = df.loc[df["GrupoEdad"] == "18-29", "Rotacion_pct"].mean()
tasa_40 = df.loc[df["GrupoEdad"] == "40-49", "Rotacion_pct"].mean()
tasa_ventas_ot = df.loc[(df["Departamento"] == "Ventas") & (df["OverTime"] == "Yes"), "Rotacion_pct"].mean()

st.subheader("¿Qué analicé?")
st.write(
    f"En base a la información de los {total:,} empleados de la empresa, "
    "de cada persona o empleado sabemos su edad, cargo, departamento, ingreso mensual, años de experiencia, "
    "si trabaja horas extra y si dejó la empresa o sigue en ella. "
    "Por ende, la pregunta a analizar es ¿En qué se diferencian las personas que se van de las que se quedan?"
)

st.subheader("¿Qué encontré?")
st.markdown(
    f"- Que de cada 100 empleados, unos {tasa_global:.0f} dejaron la empresa.\n"
    f"- Que quienes se fueron ganaban en promedio {ing_fue.mean():,.0f} al mes, frente a "
    f"{ing_quedo.mean():,.0f} de los que se quedaron.\n"
    f"- Que entre quienes trabajan horas extra se fue el {tasa_ot_si:.0f} % y entre quienes no el {tasa_ot_no:.0f} %, "
    "donde esto se repite en los tres departamentos.\n"
    f"- Que los empleados más jóvenes los cuales son de 18 a 29 años se van más con un {tasa_joven:.0f} % y "
    f"frente a un {tasa_40:.0f} % entre los de 40 a 49 años."
)
g1, g2 = st.columns(2)
with g1:
    mostrar(grafico_ingreso_rotacion(df))
with g2:
    mostrar(grafico_tasa_horas_extra(df))

st.subheader("¿Qué significa?")
st.write(
    "Esto quiere decir que las salidas se concentran en personas jóvenes con ingresos bajos y que trabajan horas extra. "
    "Lo cual es una señal de alerta pero con causas no comprobadas donde los ingresos bajos suelen ir de la mano con cargos "
    "de entrada y poca experiencia, así que no se puede afirmar que subir el sueldo por sí solo no evita una salida, "
    "Y que las horas extra podrían indicar sobrecarga de trabajo, pero con los datos obtenidos solo se sabe que ambas cosas aparecen estar juntas."
)

st.subheader("¿Qué se recomendaría?")
st.markdown(
    f"1. Revisar que la carga de horas extra, por ejemplo Ventas donde se va el **{tasa_ventas_ot:.0f} %** "
    "de quienes trabajan.\n"
    "2. Preguntarle a los que se van el por que para entender el motivo real antes de invertir dinero.\n"
    "3. Probar los cambios en un grupo pequeño y medir si la salida de personal baja ya que estos datos no prueban causas."
)
