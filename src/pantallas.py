"""Las pantallas de la app (P1-P9 de los wireframes).

Cada función dibuja una pantalla. Para cambiar de pantalla se usa ir_a(),
que guarda el destino en st.session_state y vuelve a dibujar la app.
El aspecto visual (colores, tarjetas) está en estilo.py.
"""

import re
from collections import Counter
from datetime import date, datetime, timedelta

import altair as alt
import pandas as pd
import streamlit as st

from src import almacenamiento, baseline, config, estilo, sesion

estado = st.session_state

PALABRAS_VACIAS = set(
    "que de la el en y a los las se del un una por con no me mi he lo es al le para "
    "pero muy más mas como hoy ha sido estoy esta este esto eso todo todos bien bueno "
    "pues nada sus su ya también tambien porque cuando donde mucho poco hemos han "
    "tenido estado estaba tengo hacer hecho algo cosa cosas bastante luego después".split()
)
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def ir_a(pantalla: str, **datos) -> None:
    estado.update(pantalla=pantalla, **datos)
    st.rerun()


def nueva_sesion() -> None:
    """Deja el estado listo para grabar una sesión desde cero."""
    estado.update(paso=0, intentos=0, textos=[], prosodias=[], aviso=None,
                  nota_libre=None, resultado=None, cancelando=False)


def cabecera(con_inicio: bool = True) -> None:
    """Barra superior con el nombre de la app y el botón de volver a Inicio."""
    izq, der = st.columns([5, 1.3])
    izq.markdown('<span class="serif" style="font-size:1.1rem">🎙 Tu diario de voz</span>',
                 unsafe_allow_html=True)
    if con_inicio and der.button("🏠 Inicio", key="ir_inicio", use_container_width=True):
        ir_a("inicio")


def _procesar(audio_bytes: bytes, con_prosodia: bool = True) -> sesion.Respuesta:
    """P4 · Procesando: enseña cada paso del sistema mientras trabaja."""
    with st.status("Procesando tu respuesta…", expanded=True) as caja:
        r = sesion.procesar_audio(audio_bytes, con_prosodia,
                                  progreso=lambda paso: caja.write(f"⏳ {paso}…"))
        caja.update(label=f"Listo en {r.segundos_proceso:.1f} s · todo en tu dispositivo",
                    state="complete", expanded=False)
    return r


# ---------- P1 · Bienvenida y consentimiento ----------

def bienvenida() -> None:
    estilo.hero("Bienvenida", "Tu diario de voz",
                [("🎙 Cuéntale tu día", ""), ("📊 Compárate contigo", ""), ("🔒 Todo en tu dispositivo", "")])
    st.write("")
    estilo.tarjeta(
        "<p>Cada día respondes en voz alta a dos preguntas. La app compara <b>tu voz de hoy "
        "con tu propia media</b> y te enseña los cambios en tu ritmo, tu tono y tus pausas.</p>"
        "<p><b>No diagnostica emociones.</b> La voz cambia por muchos motivos (cansancio, un "
        "resfriado, unos retenedores nuevos…) y la interpretación es siempre tuya.</p>"
        "<p style='margin-bottom:0'>Tu audio se procesa <b>solo en este dispositivo</b> y no se "
        "guarda: solo el texto y las medidas, que puedes exportar o borrar cuando quieras.</p>"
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
    estilo.hero("Sin consentimiento", "No pasa nada")
    st.write("")
    st.info("Sin tu consentimiento no se graba ni se guarda nada. Puedes cerrar esta pestaña.")
    if st.button("He cambiado de opinión"):
        ir_a("bienvenida")


# ---------- P2 · Inicio ----------

def _saludo() -> str:
    hora = datetime.now().hour
    return "Buenos días" if hora < 14 else "Buenas tardes" if hora < 21 else "Buenas noches"


def _hoy_en_texto() -> str:
    hoy = date.today()
    return f"{DIAS[hoy.weekday()].capitalize()}, {hoy.day} de {MESES[hoy.month - 1]}"


def _racha(sesiones: list[dict]) -> int:
    """Días seguidos con al menos una sesión, contando hasta hoy (o ayer)."""
    dias = {datetime.fromisoformat(s["fecha"]).date() for s in sesiones}
    dia = date.today() if date.today() in dias else date.today() - timedelta(days=1)
    racha = 0
    while dia in dias:
        racha, dia = racha + 1, dia - timedelta(days=1)
    return racha


def inicio() -> None:
    sesiones = almacenamiento.todas()
    n = almacenamiento.num_sesiones_baseline()
    chips = []
    if (racha := _racha(sesiones)) > 0:
        chips.append((f"🔥 {racha} {'día' if racha == 1 else 'días'} seguidos", "coral"))
    if sesiones:
        chips.append((f"Última sesión: {_fecha_amable(sesiones[-1]['fecha'])}", ""))
    estilo.hero(_hoy_en_texto(), f"{_saludo()}, ¿qué tal tu día?", chips)

    if estado.get("mensaje"):
        st.toast(estado.pop("mensaje"), icon="✅")

    st.write("")
    with st.container(key="cta"):
        if st.button("🎙  Grabar hoy", type="primary", use_container_width=True):
            nueva_sesion()
            ir_a("pregunta")

    if n < config.N_CALIBRACION:
        texto = (f"<span class='eti'>Calibrando tu voz</span><br>{estilo.puntos(n, config.N_CALIBRACION)}"
                 f"&nbsp; {n} de {config.N_CALIBRACION} sesiones · después podré compararte contigo misma")
    else:
        texto = (f"<span class='eti'>Tu perfil</span><br>✅ Listo · {n} sesiones válidas. "
                 "Cada día te comparo con tus últimas sesiones.")
    st.write("")
    estilo.tarjeta(texto)

    st.write("")
    c1, c2 = st.columns(2)
    if c1.button("📈 Historial", use_container_width=True):
        ir_a("historial")
    if c2.button("⚙️ Ajustes", use_container_width=True):
        ir_a("ajustes")


# ---------- P3 · Pregunta ancla (con P4 · Procesando y P9a · Error) ----------

def pregunta() -> None:
    cabecera()
    paso = estado.paso
    total = len(config.PREGUNTAS_ANCLA) + 1  # + nota libre
    estilo.pasos(paso, total)
    estilo.pregunta(f"Pregunta {paso + 1} de {len(config.PREGUNTAS_ANCLA)}",
                    config.PREGUNTAS_ANCLA[paso])

    if estado.aviso:  # P9a · el audio anterior no era fiable
        st.warning(
            f"**El audio no se ha oído bien** · intento {estado.intentos} de "
            f"{config.MAX_INTENTOS}\n\n" + "\n\n".join(estado.aviso), icon="⚠️"
        )

    # La clave cambia con cada intento: así aparece una grabadora vacía
    audio = st.audio_input("Pulsa el micro, habla con calma y vuelve a pulsar para parar",
                           key=f"audio_{paso}_{estado.intentos}")
    st.caption("💡 Busca un sitio tranquilo y habla al menos 15-20 segundos. "
               "Si el navegador no te deja grabar, revisa el permiso del micrófono.")

    if audio is not None:
        _tras_respuesta_ancla(_procesar(audio.getvalue()))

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
    st.write("")
    if not estado.get("cancelando"):
        if st.button("Cancelar sesión"):
            estado.cancelando = True
            st.rerun()
        return
    estilo.tarjeta("<b>¿Qué hago con lo que llevas grabado?</b>")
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
    estilo.pasos(len(config.PREGUNTAS_ANCLA), len(config.PREGUNTAS_ANCLA) + 1)
    estilo.pregunta("Opcional", "¿Quieres añadir algo más?")
    st.caption("Solo se guarda el texto: no se usa para comparar tu voz.")
    audio = st.audio_input("Pulsa el micro para grabar", key="audio_nota")
    if audio is not None:
        r = _procesar(audio.getvalue(), con_prosodia=False)
        _cerrar(r.texto or None)
    if st.button("Saltar →"):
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
        st.markdown(f"<div class='eti'>Calibrando · {estilo.puntos(r['num_sesion'], config.N_CALIBRACION)}"
                    f"</div>", unsafe_allow_html=True)
        st.header(f"Sesión {r['num_sesion']} de {config.N_CALIBRACION} guardada")
        estilo.tarjetas_simples([
            ("Ritmo", f"{p['ritmo_palabras_s']:.2f}", "pal/s"),
            ("Tono", f"{p['tono_medio_hz']:.0f}", "Hz"),
            ("Pausas", f"{p['pausa_media_s']:.2f}", "s"),
            ("Entonación", f"{p['variacion_tono_st']:.2f}", "st"),
        ])
        if r["num_sesion"] >= config.N_CALIBRACION:
            st.balloons()
            st.success("¡Calibración completada! Desde la próxima sesión te compararé contigo misma.")
        else:
            st.caption(f"Te faltan {config.N_CALIBRACION - r['num_sesion']} sesiones "
                       "para que pueda compararte contigo misma.")
    else:
        st.markdown("<div class='eti'>Hoy frente a tu media</div>", unsafe_allow_html=True)
        estilo.tarjeta(f"<div class='resumen'>{baseline.resumen(r['comparaciones'])}</div>")
        estilo.tarjetas_comparacion(r["comparaciones"])
        st.caption("La banda violeta es tu rango habitual y el punto, hoy. "
                   "Los cambios describen tu voz; no dicen cómo te sientes.")

    with st.expander("Ver transcripción"):
        st.write(sesion.texto_de_sesion(estado.textos))

    if r["pide_seguimiento"]:
        if st.button("Continuar →", type="primary"):
            ir_a("seguimiento")
    elif st.button("Terminar", type="primary"):
        ir_a("inicio", mensaje="Sesión guardada. ¡Hasta mañana!")


# ---------- P7 · Pregunta de seguimiento ----------

def seguimiento() -> None:
    cabecera()
    destacada = next(c for c in estado.resultado["comparaciones"] if c.destaca)
    st.markdown(f"<div class='eti'>Comparado con tu media, hoy {destacada.frase}</div>",
                unsafe_allow_html=True)
    estilo.pregunta("", "¿Quieres añadir algo sobre hoy?")
    st.caption("Es totalmente opcional. Las dos opciones son igual de válidas.")

    c1, c2 = st.columns(2)
    with c1:
        audio = st.audio_input("Grabar respuesta", key="audio_seguimiento")
    with c2:
        st.write("")
        st.write("")
        no_responder = st.button("Prefiero no responder", use_container_width=True)

    if audio is not None:
        r = _procesar(audio.getvalue(), con_prosodia=False)
        if r.texto:
            almacenamiento.anadir_anotacion(estado.resultado["id_sesion"], r.texto)
        ir_a("inicio", mensaje="Sesión guardada con tu anotación. ¡Hasta mañana!")
    if no_responder:
        ir_a("inicio", mensaje="Sesión guardada. ¡Hasta mañana!")


# ---------- P9b · Intentos agotados ----------

def solo_texto() -> None:
    cabecera()
    if estado.get("guardado"):
        st.warning("**No se ha podido analizar tu voz de hoy.** Guardo solo el texto: "
                   "esta sesión **no contará para tu media**.", icon="⚠️")
    else:
        st.error("No he detectado voz en la grabación, así que no he guardado nada.", icon="⚠️")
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
    if dias := PERIODOS[periodo]:
        df = df[df["fecha"] >= pd.Timestamp.now() - pd.Timedelta(days=dias)]

    validas = df[df["cuenta_baseline"] == 1]
    if validas.empty:
        st.caption("No hay sesiones válidas en este periodo.")
    else:
        st.altair_chart(_grafico(validas, nombre), use_container_width=True)

    if palabras := _palabras_frecuentes(df["texto"].fillna("").tolist()):
        chips = "".join(f'<span class="chip">{p}</span>' for p in palabras)
        estilo.tarjeta(f"<span class='eti'>Palabras que más repites</span><div class='chips'>{chips}</div>")

    st.subheader("Sesiones")
    for s in reversed(df.to_dict("records")):
        etiqueta = s["fecha"].strftime("%d/%m/%Y · %H:%M")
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


def _grafico(validas: pd.DataFrame, nombre: str) -> alt.Chart:
    """Tus días como puntos sobre tu rango habitual sombreado."""
    columna = METRICAS_GRAFICO[nombre]
    datos = validas[["fecha", columna]].rename(columns={columna: "valor"})
    capas = []
    referencia = baseline.calcular(almacenamiento.sesiones_baseline()).get(columna)
    if referencia and almacenamiento.num_sesiones_baseline() >= config.N_CALIBRACION:
        bajo, alto = estilo.rango_habitual(referencia.media, referencia.std)
        banda = pd.DataFrame({"bajo": [bajo], "alto": [alto]})
        capas.append(alt.Chart(banda).mark_rect(color=estilo.VIOLETA, opacity=0.12)
                     .encode(y="bajo:Q", y2="alto:Q"))
    linea = alt.Chart(datos).mark_line(color=estilo.VIOLETA, strokeWidth=2.5, interpolate="monotone",
                                        point=alt.OverlayMarkDef(filled=True, size=70, color=estilo.VIOLETA))
    capas.append(linea.encode(
        x=alt.X("fecha:T", title=None, axis=alt.Axis(format="%d %b")),
        y=alt.Y("valor:Q", title=nombre, scale=alt.Scale(zero=False)),
        tooltip=[alt.Tooltip("fecha:T", title="Día", format="%d/%m %H:%M"),
                 alt.Tooltip("valor:Q", title=nombre, format=".2f")],
    ))
    return alt.layer(*capas).properties(height=260).configure_view(strokeWidth=0)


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
    estilo.tarjeta("🔒 Tus datos se guardan <b>solo en este ordenador</b>. No se guarda ninguna "
                   "grabación: solo el texto y las medidas de voz.")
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
    return f"hace {dias} días"
