"""Estilo visual de la app: paleta, tipografía y componentes en HTML.

Paleta "menta": fondo blanco roto, verde como color principal y coral solo
para lo que destaca, de modo que el color tenga significado.
Iconos minimalistas (Material Symbols) en vez de emojis.
"""

import html

import streamlit as st

from src import config

VERDE, VERDE_OSCURO, CORAL = "#17A672", "#0E7A54", "#F0644E"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=DM+Sans:wght@400;500;700&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,500,0,0&display=block');

html, body, p, li, label, button, input, textarea, .stMarkdown, [data-testid="stWidgetLabel"] { font-family: 'DM Sans', sans-serif; }
h1, h2, h3, .display, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
[data-testid="stHeading"] h1, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3 {
  font-family: 'Bricolage Grotesque', sans-serif !important; letter-spacing: -0.02em; color: #16241D; }
h1 { font-weight: 800 !important; }
.block-container { max-width: 780px; padding-top: 2.2rem; padding-bottom: 4rem; }
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer, [data-testid="stToolbar"] { display: none; }
.ms { font-family: 'Material Symbols Rounded'; font-weight: normal; font-style: normal; line-height: 1;
      display: inline-block; vertical-align: middle; -webkit-font-smoothing: antialiased; }

/* Botones: redondeados, con un pequeño "salto" al pasar el ratón */
.stButton > button, .stDownloadButton > button, [data-testid="stPopover"] button {
  border-radius: 999px; padding: 0.55rem 1.3rem; font-weight: 600;
  border: 1.5px solid #DCEFE4; background: #FFFFFF; color: #16241D;
  transition: transform .12s ease, box-shadow .2s ease, border-color .2s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  transform: translateY(-1px); border-color: #17A672; color: #0E7A54;
  box-shadow: 0 6px 16px rgba(23, 166, 114, .15);
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #17A672 0%, #5CCB8A 100%); color: #fff; border: none;
}
.stButton > button[kind="primary"]:hover { color: #fff; box-shadow: 0 8px 22px rgba(23, 166, 114, .35); }

/* Botón grande de grabar (Inicio) */
.st-key-cta .stButton > button {
  height: 120px; border-radius: 28px; box-shadow: 0 10px 30px rgba(23, 166, 114, .28);
}
.st-key-cta .stButton > button p { font-size: 1.5rem !important; font-weight: 800; letter-spacing: .08em; }
.st-key-cta .stButton > button [data-testid="stIconMaterial"] { font-size: 2rem; }

/* Grabadora */
[data-testid="stAudioInput"] > div { border-radius: 20px; border: 1.5px solid #DCEFE4; background: #fff; }

/* Tarjetas */
.tarjeta { background: #fff; border: 1px solid #E4F2EA; border-radius: 22px; padding: 1.2rem 1.4rem;
           box-shadow: 0 4px 18px rgba(22, 36, 29, .05); }
.hero { background: linear-gradient(135deg, #E3F7EC 0%, #F4FBE3 100%); border: none; padding: 1.6rem 1.8rem; }
.hero .fecha { color: #62716A; font-size: .9rem; }
.hero h1 { margin: .2rem 0 .4rem; font-size: 2.2rem !important; }
.hero.grande { text-align: center; padding: 2.6rem 1.8rem 2.2rem; }
.hero.grande h1 { font-size: 3rem !important; text-transform: uppercase; letter-spacing: .02em; line-height: 1.05; }
.hero.grande .lema { color: #3E5248; font-size: 1.1rem; margin-top: .4rem; }
.chips { display: flex; gap: .5rem; flex-wrap: wrap; margin-top: .6rem; }
.hero.grande .chips { justify-content: center; }
.chip { display: inline-flex; align-items: center; gap: .35rem; padding: .25rem .75rem; border-radius: 999px;
        background: #EAF7F0; font-size: .85rem; font-weight: 600; color: #2D4A3C; }
.hero .chip { background: #fff; }
.chip.coral { background: #FFE6E1; color: #B3392A; }
.chip.verde { background: #DDF3EC; color: #0E7A54; }
.puntos span { display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 6px; background: #DCEFE4; }
.puntos span.on { background: #17A672; }

/* Texto que se "escribe" solo */
.escribe { display: inline-block; white-space: nowrap; clip-path: inset(0 100% 0 0);
           animation: escribir 2.4s steps(44, end) .3s forwards; }
.escribe::after { content: "▍"; color: #17A672; animation: parpadeo .9s step-end infinite; }
@keyframes escribir { to { clip-path: inset(0 0 0 0); } }
@keyframes parpadeo { 50% { opacity: 0; } }

/* Burbujas desplegables (Bienvenida) */
.burbujas { display: grid; gap: .7rem; margin-top: 1rem; }
.burbujas details { background: #fff; border: 1.5px solid #E4F2EA; border-radius: 20px; padding: .9rem 1.2rem;
                    transition: border-color .2s ease, box-shadow .2s ease; }
.burbujas details[open] { border-color: #8EDBB4; box-shadow: 0 6px 18px rgba(23, 166, 114, .10); }
.burbujas summary { cursor: pointer; font-weight: 700; color: #16241D; list-style: none; display: flex;
                    align-items: center; gap: .6rem; }
.burbujas summary::-webkit-details-marker { display: none; }
.burbujas summary .ms { color: #17A672; }
.burbujas summary::after { content: "+"; margin-left: auto; font-size: 1.3rem; color: #17A672; transition: transform .2s; }
.burbujas details[open] summary::after { transform: rotate(45deg); }
.burbujas p { margin: .6rem 0 0; color: #3E5248; }

/* Aviso de audio no válido */
.aviso { display: flex; align-items: center; gap: 1rem; background: #fff; border: 1.5px solid #16241D;
         border-radius: 20px; padding: 1rem 1.2rem; margin-bottom: 1rem; }
.aviso .icono { flex: none; width: 44px; height: 44px; border-radius: 50%; background: #16241D; color: #fff;
                display: flex; align-items: center; justify-content: center; }
.aviso .icono .ms { font-size: 26px; }
.aviso b { display: block; margin-bottom: .15rem; }
.intentos { color: #62716A; font-size: .85rem; margin: -.3rem 0 .6rem; }
.intentos .puntos span { width: 9px; height: 9px; }

/* Pasos de la sesión */
.pasos { display: flex; gap: .4rem; margin-bottom: 1rem; }
.paso { flex: 1; height: 6px; border-radius: 999px; background: #E4F2EA; }
.paso.hecho { background: #17A672; } .paso.actual { background: #8EDBB4; }
.pregunta { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 2rem; line-height: 1.15;
            margin: .2rem 0 1rem; color: #16241D; letter-spacing: -0.02em; }
.eti { color: #62716A; font-size: .85rem; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; }

/* Resultado: tarjetas por medida con tu rango habitual */
.rejilla { display: grid; grid-template-columns: 1fr 1fr; gap: .9rem; margin: .8rem 0 1.2rem; }
.medida .nombre { color: #62716A; font-weight: 700; font-size: .9rem; display: flex; align-items: center; gap: .35rem; }
.medida .nombre .ms { color: #17A672; font-size: 20px; }
.medida .valor { font-family: 'Bricolage Grotesque', sans-serif; font-size: 2rem; font-weight: 800; color: #16241D; }
.medida .valor small { font-family: 'DM Sans', sans-serif; font-size: .9rem; color: #62716A; font-weight: 500; }
.medida .que { color: #62716A; font-size: .85rem; margin-top: .2rem; }
.medida.destaca { border: 1.5px solid #F7B9AE; background: #FFF8F6; }
.rango { position: relative; height: 10px; border-radius: 999px; background: #EAF7F0; margin: .9rem 0 .35rem; }
.rango .banda { position: absolute; top: 0; bottom: 0; border-radius: 999px; background: #B5E6CB; }
.rango .punto { position: absolute; top: 50%; width: 16px; height: 16px; border-radius: 50%; transform: translate(-50%, -50%);
                background: #17A672; border: 3px solid #fff; box-shadow: 0 1px 4px rgba(0,0,0,.25); }
.medida.destaca .rango .punto { background: #F0644E; }
.medida .pie { color: #8A9891; font-size: .8rem; }
.resumen { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; font-size: 1.25rem; line-height: 1.4; }

/* Historial: cifras grandes y titular de la medida */
.cifras { display: grid; grid-template-columns: repeat(3, 1fr); gap: .8rem; margin: .4rem 0 1rem; }
.cifra { text-align: center; padding: 1rem .6rem; }
.cifra .num { font-family: 'Bricolage Grotesque', sans-serif; font-size: 2.1rem; font-weight: 800; color: #16241D; line-height: 1; }
.cifra .txt { color: #62716A; font-size: .85rem; margin-top: .3rem; }
.cifra.fuego .num { color: #E8553D; }
.titular { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 1.5rem; line-height: 1.2; color: #16241D; }
.titular em { font-style: normal; color: #0E7A54; }
.explica { color: #62716A; margin: .3rem 0 .2rem; }
.leyenda { display: flex; gap: 1.2rem; flex-wrap: wrap; color: #62716A; font-size: .82rem; margin-top: -.3rem; }
.leyenda i { display: inline-block; width: 12px; height: 12px; border-radius: 4px; margin-right: .35rem; vertical-align: -1px; }

/* Ajustes */
.seccion { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 1.15rem; margin: 1.4rem 0 .3rem;
           display: flex; align-items: center; gap: .45rem; color: #16241D; }
.seccion .ms { color: #17A672; }
</style>
"""

# Qué significa cada medida, en palabras de usuaria (P5, P6 y Historial)
MEDIDAS = {
    "ritmo_palabras_s": ("Ritmo", "speed", "pal/s",
                         "Palabras por segundo: lo rápido que hablas."),
    "tono_medio_hz": ("Tono", "graphic_eq", "Hz",
                      "Lo grave o agudo que suena tu voz. Más hercios = más agudo."),
    "pausa_media_s": ("Pausas", "pause_circle", "s",
                      "Lo que duran de media tus silencios mientras hablas."),
    "variacion_tono_st": ("Entonación", "multiline_chart", "st",
                          "Cuánto sube y baja tu voz (en semitonos). Más = más expresiva; menos = más plana."),
}


def aplicar() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def _e(texto) -> str:
    return html.escape(str(texto))


def icono(nombre: str) -> str:
    return f'<span class="ms">{nombre}</span>'


def hero(fecha: str, titulo: str, chips: list[tuple[str, str]] = ()) -> None:
    """Cabecera de Inicio. chips = [(texto, clase), …]"""
    chips_html = "".join(f'<span class="chip {c}">{t}</span>' for t, c in chips)
    st.markdown(
        f'<div class="tarjeta hero"><div class="fecha">{_e(fecha)}</div>'
        f'<h1>{_e(titulo)}</h1><div class="chips">{chips_html}</div></div>',
        unsafe_allow_html=True,
    )


def portada(titulo: str, lema: str) -> None:
    """Cabecera grande y centrada de la Bienvenida."""
    st.markdown(
        f'<div class="tarjeta hero grande"><h1>{_e(titulo)}</h1><div class="lema">{_e(lema)}</div></div>',
        unsafe_allow_html=True,
    )


def burbujas(items: list[tuple[str, str, str]]) -> None:
    """Bloques que se despliegan al pulsarlos: [(icono, título, texto_html), …]"""
    piezas = "".join(
        f'<details><summary>{icono(i)}{_e(t)}</summary><p>{texto}</p></details>' for i, t, texto in items
    )
    st.markdown(f'<div class="burbujas">{piezas}</div>', unsafe_allow_html=True)


def escribiendo(texto: str) -> str:
    """Texto que aparece letra a letra, como si se estuviera escribiendo."""
    return f'<span class="escribe">{_e(texto)}</span>'


def puntos(hechos: int, total: int) -> str:
    return '<span class="puntos">' + "".join(
        f'<span class="{"on" if i < hechos else ""}"></span>' for i in range(total)
    ) + "</span>"


def pasos(actual: int, total: int) -> None:
    """Barra de progreso de la sesión: pregunta 1, pregunta 2, nota libre."""
    celdas = "".join(
        f'<div class="paso {"hecho" if i < actual else "actual" if i == actual else ""}"></div>'
        for i in range(total)
    )
    st.markdown(f'<div class="pasos">{celdas}</div>', unsafe_allow_html=True)


def pregunta(etiqueta: str, texto: str) -> None:
    st.markdown(f'<div class="eti">{_e(etiqueta)}</div><div class="pregunta">{_e(texto)}</div>',
                unsafe_allow_html=True)


def aviso(titulo: str, motivos: list[str]) -> None:
    """P9a · el audio no sirve: icono centrado, en blanco y negro."""
    st.markdown(
        f'<div class="aviso"><div class="icono">{icono("hearing_disabled")}</div>'
        f'<div><b>{_e(titulo)}</b>{"<br>".join(_e(m) for m in motivos)}</div></div>',
        unsafe_allow_html=True,
    )


def intentos(usados: int, total: int) -> None:
    quedan = total - usados
    st.markdown(f'<div class="intentos">{puntos(usados, total)} Te queda {quedan} '
                f'{"intento" if quedan == 1 else "intentos"} para esta pregunta</div>',
                unsafe_allow_html=True)


def _posicion(valor: float, minimo: float, maximo: float) -> float:
    return max(3.0, min(97.0, (valor - minimo) / (maximo - minimo) * 100)) if maximo > minimo else 50.0


def rango_habitual(media: float, desviacion: float) -> tuple[float, float]:
    """Zona en la que una medida NO destaca (ver baseline.comparar).

    Destaca solo si se aleja más de UMBRAL_PCT % de la media Y más de UMBRAL_Z
    desviaciones; así que no destaca mientras esté dentro del margen más amplio.
    Dibujar este rango garantiza que "dentro de la banda" = "lo habitual".
    """
    margen = max(abs(media) * config.UMBRAL_PCT / 100, config.UMBRAL_Z * desviacion)
    return media - margen, media + margen


def _cabeza_medida(clave: str, valor: float) -> str:
    nombre, ic, unidad, que = MEDIDAS[clave]
    dec = 0 if unidad == "Hz" else 2
    return (f'<div class="nombre">{icono(ic)}{_e(nombre)}</div>'
            f'<div class="valor">{valor:.{dec}f} <small>{_e(unidad)}</small></div>'
            f'<div class="que">{_e(que)}</div>')


def tarjetas_comparacion(comparaciones) -> None:
    """Una tarjeta por medida: valor de hoy, qué significa, cambio y tu rango habitual.

    La banda verde es tu rango habitual; el punto es hoy.
    Si destaca, la tarjeta y el punto se vuelven coral.
    """
    piezas = []
    for c in comparaciones:
        dec = 0 if c.unidad == "Hz" else 2
        bajo, alto = rango_habitual(c.media, c.desviacion)
        margen = max(alto - c.media, abs(c.valor - c.media)) * 1.6
        minimo, maximo = c.media - margen, c.media + margen
        izq, der = _posicion(bajo, minimo, maximo), _posicion(alto, minimo, maximo)
        flecha = "↑" if c.pct > 0 else "↓"
        if c.destaca:
            chip = f'<span class="chip coral">{flecha} {abs(c.pct):.0f} %</span>'
        elif round(c.pct) == 0:
            chip = '<span class="chip verde">≈ lo habitual</span>'
        else:
            chip = f'<span class="chip verde">≈ lo habitual ({c.pct:+.0f} %)</span>'
        piezas.append(
            f'<div class="tarjeta medida {"destaca" if c.destaca else ""}">'
            f'{_cabeza_medida(c.metrica, c.valor)}<div style="margin-top:.5rem">{chip}</div>'
            f'<div class="rango"><div class="banda" style="left:{izq:.0f}%;width:{der - izq:.0f}%"></div>'
            f'<div class="punto" style="left:{_posicion(c.valor, minimo, maximo):.0f}%"></div></div>'
            f'<div class="pie">Tu media: {c.media:.{dec}f} {_e(c.unidad)}</div></div>'
        )
    st.markdown(f'<div class="rejilla">{"".join(piezas)}</div>', unsafe_allow_html=True)


def tarjetas_simples(prosodia: dict) -> None:
    """Tarjetas sin comparación (calibración): valor de hoy y qué significa."""
    piezas = "".join(
        f'<div class="tarjeta medida">{_cabeza_medida(clave, prosodia[clave])}</div>'
        for clave in MEDIDAS
    )
    st.markdown(f'<div class="rejilla">{piezas}</div>', unsafe_allow_html=True)


def cifras(datos: list[tuple[str, str, str]]) -> None:
    """Fila de cifras grandes: [(número, texto, clase), …]"""
    piezas = "".join(f'<div class="tarjeta cifra {c}"><div class="num">{_e(n)}</div>'
                     f'<div class="txt">{_e(t)}</div></div>' for n, t, c in datos)
    st.markdown(f'<div class="cifras">{piezas}</div>', unsafe_allow_html=True)


def seccion(ic: str, titulo: str) -> None:
    st.markdown(f'<div class="seccion">{icono(ic)}{_e(titulo)}</div>', unsafe_allow_html=True)


def tarjeta(contenido_html: str, clase: str = "") -> None:
    st.markdown(f'<div class="tarjeta {clase}">{contenido_html}</div>', unsafe_allow_html=True)
