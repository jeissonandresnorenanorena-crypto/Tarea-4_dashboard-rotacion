import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Rotación de personal", layout="wide")
sns.set_theme(style="whitegrid")

ARCHIVO = "WA_Fn-UseC_-HR-Employee-Attrition.csv"
COLORES = {"Se quedó": "#2F6690", "Se fue": "#D1495B"}
GRUPOS = ["18-29", "30-39", "40-49", "50 o más"]
AREAS = {"Sales": "Ventas", "Research & Development": "Investigación y desarrollo",
         "Human Resources": "Recursos humanos"}
CARGOS = {"Sales Executive": "Ejecutivo de ventas", "Research Scientist": "Científico investigador",
          "Laboratory Technician": "Técnico de laboratorio", "Manufacturing Director": "Director de manufactura",
          "Healthcare Representative": "Representante de salud", "Manager": "Gerente",
          "Sales Representative": "Representante de ventas", "Research Director": "Director de investigación",
          "Human Resources": "Recursos humanos"}


@st.cache_data
def cargar():
    df = pd.read_csv(ARCHIVO)
    df["Department"] = df["Department"].map(AREAS)
    df["JobRole"] = df["JobRole"].map(CARGOS)
    df["Situación"] = df["Attrition"].map({"No": "Se quedó", "Yes": "Se fue"})
    df["Edad"] = pd.cut(df["Age"], [17, 30, 40, 50, 100], labels=GRUPOS, right=False)
    return df


def mostrar(fig):
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def grafico_proporcion(d):
    conteo = d["Situación"].value_counts()
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.pie(conteo, labels=conteo.index, autopct="%1.1f%%", startangle=90,
           colors=[COLORES[k] for k in conteo.index])
    ax.set_title("¿Cuántas personas se fueron?")
    mostrar(fig)


def grafico_salario(d):
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(data=d, x="Department", y="MonthlyIncome", hue="Situación",
                palette=COLORES, errorbar=None, ax=ax)
    for c in ax.containers:
        ax.bar_label(c, fmt="%.0f", fontsize=8)
    ax.set(title="Salario mensual promedio por área", xlabel="Área", ylabel="USD al mes")
    sns.move_legend(ax, "upper left", bbox_to_anchor=(1, 1), title="Situación")
    mostrar(fig)


df = cargar()

st.title("¿Quiénes se van de la empresa?")
st.write("Análisis de rotación de personal con el conjunto de datos IBM HR Analytics "
         "(1.470 empleados ficticios creados por IBM).")

with st.sidebar:
    st.header("Filtros")
    areas = sorted(df["Department"].unique())
    sel = st.multiselect("Área", areas, default=areas)
    minimo, maximo = int(df["Age"].min()), int(df["Age"].max())
    edad = st.slider("Edad", minimo, maximo, (minimo, maximo))

f = df[df["Department"].isin(sel) & df["Age"].between(*edad)]
if f.empty:
    st.warning("No hay empleados con esos filtros. Elige al menos un área o amplía la edad.")
    st.stop()

t1, t2, t3, t4 = st.tabs(["Exploración de datos", "Visualizaciones",
                          "Validación estadística", "Hallazgos"])

with t1:
    c = st.columns(4)
    c[0].metric("Empleados", f"{len(f):,}")
    c[1].metric("Se fueron", f"{(f['Attrition'] == 'Yes').mean():.1%}")
    c[2].metric("Salario promedio (USD)", f"{f['MonthlyIncome'].mean():,.0f}")
    c[3].metric("Desviación estándar (USD)", f"{f['MonthlyIncome'].std():,.0f}" if len(f) > 1 else "-",
                help="Qué tanto se alejan los salarios del promedio.")
    st.dataframe(f[["Age", "Department", "JobRole", "MonthlyIncome", "TotalWorkingYears",
                    "YearsAtCompany", "DistanceFromHome", "Situación"]].rename(columns={
        "Age": "Edad", "Department": "Área", "JobRole": "Cargo",
        "MonthlyIncome": "Salario mensual", "TotalWorkingYears": "Años de experiencia",
        "YearsAtCompany": "Años en la empresa", "DistanceFromHome": "Distancia a casa"}),
        hide_index=True)

with t2:
    a, b = st.columns(2)
    with a:
        fig, ax = plt.subplots(figsize=(6, 4))
        conteo = f["JobRole"].value_counts()
        sns.barplot(x=conteo.values, y=conteo.index, color=COLORES["Se quedó"], ax=ax)
        ax.set(title="Empleados por cargo", xlabel="Personas", ylabel="")
        mostrar(fig)
    with b:
        grafico_proporcion(f)
    fig, ax = plt.subplots(figsize=(9, 4))
    sns.violinplot(data=f, x="Edad", y="MonthlyIncome", order=GRUPOS,
                   color="#8FB8DE", cut=0, inner="quart", ax=ax)
    ax.set(title="Cómo se reparten los salarios según la edad",
           xlabel="Grupo de edad", ylabel="USD al mes")
    mostrar(fig)
    st.caption("Donde la figura es más ancha hay más personas con ese salario.")
    grafico_salario(f)

with t3:
    se_fue = f.loc[f["Attrition"] == "Yes", "MonthlyIncome"]
    quedo = f.loc[f["Attrition"] == "No", "MonthlyIncome"]
    st.subheader("¿La diferencia de salario puede ser simple casualidad?")
    if len(se_fue) < 2 or len(quedo) < 2:
        st.info("Con estos filtros no hay suficientes personas en ambos grupos para comparar.")
    else:
        x, y = st.columns(2)
        x.metric("Salario promedio de quienes se quedaron", f"USD {quedo.mean():,.0f}")
        y.metric("Salario promedio de quienes se fueron", f"USD {se_fue.mean():,.0f}")
        p = stats.ttest_ind(quedo, se_fue, equal_var=False).pvalue
        if p < 0.05:
            st.success("Es muy poco probable que una diferencia así aparezca por casualidad.")
        else:
            st.info("Con estos filtros no podemos descartar que la diferencia sea casualidad.")
    st.write("Con todos los empleados, quienes se fueron ganaban en promedio unos "
             "USD 2.046 menos al mes. Esto muestra que el salario y la salida están "
             "relacionados, pero no demuestra que el salario sea la causa.")

with t4:
    st.header("¿Qué analicé?")
    st.write("La información de 1.470 empleados: edad, área, cargo, salario, experiencia, "
             "distancia a casa y si dejaron o no la empresa.")
    st.header("¿Qué encontré?")
    st.markdown("""
- Cerca de 16 de cada 100 empleados se fueron.
- Quienes se fueron ganaban en promedio menos: USD 4.787 frente a USD 6.833.
- Eran más jóvenes (34 años frente a 38) y llevaban menos tiempo en la empresa.
- Vivían algo más lejos del trabajo.
- Las personas con más años de experiencia suelen ganar más.
""")
    a, b = st.columns(2)
    with a:
        grafico_proporcion(df)
    with b:
        grafico_salario(df)
    st.caption("Estos dos gráficos muestran a todos los empleados, sin filtros.")
    st.header("¿Qué significa?")
    st.markdown("""
- La salida de personal tiene costos de selección y capacitación, así que conviene vigilarla.
- El salario puede estar influyendo, sobre todo en los cargos de entrada, aunque hay que confirmarlo.
- Los primeros años en la empresa son un momento delicado para conservar a las personas.
- La distancia puede sumar desgaste a algunos empleados.
- La experiencia va de la mano con el salario, pero por sí sola no garantiza un aumento.
""")
    st.header("¿Qué se recomendaría?")
    st.markdown("""
1. Revisar los salarios de entrada y compararlos con los del mercado.
2. Acompañar a quienes están en sus primeros años, con un plan de crecimiento claro.
3. Evaluar horarios flexibles o trabajo remoto para quienes viven lejos.
4. Preguntar a quienes se retiran por qué lo hacen, antes de tomar decisiones grandes.
""")
    st.caption("Los datos son ficticios y corresponden a un solo momento: sirven para "
               "orientar preguntas, no para probar causas.")
