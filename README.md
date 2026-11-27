# Rotación de personal en IBM: ¿por qué se van los empleados?



## Descripción del proyecto

Este proyecto es parte de mi tarea 4 del curso Programación para el análisis de datos (UNAD, código 203008069), donde se debe convier el análisis exploratorio (EDA) realizado en la tarea 3 en un dashboard interactivo hecho con Streamlit y publicado en internet, pensado para personas que toman decisiones y no son especialistas en datos.

Esta análisis usa el dataset IBM HR Analytics Employee Attrition \& Performance (Kaggle), el cual cuenta con 1.470 empleados y 35 variables como edad, cargo, departamento, ingreso mensual, horas extra, años de experiencia, entre otras y la variable que indica si el empleado dejó la empresa.

El dashboard permite filtrar por departamento, horas extra, ingreso y edad; explorar los datos y ver gráficos que se actualizan con los filtros.



## Dashboard publicado

https://tarea4darwinleguizamo-4d82ejabyjq487fdeeqrxy.streamlit.app/



## Captura de pantalla

https://pngup.com/EIJv/Captura de pantalla 2026-11-27 162808.png



## Hallazgos principales

1. Cerca del 16 % de los empleados dejó la empresa.
2. Quienes se fueron ganaban en promedio menos de 4.787 que quienes se quedaron con 6.833.
3. Entre quienes trabajan horas extras se fue el 30,5%, frente al 10,4% de quienes no las trabajan.
4. Los empleados de 18 a 29 años tienen la mayor proporción de salidas con un 28% y los cargos directivos casi no rotan.



## Instrucciones de instalación y ejecución local

1. Instalar Python 3.10 o superior desde https://www.python.org/downloads/.
2. Descarga el repositorio: https://github.com/DarwinLeguizamo/Tarea4DarwinLeguizamo/blob/main/dataset.csv.
3. Abre una terminal dentro de la carpeta del proyecto
4. Instala las librerías: `pip install -r requirements.txt`
5. Ejecuta la app: `streamlit run app.py`
6. Abre http://localhost:8501 en tu navegador



**Darwin Camilo Leguizamo Suarez,** Curso: Programación para el análisis de datos (203008069), Universidad Nacional Abierta y a Distancia (UNAD), diciembre de 2026

