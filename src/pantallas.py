"""Las pantallas de la app (P1-P9 de los wireframes).

Cada función dibuja una pantalla. Para cambiar de pantalla se usa ir_a(),
que guarda el destino en st.session_state y vuelve a dibujar la app.
"""

import re
from collections import Counter
from datetime import datetime

import pandas as pd
import streamlit as st

from src import almacenamiento, baseline, config, sesion

estado = st.session_state

PALABRAS_VACIAS = set(
    "que de la el en y a los las se del un una por con no me mi he lo es al le para "
    "pero muy más mas como hoy ha sido estoy esta este esto eso todo todos bien bueno "
    "pues nada sus su ya también tambien porque cuando donde mucho poco hemos han".split()
)


def ir_a(pantalla: str, **datos) -> None:
    estado.update(pantalla=pantalla, **datos)
    st.rerun()


def nueva_sesion() -> None:
    """Deja el estado listo para grabar una sesión desde cero."""
    estado.update(paso=0, intentos=0, textos=[], prosodias=[], aviso=None,
                  nota_libre=None, resultado=None, cancelando=False)


def cabecera(con_inicio: bool = True) -> None:
    """Barra superior con el nombre de la app y el botón de volver a Inicio."""
    izq, der = st.columns([5, 1])
    izq.caption("🎙 Tu diario de voz")
    if con_inicio and der.button("🏠 Inicio", key="ir_inicio"):
        ir_a("inicio")


# ---------- P1 · Bienvenida y consentimiento ----------

def bienvenida() -> None:
    st.title("Tu diario de voz")
    st.markdown(
        "Cuéntale tu día en voz alta. La app compara **tu voz de hoy con tu propia media** "
        "y te muestra los cambios en tu ritmo, tu tono y tus pausas.\n\n"
        "**No diagnostica emociones**: la voz cambia por muchos motivos y la "
        "interpretación es siempre tuya.\n\n"
        "Tu audio se procesa **solo en este dispositivo**. No se guarda la grabación: "
        "solo el texto y las medidas, y puedes exportarlos o borrarlos cuando quieras."
    )
    st.caption("Al pulsar Aceptar confirmas que has leído esta información. "
               "El navegador te pedirá permiso para usar el micrófono.")
    c1, c2 = st.columns(2)
    if c1.button("No acepto", use_container_width=True):
        ir_a("sin_consentimiento")
    if c2.button("Aceptar", type="primary", use_container_width=True):
        almacenamiento.dar_consentimiento()
        ir_a("inicio")


def sin_consentimiento() -> None:
    st.title("Tu diario de voz")
    st.info("Sin tu consentimiento no se graba ni se guarda nada. Puedes cerrar esta pestaña.")
    if st.button("He cambiado de opinión"):
        ir_a("bienvenida")


# ---------- P2 · Inicio ----------

def inicio() -> None:
    cabecera(con_inicio=False)
    st.title("Hola, ¿qué tal tu día?")
    if estado.get("mensaje"):
        st.success(estado.pop("mensaje"))

    if st.button("🎙  Grabar hoy", type="primary", use_container_width=True):
        nueva_sesion()
        ir_a("pregunta")

    n = almacenamiento.num_sesiones_baseline()
    if n < config.N_CALIBRACION:
        st.markdown(f"Calibrando: **{n} de {config.N_CALIBRACION}** sesiones")
        st.progress(n / config.N_CALIBRACION)
    else:
        st.markdown(f"Tu perfil está listo · {n} sesiones")

    sesiones = almacenamiento.todas()
    if sesiones:
        st.caption(f"Última sesión: {_fecha_amable(sesiones[-1]['fecha'])}")

    st.divider()
    c1, c2 = st.columns(2)
    if c1.button("📈 Historial", use_container_width=True):
        ir_a("historial")
    if c2.button("⚙️ Ajustes", use_container_width=True):
        ir_a("ajustes")


# ---------- P3 · Pregunta ancla (y P4 · Procesando, P9a · Error) ----------

def pregunta() -> None:
    cabecera()
    paso = estado.paso
    st.caption(f"Pregunta {paso + 1} de {len(config.PREGUNTAS_ANCLA)}")
    st.header(config.PREGUNTAS_ANCLA[paso])

    if estado.aviso:  # P9a · el audio anterior no era fiable
        st.warning(
            f"⚠️ **El audio no se ha oído bien.** Intento {estado.intentos} de "
            f"{config.MAX_INTENTOS}.\n\n" + "\n\n".join(estado.aviso)
        )

    # La clave cambia con cada intento: así aparece una grabadora vacía
    audio = st.audio_input("Pulsa el micro para grabar y otra vez para parar",
                           key=f"audio_{paso}_{estado.intentos}")
    st.caption("Si el navegador no te deja grabar, revisa el permiso del micrófono.")

    if audio is not None:
        with st.spinner("Transcribiendo y analizando tu voz… (todo en tu dispositivo)"):
            r = sesion.procesar_audio(audio.getvalue())
        _tras_respuesta_ancla(r)

    _cancelar()


def _tras_respuesta_ancla(r: sesion.Respuesta) -> None:
    if r.validacion.valida:
        estado.textos.append(r.texto)
        estado.prosodias.append(r.prosodia)
        estado.update(intentos=0, aviso=None)
        if estado.paso + 1 < len(config.PREGUNTAS_ANCLA):
            ir_a("pregunta", paso=estado.paso + 1)
        ir_a("nota")

    estado.intentos += 1
    if estado.intentos < config.MAX_INTENTOS:
        ir_a("pregunta", aviso=r.validacion.motivos)
    # Intentos agotados → P9b: se guarda solo el texto y la sesión termina
    guardado = sesion.guardar_solo_texto(estado.textos + [r.texto])
    ir_a("solo_texto", guardado=guardado)


def _cancelar() -> None:
    st.divider()
    if not estado.get("cancelando"):
        if st.button("Cancelar sesión"):
            estado.cancelando = True
            st.rerun()
        return
    st.write("¿Qué hago con lo que llevas grabado?")
    c1, c2 = st.columns(2)
    if c1.button("Guardar como borrador", use_container_width=True,
                 help="Se guarda el texto, pero no cuenta para tu media"):
        sesion.guardar_solo_texto(estado.textos)
        ir_a("inicio", mensaje="Borrador guardado. No cuenta para tu media.")
    if c2.button("Descartar", use_container_width=True):
        ir_a("inicio", mensaje="Sesión descartada. No se ha guardado nada.")


# ---------- P3 (variante) · Nota libre ----------

def nota() -> None:
    cabecera()
    st.header("¿Quieres añadir algo más?")
    st.caption("Es opcional. Solo se guarda el texto: no se usa para comparar tu voz.")
    audio = st.audio_input("Pulsa el micro para grabar", key="audio_nota")
    if audio is not None:
        with st.spinner("Transcribiendo…"):
            r = sesion.procesar_audio(audio.getvalue(), con_prosodia=False)
        _cerrar(r.texto or None)
    if st.button("Saltar"):
        _cerrar(None)


def _cerrar(nota_libre: str | None) -> None:
    with st.spinner("Comparando con tu media…"):
        resultado = sesion.cerrar_sesion(estado.textos, estado.prosodias, nota_libre)
    ir_a("resultado", resultado=resultado)


# ---------- P5 · Calibración / P6 · Comparación ----------

def resultado() -> None:
    cabecera()
    r = estado.resultado
    p = r["prosodia"]

    if r["modo"] == "calibracion":
        st.header(f"Sesión {r['num_sesion']} de {config.N_CALIBRACION} guardada")
        c1, c2, c3 = st.columns(3)
        c1.metric("Ritmo (pal/s)", f"{p['ritmo_palabras_s']:.2f}")
        c2.metric("Tono (Hz)", f"{p['tono_medio_hz']:.0f}")
        c3.metric("Pausas (s)", f"{p['pausa_media_s']:.2f}")
        st.caption(f"A partir de la sesión {config.N_CALIBRACION + 1} "
                   "podré compararte contigo misma.")
    else:
        st.header("Hoy frente a tu media")
        cols = st.columns(len(r["comparaciones"]))
        for col, c in zip(cols, r["comparaciones"]):
            decimales = 0 if c.unidad == "Hz" else 2
            cambio = "= 0 %" if round(c.pct) == 0 else f"{c.pct:+.0f} %"
            col.metric(f"{c.nombre} ({c.unidad})", f"{c.valor:.{decimales}f}",
                       delta=cambio, delta_color="off",
                       help=f"Tu media: {c.media:.{decimales}f} {c.unidad}")
        st.info(baseline.resumen(r["comparaciones"]))

    with st.expander("Ver transcripción"):
        st.write(sesion.texto_de_sesion(estado.textos))

    if r["pide_seguimiento"]:
        if st.button("Continuar", type="primary"):
            ir_a("seguimiento")
    elif st.button("Terminar", type="primary"):
        ir_a("inicio", mensaje="Sesión guardada. ¡Hasta mañana!")


# ---------- P7 · Pregunta de seguimiento ----------

def seguimiento() -> None:
    cabecera()
    destacada = next(c for c in estado.resultado["comparaciones"] if c.destaca)
    st.write(f"Comparado con tu media, hoy {destacada.frase}.")
    st.header("¿Quieres añadir algo sobre hoy?")

    c1, c2 = st.columns(2)
    with c1:
        audio = st.audio_input("Grabar respuesta", key="audio_seguimiento")
    with c2:
        st.write("")
        no_responder = st.button("Prefiero no responder", use_container_width=True)

    if audio is not None:
        with st.spinner("Transcribiendo…"):
            r = sesion.procesar_audio(audio.getvalue(), con_prosodia=False)
        if r.texto:
            almacenamiento.anadir_anotacion(estado.resultado["id_sesion"], r.texto)
        ir_a("inicio", mensaje="Sesión guardada con tu anotación. ¡Hasta mañana!")
    if no_responder:
        ir_a("inicio", mensaje="Sesión guardada. ¡Hasta mañana!")


# ---------- P9b · Intentos agotados ----------

def solo_texto() -> None:
    cabecera()
    if estado.get("guardado"):
        st.warning("⚠️ **No se ha podido analizar tu voz de hoy.** Guardo solo el texto: "
                   "esta sesión **no contará para tu media**.")
    else:
        st.error("⚠️ No he detectado voz en la grabación, así que no he guardado nada.")
    if st.button("Continuar", type="primary"):
        ir_a("inicio")


# ---------- P8 · Historial ----------

METRICAS_GRAFICO = {"Ritmo": "ritmo_palabras_s", "Tono": "tono_medio_hz",
                    "Pausas": "pausa_media_s", "Entonación": "variacion_tono_st"}
PERIODOS = {"Última semana": 7, "Último mes": 30, "Todo": None}


def historial() -> None:
    cabecera()
    st.title("Tu evolución")
    sesiones = almacenamiento.todas()
    if not sesiones:
        st.info("Todavía no hay sesiones. Graba la primera desde Inicio.")
        return

    df = pd.DataFrame(sesiones)
    df["fecha"] = pd.to_datetime(df["fecha"])

    c1, c2 = st.columns(2)
    nombre = c1.radio("Medida", list(METRICAS_GRAFICO), horizontal=True)
    periodo = c2.radio("Periodo", list(PERIODOS), horizontal=True, index=1)
    dias = PERIODOS[periodo]
    if dias:
        df = df[df["fecha"] >= pd.Timestamp.now() - pd.Timedelta(days=dias)]

    validas = df[df["cuenta_baseline"] == 1]
    if validas.empty:
        st.caption("No hay sesiones válidas en este periodo.")
    else:
        st.line_chart(validas.set_index("fecha")[METRICAS_GRAFICO[nombre]], height=250)

    palabras = _palabras_frecuentes(df["texto"].fillna("").tolist())
    if palabras:
        st.markdown("**Palabras que más repites:** " + " · ".join(palabras))

    st.subheader("Sesiones")
    for s in reversed(df.to_dict("records")):
        etiqueta = s["fecha"].strftime("%d/%m/%Y %H:%M")
        if not s["cuenta_baseline"]:
            etiqueta += " · no cuenta para la media"
        with st.expander(etiqueta):
            st.write(s["texto"] or "_(sin texto)_")
            if s.get("nota_libre"):
                st.markdown(f"**Nota libre:** {s['nota_libre']}")
            if s.get("anotacion"):
                st.markdown(f"**Anotación:** {s['anotacion']}")

    st.divider()
    _gestion_datos()


def _palabras_frecuentes(textos: list[str], cuantas: int = 8) -> list[str]:
    preguntas = " ".join(config.PREGUNTAS_ANCLA).lower()
    palabras = [
        p for t in textos for p in re.findall(r"[a-záéíóúñü]+", t.lower())
        if len(p) > 3 and p not in PALABRAS_VACIAS and p not in preguntas
    ]
    return [p for p, _ in Counter(palabras).most_common(cuantas)]


# ---------- Ajustes ----------

def ajustes() -> None:
    cabecera()
    st.title("Ajustes")
    st.markdown("Tus datos se guardan solo en este ordenador. "
                "No se guarda ninguna grabación: solo el texto y las medidas de voz.")
    st.caption(f"Archivo de datos: `{config.DB_PATH}`")
    _gestion_datos()
    st.divider()
    if st.button("Retirar mi consentimiento"):
        almacenamiento.retirar_consentimiento()
        ir_a("bienvenida")


def _gestion_datos() -> None:
    st.download_button("⬇️ Exportar mis datos (JSON)", almacenamiento.exportar_json(),
                       file_name="diario_voz.json", mime="application/json")
    if st.checkbox("Quiero eliminar todos mis datos"):
        if st.button("Eliminar ahora", type="primary"):
            almacenamiento.eliminar_todo()
            ir_a("inicio", mensaje="Todos tus datos se han eliminado.")


def _fecha_amable(iso: str) -> str:
    fecha = datetime.fromisoformat(iso)
    dias = (datetime.now().date() - fecha.date()).days
    if dias == 0:
        return f"hoy a las {fecha:%H:%M}"
    if dias == 1:
        return "ayer"
    return f"hace {dias} días ({fecha:%d/%m})"
