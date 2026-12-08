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
    c[0].metric("Empleados", f"{len(f):,}", help="Personas que cumplen con los filtros elegidos.")
    c[1].metric("Se fueron", f"{(f['Attrition'] == 'Yes').mean():.1%}",
                help="Porcentaje de empleados que dejaron la empresa.")
    c[2].metric("Salario promedio (USD)", f"{f['MonthlyIncome'].mean():,.0f}",
                help="Salario mensual promedio de los empleados filtrados.")
    c[3].metric("Desviación estándar (USD)", f"{f['MonthlyIncome'].std():,.0f}" if len(f) > 1 else "-",
                help="Qué tanto se alejan los salarios del promedio.")
    st.dataframe(f[["Age", "Department", "JobRole", "MonthlyIncome", "TotalWorkingYears",
                    "YearsAtCompany", "DistanceFromHome", "Situación"]].rename(columns={
        "Age": "Edad", "Department": "Área", "JobRole": "Cargo",
        "MonthlyIncome": "Salario mensual", "TotalWorkingYears": "Años de experiencia",
        "YearsAtCompany": "Años en la empresa", "DistanceFromHome": "Distancia a casa"}),
        hide_index=True)
    st.download_button("Descargar estos datos (CSV)", f.to_csv(index=False).encode("utf-8"),
                       "empleados_filtrados.csv", "text/csv")
    st.subheader("Resumen por área")
    resumen = f.groupby("Department").agg(
        Empleados=("Age", "size"),
        Se_fueron=("Attrition", lambda s: (s == "Yes").mean()),
        Salario_promedio=("MonthlyIncome", "mean")).reset_index()
    resumen["Se_fueron"] = (resumen["Se_fueron"] * 100).round(1).astype(str) + " %"
    resumen["Salario_promedio"] = resumen["Salario_promedio"].round(0).astype(int)
    st.dataframe(resumen.rename(columns={"Department": "Área", "Se_fueron": "Se fueron",
                                         "Salario_promedio": "Salario promedio (USD)"}),
                 hide_index=True)

with t2:
    a, b = st.columns(2)
    with a:
        fig, ax = plt.subplots(figsize=(6, 4))
        conteo = f["JobRole"].value_counts()
        sns.barplot(x=conteo.values, y=conteo.index, color=COLORES["Se quedó"], ax=ax)
        ax.set(title="Empleados por cargo", xlabel="Personas", ylabel="")
        mostrar(fig)
        st.caption("Las barras más largas son los cargos con más personas.")
    with b:
        grafico_proporcion(f)
        st.caption("Muestra qué parte de los empleados filtrados se fue de la empresa.")
    fig, ax = plt.subplots(figsize=(9, 4))
    sns.violinplot(data=f, x="Edad", y="MonthlyIncome", order=GRUPOS,
                   color="#8FB8DE", cut=0, inner="quart", ax=ax)
    ax.set(title="Cómo se reparten los salarios según la edad",
           xlabel="Grupo de edad", ylabel="USD al mes")
    mostrar(fig)
    st.caption("Donde la figura es más ancha hay más personas con ese salario.")
    grafico_salario(f)
    st.caption("Compara el salario promedio de quienes se quedaron y de quienes se fueron, en cada área.")
    fig, ax = plt.subplots(figsize=(9, 4))
    sns.scatterplot(data=f, x="TotalWorkingYears", y="MonthlyIncome", hue="Situación",
                    palette=COLORES, alpha=0.6, ax=ax)
    ax.set(title="Experiencia y salario", xlabel="Años de experiencia", ylabel="USD al mes")
    sns.move_legend(ax, "upper left", bbox_to_anchor=(1, 1), title="Situación")
    mostrar(fig)
    st.caption("Cada punto es una persona. Si los puntos suben hacia la derecha, "
               "más experiencia suele ir con mayor salario.")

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
        with st.expander("Detalle técnico (para quien lo necesite)"):
            st.write(f"Prueba t de Welch para dos grupos independientes. "
                     f"Valor p = {p:.4g}. Si es menor que 0,05 se considera que la "
                     f"diferencia no se debe al azar. Quedaron: {len(quedo)} personas; "
                     f"se fueron: {len(se_fue)}.")
    st.write("Con todos los empleados, quienes se fueron ganaban en promedio unos "
             "USD 2.046 menos al mes. Esto muestra que el salario y la salida están "
             "relacionados, pero no demuestra que el salario sea la causa.")

with t4:
    st.header("¿Qué analicé?")
    st.write("La información de 1.470 empleados: edad, área, cargo, salario, experiencia, "
             "distancia a casa y si dejaron o no la empresa.")
    st.header("¿Qué encontramos?")
    st.write("En nuestra empresa, las personas con más años de experiencia laboral suelen "
             "ganar salarios más altos. La relación es fuerte: en la escala que usamos para "
             "medirla, que va de 0 a 1, obtuvimos 0,77. Cuanto más cerca de 1, más claramente "
             "suben juntas las dos cosas.")
    st.markdown("""
- Cerca de 16 de cada 100 empleados se fueron.
- Quienes se fueron ganaban en promedio menos: USD 4.787 frente a USD 6.833.
- Eran más jóvenes (34 años frente a 38) y llevaban menos tiempo en la empresa.
""")
    a, b = st.columns(2)
    with a:
        grafico_proporcion(df)
    with b:
        grafico_salario(df)
    st.caption("Estos dos gráficos muestran a todos los empleados, sin filtros.")
    st.header("¿Cómo se ve en la práctica?")
    st.write("Si ordenáramos a los empleados por años de experiencia, la mayoría de los que "
             "están al final de la fila (los más experimentados) también estarían entre los "
             "mejor pagados. Hay excepciones, pero la tendencia es clara.")
    st.header("¿Qué significa para la empresa?")
    st.markdown("""
- Hoy el salario se parece mucho a la trayectoria de cada persona. Eso indica que la experiencia se está reconociendo.
- Esta relación no prueba que un año más de experiencia produzca un aumento automático. Pueden influir el cargo, el área o la antigüedad en la empresa.
- La salida de personal tiene costos de selección y capacitación, así que conviene vigilarla.
- Los primeros años en la empresa son un momento delicado para conservar a las personas.
""")
    st.header("¿Qué se recomienda?")
    st.markdown("""
1. Revisar los casos que se alejan de la tendencia: personas con mucha experiencia y salario bajo, o con poca experiencia y salario alto.
2. Usar este dato como punto de partida para revisar la política de aumentos, sin tomarlo como conclusión final.
3. Revisar los salarios de entrada y compararlos con los del mercado.
4. Acompañar a quienes están en sus primeros años, con un plan de crecimiento claro.
5. Evaluar horarios flexibles o trabajo remoto para quienes viven lejos.
""")
    st.caption("Los datos son ficticios y corresponden a un solo momento: sirven para "
               "orientar preguntas, no para probar causas.")
