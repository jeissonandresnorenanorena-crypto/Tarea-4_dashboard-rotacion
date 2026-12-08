# ¿Quiénes se van de la empresa? Dashboard de rotación de personal

Este proyecto presenta, para un público no técnico, el análisis exploratorio sobre la rotación de personal: quiénes dejan la empresa y qué características se relacionan con esa salida.

Usa el conjunto de datos IBM HR Analytics Employee Attrition & Performance (Kaggle), con 1.470 empleados ficticios y 35 variables. Se eligió porque la rotación genera costos reales de selección y capacitación.

**Dashboard publicado:** https://rotacion-personal.streamlit.app

![Captura del dashboard](Captura.PNG)

## Hallazgos principales
- El 16,1 % de los empleados dejó la empresa.
- Quienes se fueron ganaban en promedio USD 4.787 frente a USD 6.833.
- Eran más jóvenes y tenían menos antigüedad.
- La experiencia total se asocia con el salario (r = 0,77), sin demostrar causa.

## Ejecución local
1. `git clone https://github.com/jeissonandresnorenanorena-crypto/Tarea-4_dashboard-rotacion.git`
2. `cd Tarea-4_dashboard-rotacion`
3. `pip install -r requirements.txt`
4. `streamlit run app.py`

Jeisson Andres Noreña Noreña. Programación para el análisis de datos (203008069), UNAD. Diciembre de 2026.
