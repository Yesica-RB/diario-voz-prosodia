"""Tu diario de voz · punto de entrada de la app.

Ejecutar desde la raíz del proyecto:
    streamlit run src/app.py

Este archivo solo decide QUÉ pantalla se muestra. Cada pantalla está en
pantallas.py y la lógica de la sesión en sesion.py.
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src import almacenamiento, estilo, pantallas  # noqa: E402

st.set_page_config(page_title="Tu diario de voz", page_icon="🎙", layout="centered")
estilo.aplicar()

PANTALLAS = {
    "bienvenida": pantallas.bienvenida,
    "sin_consentimiento": pantallas.sin_consentimiento,
    "inicio": pantallas.inicio,
    "pregunta": pantallas.pregunta,
    "nota": pantallas.nota,
    "resultado": pantallas.resultado,
    "seguimiento": pantallas.seguimiento,
    "solo_texto": pantallas.solo_texto,
    "historial": pantallas.historial,
    "ajustes": pantallas.ajustes,
}

if "pantalla" not in st.session_state:
    st.session_state.pantalla = "inicio" if almacenamiento.hay_consentimiento() else "bienvenida"

# Sin consentimiento solo se puede ver la bienvenida
if not almacenamiento.hay_consentimiento() and st.session_state.pantalla not in (
    "bienvenida", "sin_consentimiento"
):
    st.session_state.pantalla = "bienvenida"

PANTALLAS[st.session_state.pantalla]()
