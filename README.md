# 🌎 Análisis Exploratorio de la Calidad del Aire en Colombia

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://TU-ENLACE-AQUI.streamlit.app)

## 📋 Descripción del Proyecto

Este proyecto presenta un Análisis Exploratorio de Datos (EDA) interactivo sobre la calidad del aire en Colombia, desarrollado como aplicación web mediante **Python** y **Streamlit**. El dashboard permite a usuarios técnicos y tomadores de decisiones explorar las concentraciones promedio anuales de material particulado y gases contaminantes en distintos departamentos del país, comparándolas directamente frente a los límites máximos permisibles establecidos por la normativa ambiental colombiana (**Resolución 2254 de 2017**).

Para el análisis se utilizó el conjunto de datos de estaciones de monitoreo atmosférico en Colombia (`dataset.csv`, proveniente de los registros consolidados del Sistema de Información sobre Calidad del Aire — **SISAIRE / IDEAM**). Este dataset contiene mediciones históricas discriminadas por departamento, año de monitoreo, tipo de contaminante (`PM10`, `PM2.5`, entre otros) y tipología de estación (tráfico, fondo, industrial).

El propósito de este estudio es identificar brechas territoriales en la calidad del aire, evaluar tendencias históricas de reducción o incremento de emisiones y comprobar estadísticamente mediante una **prueba Chi-cuadrado de independencia** si el tipo de contaminante predominante guarda relación con el entorno donde se ubica la estación de monitoreo.

---

## 🔗 Enlace al Dashboard en Vivo

👉 **Explora la aplicación interactiva aquí:** [Ver Dashboard en Streamlit Community Cloud](https://TU-ENLACE-AQUI.streamlit.app)

---

## 📸 Captura de Pantalla del Dashboard

<img width="1352" height="635" alt="Dashboard" src="https://github.com/user-attachments/assets/cc76df5a-3090-43fd-b95e-0620a0e91a4c" />


---

## 🔍 Hallazgos Principales del EDA

* **Concentraciones críticas por departamento:** En el promedio histórico nacional, **Arauca** registra los valores más elevados tanto para **PM10** como para **PM2.5**, seguido en material particulado grueso (PM10) por *Norte de Santander, Cauca, Valle del Cauca y Bogotá, D.C.*, y en material particulado fino (PM2.5) por *Casanare, Chocó, Norte de Santander y Antioquia*.
* **Evolución temporal (2011–presente):** Los picos más altos de concentración atmosférica se concentraron entre los años **2011 y 2016**, evidenciando una tendencia descendente progresiva en los promedios anuales registrados en los años posteriores.
* **Relación entre contaminante y tipo de estación:** Mediante la prueba estadística **Chi-cuadrado** ($\chi^2 = 6.3392$, $p = 0.01181$, $gl = 1$ sobre 9,415 registros válidos), se rechaza la hipótesis nula ($\alpha = 0.05$), demostrando una asociación estadísticamente significativa entre el tipo de contaminante registrado y la categoría de la estación de monitoreo.
* **Priorización de gestión ambiental:** Los resultados evidencian la necesidad de focalizar estrategias de mitigación y vigilancia continua en territorios con excedencias recurrentes frente a los umbrales anuales de la Resolución 2254 de 2017 (50 µg/m³ para PM10 y 25 µg/m³ para PM2.5).

---

## ⚙️ Instalación y Ejecución Local

Si deseas ejecutar este proyecto en tu computador local, sigue estos pasos:

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/TU-USUARIO/TU-REPOSITORIO.git](https://calidadairecolombia-su2h4srx9va9xirpvp5fuz.streamlit.app/

## Estudiante: Edisson Rolando Ruiz García

Curso: Programación para el análisis de datos

Universidad Nacional Abierta y a Distancia

Fecha: Diciembre de 2026
