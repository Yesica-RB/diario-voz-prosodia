"""Las pantallas de la app (P1-P9 de los wireframes).

Cada función dibuja una pantalla. Para cambiar de pantalla se usa ir_a(),
que guarda el destino en st.session_state y vuelve a dibujar la app.
El aspecto visual (colores, tarjetas) está en estilo.py.
"""

import random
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
                  nota_libre=None, resultado=None, cancelando=False, pregunta_ruleta=None)


def cabecera(con_inicio: bool = True) -> None:
    """Barra superior con el nombre de la app y el botón de volver a Inicio."""
    izq, der = st.columns([5, 1.3])
    izq.markdown(f'<span class="display" style="font-size:1.15rem;font-weight:800">'
                 f'{estilo.icono("graphic_eq")} Tu diario de voz</span>', unsafe_allow_html=True)
    if con_inicio and der.button("Inicio", icon=":material/home:", key="ir_inicio",
                                 use_container_width=True):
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
    estilo.portada("Tu diario de voz", "Cuéntale tu día en voz alta y descubre cómo suena.")
    estilo.burbujas([
        ("mic", "¿Cómo funciona?",
         "Cada día respondes en voz alta a dos preguntas. La app compara <b>tu voz de hoy "
         "con tu propia media</b> y te enseña los cambios en tu ritmo, tu tono y tus pausas."),
        ("psychology_alt", "¿Qué no hace?",
         "<b>No diagnostica emociones.</b> La voz cambia por muchos motivos (cansancio, un "
         "resfriado, unos retenedores nuevos…) y la interpretación es siempre tuya."),
        ("lock", "¿Y mi privacidad?",
         "Tu audio se procesa <b>solo en este dispositivo</b> y no se guarda: solo el texto y "
         "las medidas, que puedes exportar o borrar cuando quieras."),
    ])
    st.write("")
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
    if 6 <= hora < 14:
        return "Buenos días"
    return "Buenas tardes" if 14 <= hora < 21 else "Buenas noches"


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


def _frase_calibracion(n: int) -> str:
    faltan = config.N_CALIBRACION - n
    if n == 0:
        return "Graba tu primera sesión y empiezo a conocer tu voz"
    if faltan == 1:
        return "¡Solo una sesión más y empiezo a compararte contigo misma!"
    return f"Me faltan {faltan} sesiones para conocer bien tu voz"


def inicio() -> None:
    sesiones = almacenamiento.todas()
    n = almacenamiento.num_sesiones_baseline()
    nombre = almacenamiento.preferencias()["nombre"].strip()
    chips = []
    if (racha := _racha(sesiones)) > 0:
        chips.append((f"{estilo.icono('local_fire_department')} {racha} "
                      f"{'día seguido' if racha == 1 else 'días seguidos'}", "coral"))
    if sesiones:
        chips.append((f"Última sesión: {_fecha_amable(sesiones[-1]['fecha'])}", ""))
    saludo = f"{_saludo()}, {nombre}" if nombre else _saludo()
    estilo.hero(_hoy_en_texto(), f"{saludo}, ¿qué tal tu día?", chips)

    if estado.get("mensaje"):
        st.toast(estado.pop("mensaje"), icon=":material/check_circle:")

    st.write("")
    with st.container(key="cta"):
        if st.button("GRABAR HOY", icon=":material/mic:", type="primary", use_container_width=True):
            nueva_sesion()
            ir_a("pregunta")

    if n < config.N_CALIBRACION:
        texto = (f"<span class='eti'>Calibrando tu voz · {n} de {config.N_CALIBRACION}</span><br>"
                 f"{estilo.puntos(n, config.N_CALIBRACION)}&nbsp; {estilo.escribiendo(_frase_calibracion(n))}")
    else:
        texto = (f"<span class='eti'>Tu perfil</span><br>{estilo.icono('verified')} Listo · {n} sesiones "
                 f"válidas. {estilo.escribiendo('Cada día te comparo con tus últimas sesiones')}")
    st.write("")
    estilo.tarjeta(texto)

    st.write("")
    c1, c2 = st.columns(2)
    if c1.button("Historial", icon=":material/insights:", use_container_width=True):
        ir_a("historial")
    if c2.button("Ajustes", icon=":material/settings:", use_container_width=True):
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
        estilo.aviso("El audio no se ha oído bien", estado.aviso)

    # La clave cambia con cada intento: así aparece una grabadora vacía
    audio = st.audio_input("Pulsa el micro, habla con calma y vuelve a pulsar para parar",
                           key=f"audio_{paso}_{estado.intentos}")
    if estado.intentos:
        estilo.intentos(estado.intentos, config.MAX_INTENTOS)
    st.caption("Busca un sitio tranquilo y habla al menos 15-20 segundos. "
               "Si el navegador no te deja grabar, revisa el permiso del micrófono.")

    if paso > 0:  # poder repasar (o rehacer) la respuesta anterior
        with st.expander(f"Lo que has dicho en la pregunta {paso}"):
            st.write(estado.textos[-1] or "_(sin texto)_")

    if audio is not None:
        _tras_respuesta_ancla(_procesar(audio.getvalue()))

    _cancelar(con_atras=paso > 0)


def _volver_atras() -> None:
    """Descarta la última respuesta y vuelve a la pregunta anterior para regrabarla."""
    estado.textos.pop()
    estado.prosodias.pop()
    ir_a("pregunta", paso=estado.paso - 1, intentos=0, aviso=None, cancelando=False)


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


def _cancelar(con_atras: bool = False) -> None:
    st.write("")
    if not estado.get("cancelando"):
        c1, c2, _ = st.columns([1.3, 1.3, 2])
        if con_atras and c1.button(f"Volver a la pregunta {estado.paso}", icon=":material/arrow_back:",
                                   help="Borra esa respuesta para que puedas grabarla otra vez"):
            _volver_atras()
        if (c2 if con_atras else c1).button("Cancelar sesión"):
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
    sugerida = estado.get("pregunta_ruleta")
    estilo.pregunta("Opcional · nota libre", sugerida or "¿Quieres añadir algo más?")
    st.caption("Habla de lo que quieras. Aquí no se mide tu voz, así que da igual si hay ruido: "
               "solo se guarda lo que digas, como texto, en tu diario.")
    if st.button("Otra pregunta" if sugerida else "Dame una pregunta", icon=":material/casino:"):
        opciones = [p for p in config.PREGUNTAS_RULETA if p != sugerida]
        estado.pregunta_ruleta = random.choice(opciones)
        st.rerun()
    audio = st.audio_input("Pulsa el micro para grabar", key="audio_nota")
    if audio is not None:
        r = _procesar(audio.getvalue(), con_prosodia=False)
        texto = r.texto or None
        if texto and sugerida:
            texto = f"{sugerida}\n{texto}"
        _cerrar(texto)
    if st.button("Saltar", icon=":material/arrow_forward:"):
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
    prefs = almacenamiento.preferencias()

    if r["modo"] == "calibracion":
        st.markdown(f"<div class='eti'>Calibrando · {estilo.puntos(r['num_sesion'], config.N_CALIBRACION)}"
                    f"</div>", unsafe_allow_html=True)
        st.header(f"Sesión {r['num_sesion']} de {config.N_CALIBRACION} guardada")
        st.markdown("Estos son **tus números de hoy**. Solos no dicen mucho: cada voz es "
                    "distinta. Cuando te conozca, te diré si hoy son más altos o más bajos "
                    "**de lo que es normal en ti**.")
        estilo.tarjetas_simples(p)
        if r["num_sesion"] >= config.N_CALIBRACION:
            if prefs["celebraciones"]:
                st.balloons()
            st.success("¡Calibración completada! Desde la próxima sesión te compararé contigo misma.")
        else:
            st.caption(f"Te faltan {config.N_CALIBRACION - r['num_sesion']} sesiones "
                       "para que pueda compararte contigo misma.")
    else:
        st.markdown("<div class='eti'>Hoy frente a tu media</div>", unsafe_allow_html=True)
        estilo.tarjeta(f"<div class='resumen'>{baseline.resumen(r['comparaciones'])}</div>")
        estilo.tarjetas_comparacion(r["comparaciones"])
        st.caption("La banda verde es tu rango habitual y el punto, hoy. "
                   "Los cambios describen tu voz; no dicen cómo te sientes.")

    with st.expander("Ver transcripción", expanded=prefs["ver_transcripcion"]):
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
        estilo.aviso("No se ha podido analizar tu voz de hoy",
                     ["Guardo solo el texto: esta sesión no contará para tu media."])
    else:
        estilo.aviso("No he detectado voz en la grabación", ["Así que no he guardado nada."])
    if st.button("Continuar", type="primary"):
        ir_a("inicio")


# ---------- P8 · Historial ----------

METRICAS_GRAFICO = {"Ritmo": "ritmo_palabras_s", "Tono": "tono_medio_hz",
                    "Pausas": "pausa_media_s", "Entonación": "variacion_tono_st"}
PERIODOS = {"Última semana": 7, "Último mes": 30, "Todo": None}
TITULARES = {  # cómo contar la media de cada medida en lenguaje normal
    "ritmo_palabras_s": lambda v: f"De media hablas a <em>{v:.1f} palabras por segundo</em>",
    "tono_medio_hz": lambda v: f"Tu tono medio está en <em>{v:.0f} Hz</em>",
    "pausa_media_s": lambda v: f"Tus pausas duran de media <em>{v:.2f} segundos</em>",
    "variacion_tono_st": lambda v: f"Tu voz sube y baja unos <em>{v:.1f} semitonos</em>",
}


def historial() -> None:
    cabecera()
    st.title("Tu evolución")
    sesiones = almacenamiento.todas()
    if not sesiones:
        st.info("Todavía no hay sesiones. Graba la primera desde Inicio.", icon=":material/mic:")
        return

    df = pd.DataFrame(sesiones)
    df["fecha"] = pd.to_datetime(df["fecha"])
    estilo.cifras([
        (str(racha := _racha(sesiones)), "días seguidos" if racha else "días seguidos · ¡empieza hoy!", "fuego"),
        (str(df["fecha"].dt.date.nunique()), "días con diario", ""),
        (str(len(df)), "sesiones en total", ""),
    ])

    evolucion, lista = st.tabs(["Tu voz", f"Sesiones ({len(df)})"])
    with evolucion:
        _evolucion(df)
    with lista:
        _lista_sesiones(df)


def _evolucion(df: pd.DataFrame) -> None:
    nombre = st.segmented_control("Medida", list(METRICAS_GRAFICO), default="Ritmo",
                                  label_visibility="collapsed") or "Ritmo"
    periodo = st.segmented_control("Periodo", list(PERIODOS), default="Último mes",
                                   label_visibility="collapsed") or "Todo"
    if dias := PERIODOS[periodo]:
        df = df[df["fecha"] >= pd.Timestamp.now() - pd.Timedelta(days=dias)]

    columna = METRICAS_GRAFICO[nombre]
    validas = df[df["cuenta_baseline"] == 1].dropna(subset=[columna])
    if validas.empty:
        st.caption("No hay sesiones válidas en este periodo.")
        return

    # Un punto por día (si un día grabaste dos veces, se hace la media)
    por_dia = (validas.assign(dia=validas["fecha"].dt.normalize())
               .groupby("dia", as_index=False)[columna].mean()
               .rename(columns={"dia": "fecha", columna: "valor"}))

    st.write("")
    estilo.tarjeta(
        f"<div class='titular'>{TITULARES[columna](por_dia['valor'].mean())}</div>"
        f"<div class='explica'>{estilo.MEDIDAS[columna][3]}</div>"
        f"<div class='explica'>{_tendencia(por_dia['valor'].tolist(), columna)}</div>"
    )
    calibrada = almacenamiento.num_sesiones_baseline() >= config.N_CALIBRACION
    st.altair_chart(_grafico(por_dia, nombre, columna, calibrada), use_container_width=True)
    leyenda = "<i style='background:#17A672'></i>cada día <i style='background:#F0644E;margin-left:1rem'></i>el último"
    if calibrada:
        leyenda += "<i style='background:#B5E6CB;margin-left:1rem'></i>tu rango habitual"
    else:
        leyenda += " · tu rango habitual aparecerá al terminar la calibración"
    st.markdown(f"<div class='leyenda'><span>{leyenda}</span></div>", unsafe_allow_html=True)

    if palabras := _palabras_frecuentes(df["texto"].fillna("").tolist()):
        st.write("")
        chips = "".join(f'<span class="chip">{p}</span>' for p in palabras)
        estilo.tarjeta(f"<span class='eti'>Palabras que más repites</span><div class='chips'>{chips}</div>")


def _tendencia(valores: list[float], columna: str) -> str:
    """Compara la segunda mitad del periodo con la primera, en una frase."""
    if len(valores) < 4:
        return "Con unos días más podré decirte si va cambiando."
    mitad = len(valores) // 2
    antes, despues = sum(valores[:mitad]) / mitad, sum(valores[mitad:]) / (len(valores) - mitad)
    pct = (despues - antes) / antes * 100 if antes else 0.0
    if abs(pct) < 5:
        return "Se mantiene bastante estable en este periodo."
    frase = baseline.METRICAS[columna][2 if pct > 0 else 3]
    return f"Últimamente {frase} que al principio del periodo ({pct:+.0f} %)."


def _grafico(datos: pd.DataFrame, nombre: str, columna: str, calibrada: bool) -> alt.Chart:
    """Tus días como puntos sobre tu rango habitual sombreado; el último, destacado."""
    capas, extremos, banda = [], [datos["valor"].min(), datos["valor"].max()], None
    if calibrada and (ref := baseline.calcular(almacenamiento.sesiones_baseline()).get(columna)):
        banda = estilo.rango_habitual(ref.media, ref.std)
        extremos += list(banda)
    holgura = (max(extremos) - min(extremos)) * 0.15 or abs(max(extremos)) * 0.1 or 1
    suelo, techo = min(extremos) - holgura, max(extremos) + holgura
    datos = datos.assign(suelo=suelo)
    x = alt.X("fecha:T", title=None, axis=alt.Axis(format="%d %b", tickCount="day", labelAngle=0,
                                                   grid=False, labelColor="#62716A"))
    y = alt.Y("valor:Q", title=None, scale=alt.Scale(domain=[suelo, techo], nice=False),
              axis=alt.Axis(labelColor="#62716A", gridColor="#EEF5F1", tickCount=4))
    tooltip = [alt.Tooltip("fecha:T", title="Día", format="%d/%m"),
               alt.Tooltip("valor:Q", title=nombre, format=".2f")]
    base = alt.Chart(datos).encode(x=x, y=y, tooltip=tooltip)
    if banda:
        capas.append(alt.Chart(pd.DataFrame({"bajo": [banda[0]], "alto": [banda[1]]}))
                     .mark_rect(color="#B5E6CB", opacity=0.55)
                     .encode(y=alt.Y("bajo:Q", scale=alt.Scale(domain=[suelo, techo], nice=False)), y2="alto:Q"))
    capas += [
        base.mark_area(opacity=0.3, interpolate="monotone", color=alt.Gradient(
            gradient="linear", x1=1, x2=1, y1=1, y2=0,
            stops=[alt.GradientStop(color="#FFFFFF", offset=0), alt.GradientStop(color=estilo.VERDE, offset=1)]))
        .encode(y2="suelo:Q"),
        base.mark_line(color=estilo.VERDE, strokeWidth=3, interpolate="monotone"),
        base.mark_circle(size=90, color=estilo.VERDE, opacity=1),
        alt.Chart(datos.tail(1)).encode(x=x, y=y, tooltip=tooltip)
        .mark_circle(size=260, color=estilo.CORAL, stroke="#fff", strokeWidth=3, opacity=1),
    ]
    return alt.layer(*capas).properties(height=280).configure_view(strokeWidth=0)


def _lista_sesiones(df: pd.DataFrame) -> None:
    for s in reversed(df.to_dict("records")):
        etiqueta = f"{DIAS[s['fecha'].weekday()].capitalize()} {s['fecha']:%d/%m · %H:%M}"
        if not s["cuenta_baseline"]:
            etiqueta += " · no cuenta para la media"
        with st.expander(etiqueta):
            st.write(s["texto"] or "_(sin texto)_")
            if s.get("nota_libre"):
                st.markdown(f"**Nota libre:** {s['nota_libre']}")
            if s.get("anotacion"):
                st.markdown(f"**Anotación:** {s['anotacion']}")
            if s["cuenta_baseline"] and pd.notna(s.get("ritmo_palabras_s")):
                st.caption(f"Ritmo {s['ritmo_palabras_s']:.2f} pal/s · Tono {s['tono_medio_hz']:.0f} Hz · "
                           f"Pausas {s['pausa_media_s']:.2f} s · Entonación {s['variacion_tono_st']:.2f} st")
            with st.popover("Eliminar", icon=":material/delete:"):
                st.write("¿Seguro? Esta sesión se borrará para siempre.")
                if st.button("Sí, eliminarla", key=f"borrar_{s['id']}", type="primary"):
                    almacenamiento.eliminar_sesion(int(s["id"]))
                    st.toast("Sesión eliminada", icon=":material/delete:")
                    st.rerun()


def _palabras_frecuentes(textos: list[str], cuantas: int = 8) -> list[str]:
    preguntas = " ".join(config.PREGUNTAS_ANCLA + config.PREGUNTAS_RULETA).lower()
    palabras = [
        p for t in textos for p in re.findall(r"[a-záéíóúñü]+", t.lower())
        if len(p) > 3 and p not in PALABRAS_VACIAS and p not in preguntas
    ]
    return [p for p, _ in Counter(palabras).most_common(cuantas)]


# ---------- Ajustes ----------

def ajustes() -> None:
    cabecera()
    st.title("Ajustes")
    prefs = almacenamiento.preferencias()

    estilo.seccion("person", "Tú")
    nombre = st.text_input("¿Cómo quieres que te llame?", value=prefs["nombre"],
                           placeholder="Tu nombre (opcional)", max_chars=30)
    if nombre != prefs["nombre"]:
        almacenamiento.guardar_preferencia("nombre", nombre.strip())
        st.toast("Guardado", icon=":material/check_circle:")

    estilo.seccion("tune", "Experiencia")
    for clave, texto in [("celebraciones", "Celebraciones (globos al terminar la calibración)"),
                         ("ver_transcripcion", "Enseñar la transcripción abierta al terminar")]:
        valor = st.toggle(texto, value=prefs[clave], key=f"pref_{clave}")
        if valor != prefs[clave]:
            almacenamiento.guardar_preferencia(clave, valor)

    estilo.seccion("graphic_eq", "Tu voz")
    n = almacenamiento.num_sesiones_baseline()
    desde = prefs["referencia_desde"]
    st.markdown(f"Tu referencia se basa en **{n} {'sesión válida' if n == 1 else 'sesiones válidas'}**"
                + (f" desde el {datetime.fromisoformat(desde):%d/%m/%Y}." if desde else "."))
    st.caption("Si cambias de micrófono o de habitación, o tu voz ha cambiado (un resfriado largo, "
               "unos retenedores…), puedes empezar la calibración de cero. No se borra nada: tus "
               "sesiones siguen en el historial, pero dejan de contar para tu media.")
    with st.popover("Volver a calibrar mi voz", icon=":material/restart_alt:"):
        st.write(f"Empezarás otra vez con {config.N_CALIBRACION} sesiones de calibración.")
        if st.button("Sí, empezar de cero", type="primary"):
            almacenamiento.recalibrar()
            ir_a("inicio", mensaje="Calibración reiniciada. ¡A por la primera sesión!")

    estilo.seccion("lock", "Privacidad")
    estilo.tarjeta(f"{estilo.icono('shield_lock')} Tus datos se guardan <b>solo en este ordenador</b>. "
                   "No se guarda ninguna grabación: solo el texto y las medidas de voz.")
    st.write("")
    c1, c2 = st.columns(2)
    c1.download_button("Exportar mis datos", almacenamiento.exportar_json(), icon=":material/download:",
                       file_name="diario_voz.json", mime="application/json", use_container_width=True)
    with c2.popover("Eliminar todos mis datos", icon=":material/delete_forever:", use_container_width=True):
        st.write("Se borrarán **todas** tus sesiones y ajustes. No se puede deshacer.")
        if st.button("Sí, eliminar todo", type="primary"):
            almacenamiento.eliminar_todo()
            ir_a("inicio", mensaje="Todos tus datos se han eliminado.")
    if st.button("Retirar mi consentimiento", icon=":material/block:"):
        almacenamiento.retirar_consentimiento()
        ir_a("bienvenida")

    estilo.seccion("info", "Sobre la app")
    st.caption("La app describe tu voz comparándola contigo misma; no diagnostica emociones ni es una "
               "herramienta clínica. La transcripción (Whisper) y el análisis de la voz (Praat, "
               "Silero) funcionan en tu ordenador, sin conexión.")


def _fecha_amable(iso: str) -> str:
    fecha = datetime.fromisoformat(iso)
    dias = (datetime.now().date() - fecha.date()).days
    if dias == 0:
        return f"hoy a las {fecha:%H:%M}"
    if dias == 1:
        return "ayer"
    return f"hace {dias} días"
