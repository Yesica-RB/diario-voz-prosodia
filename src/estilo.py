"""Estilo visual de la app: paleta, tipografía y componentes en HTML.

Paleta "diario": fondo crema, violeta como color principal y coral solo
para lo que destaca, de modo que el color tenga significado.
"""

import html

import streamlit as st

from src import config

VIOLETA, CORAL, VERDE = "#6A4FDB", "#F0644E", "#2E9E7A"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=DM+Sans:wght@400;500;700&display=swap');

html, body, p, li, label, button, input, textarea, .stMarkdown, [data-testid="stWidgetLabel"] { font-family: 'DM Sans', sans-serif; }
h1, h2, h3, .serif, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
[data-testid="stHeading"] h1, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3 {
  font-family: 'Fraunces', Georgia, serif !important; letter-spacing: -0.01em; color: #2A2438; }
h1 { font-weight: 700 !important; }
.block-container { max-width: 780px; padding-top: 2.2rem; padding-bottom: 4rem; }
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer, [data-testid="stToolbar"] { display: none; }

/* Botones: redondeados, con un pequeño "salto" al pasar el ratón */
.stButton > button, .stDownloadButton > button {
  border-radius: 999px; padding: 0.55rem 1.3rem; font-weight: 600;
  border: 1.5px solid #E2DAF5; background: #FFFFFF; color: #2A2438;
  transition: transform .12s ease, box-shadow .2s ease, border-color .2s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  transform: translateY(-1px); border-color: #6A4FDB; color: #6A4FDB;
  box-shadow: 0 6px 16px rgba(106, 79, 219, .15);
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #6A4FDB 0%, #8C6CFF 100%); color: #fff; border: none;
}
.stButton > button[kind="primary"]:hover { color: #fff; box-shadow: 0 8px 22px rgba(106, 79, 219, .35); }

/* Botón grande de grabar (Inicio) */
.st-key-cta .stButton > button {
  height: 120px; border-radius: 28px; box-shadow: 0 10px 30px rgba(106, 79, 219, .28);
}
.st-key-cta .stButton > button p { font-size: 1.5rem !important; font-weight: 700; }

/* Grabadora */
[data-testid="stAudioInput"] > div { border-radius: 20px; border: 1.5px solid #E2DAF5; background: #fff; }

/* Tarjetas */
.tarjeta { background: #fff; border: 1px solid #EDE6F7; border-radius: 22px; padding: 1.2rem 1.4rem;
           box-shadow: 0 4px 18px rgba(42, 36, 56, .05); }
.hero { background: linear-gradient(135deg, #EFE9FF 0%, #FFF1EC 100%); border: none; padding: 1.6rem 1.8rem; }
.hero .fecha { color: #6E6780; font-size: .9rem; }
.hero h1 { margin: .2rem 0 .4rem; font-size: 2.2rem !important; font-family: 'Fraunces', Georgia, serif !important; }
.chips { display: flex; gap: .5rem; flex-wrap: wrap; margin-top: .6rem; }
.chip { display: inline-flex; align-items: center; gap: .35rem; padding: .25rem .75rem; border-radius: 999px;
        background: #F1ECF9; font-size: .85rem; font-weight: 600; color: #4B4360; }
.hero .chip { background: #fff; }
.chip.coral { background: #FFE6E1; color: #B3392A; }
.chip.verde { background: #DDF3EC; color: #1F6E55; }
.puntos span { display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 6px; background: #E2DAF5; }
.puntos span.on { background: #6A4FDB; }

/* Pasos de la sesión */
.pasos { display: flex; gap: .4rem; margin-bottom: 1rem; }
.paso { flex: 1; height: 6px; border-radius: 999px; background: #E9E2F6; }
.paso.hecho { background: #6A4FDB; } .paso.actual { background: #B9A7F5; }
.pregunta { font-family: 'Fraunces', serif; font-size: 2rem; line-height: 1.2; margin: .2rem 0 1rem; color: #2A2438; }
.eti { color: #6E6780; font-size: .85rem; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; }

/* Resultado: tarjetas por medida con tu rango habitual */
.rejilla { display: grid; grid-template-columns: 1fr 1fr; gap: .9rem; margin: .8rem 0 1.2rem; }
.medida .nombre { color: #6E6780; font-weight: 600; font-size: .9rem; }
.medida .valor { font-family: 'Fraunces', serif; font-size: 2rem; font-weight: 700; color: #2A2438; }
.medida .valor small { font-family: 'DM Sans', sans-serif; font-size: .9rem; color: #6E6780; font-weight: 500; }
.medida.destaca { border: 1.5px solid #F7B9AE; background: #FFF8F6; }
.rango { position: relative; height: 10px; border-radius: 999px; background: #F1ECF9; margin: .9rem 0 .35rem; }
.rango .banda { position: absolute; top: 0; bottom: 0; border-radius: 999px; background: #D8CCFA; }
.rango .punto { position: absolute; top: 50%; width: 16px; height: 16px; border-radius: 50%; transform: translate(-50%, -50%);
                background: #6A4FDB; border: 3px solid #fff; box-shadow: 0 1px 4px rgba(0,0,0,.25); }
.medida.destaca .rango .punto { background: #F0644E; }
.medida .pie { color: #8A8399; font-size: .8rem; }
.resumen { font-family: 'Fraunces', serif; font-size: 1.25rem; line-height: 1.45; }
</style>
"""


def aplicar() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def _e(texto) -> str:
    return html.escape(str(texto))


def hero(fecha: str, titulo: str, chips: list[tuple[str, str]] = ()) -> None:
    """Cabecera grande de Inicio. chips = [(texto, clase), …]"""
    chips_html = "".join(f'<span class="chip {c}">{_e(t)}</span>' for t, c in chips)
    st.markdown(
        f'<div class="tarjeta hero"><div class="fecha">{_e(fecha)}</div>'
        f'<h1>{_e(titulo)}</h1><div class="chips">{chips_html}</div></div>',
        unsafe_allow_html=True,
    )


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


def tarjetas_comparacion(comparaciones) -> None:
    """Una tarjeta por medida: valor de hoy, cambio y dónde cae en tu rango habitual.

    La banda violeta es tu rango habitual; el punto es hoy.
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
            f'<div class="nombre">{_e(c.nombre)}</div>'
            f'<div class="valor">{c.valor:.{dec}f} <small>{_e(c.unidad)}</small></div>{chip}'
            f'<div class="rango"><div class="banda" style="left:{izq:.0f}%;width:{der - izq:.0f}%"></div>'
            f'<div class="punto" style="left:{_posicion(c.valor, minimo, maximo):.0f}%"></div></div>'
            f'<div class="pie">Tu media: {c.media:.{dec}f} {_e(c.unidad)}</div></div>'
        )
    st.markdown(f'<div class="rejilla">{"".join(piezas)}</div>', unsafe_allow_html=True)


def tarjetas_simples(datos: list[tuple[str, str, str]]) -> None:
    """Tarjetas sin comparación (calibración): [(nombre, valor, unidad), …]"""
    piezas = "".join(
        f'<div class="tarjeta medida"><div class="nombre">{_e(n)}</div>'
        f'<div class="valor">{_e(v)} <small>{_e(u)}</small></div></div>'
        for n, v, u in datos
    )
    st.markdown(f'<div class="rejilla">{piezas}</div>', unsafe_allow_html=True)


def tarjeta(contenido_html: str, clase: str = "") -> None:
    st.markdown(f'<div class="tarjeta {clase}">{contenido_html}</div>', unsafe_allow_html=True)
