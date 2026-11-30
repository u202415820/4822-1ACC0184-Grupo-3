# Red TB: punto de entrada de la app. Ejecutar con:  streamlit run app.py
# Cada pestaña está en su propio archivo dentro de pestanas/.

import streamlit as st

st.set_page_config(page_title="Red TB", layout="wide", initial_sidebar_state="collapsed")

import algoritmos as a
import datos as d
import fuentes as f
import interfaz as ui
import textos as t
from pestanas import componentes, explorar, rutas, tratamiento

ui.aplicar_estilo()

# ---------------------------------------------------------------- Barra superior
ui.html("<div class='barra'><div><b>Red TB</b> &nbsp; <span>Explorador de la red de proteínas de "
        "<i>M. tuberculosis</i> H37Rv</span></div><span>STRING v12.5 · Grupo 3 · Complejidad Algorítmica</span></div>")

ui.html("<div style='height:10px'></div>")
col_cifras, col_umbral = st.columns([5, 1], vertical_alignment="center")
umbral = col_umbral.selectbox("Umbral de confianza", [700, 900, 400], label_visibility="collapsed",
                              format_func=lambda u: f"Umbral {u}" + (" (proyecto)" if u == 700 else ""))
red = d.cargar_red(umbral)
d.activar(red)
grafo = red["grafo"]
col_cifras.markdown(
  f"<div class='cifras'>"
  f"<span title='Proteínas con al menos una interacción de puntaje ≥ {umbral}'><b>{ui.miles(len(grafo))}</b> proteínas</span>"
  f"<span title='Interacciones con puntaje ≥ {umbral}'><b>{ui.miles(a.contar_aristas(grafo))}</b> interacciones</span>"
  f"<span title='Grupos de proteínas conectadas entre sí y sin interacciones con el resto. "
  f"Detalle en la pestaña Componentes'><b>{red['componentes']}</b> componentes conexas</span>"
  f"<span title='Interacciones del árbol de expansión mínima (Kruskal)'><b>{ui.miles(len(red['arbol']))}</b> interacciones en el MST</span>"
  f"</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------- Pestañas
tab_explorar, tab_rutas, tab_tratamiento, tab_componentes = st.tabs(["Explorar", "Rutas", "Tratamiento", "Componentes"])
with tab_explorar:
  explorar.mostrar(red, umbral)
with tab_rutas:
  rutas.mostrar(red, umbral)
with tab_tratamiento:
  tratamiento.mostrar(red, umbral)
with tab_componentes:
  componentes.mostrar(red, umbral)

# ---------------------------------------------------------------- Guía de lectura
ui.html(f"<div class='nota' style='margin:14px 0 2px'>{t.LINEA_GLOSARIO}</div>")
with st.expander("Cómo leer esta red: qué es cada círculo, línea y número"):
  st.markdown(t.COMO_LEER)

ui.html(f"<div class='aviso'>{f.AVISO}</div>")
