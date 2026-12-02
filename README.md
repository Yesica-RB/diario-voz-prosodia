# Diario de voz con perfil de prosodia

Proyecto de **Sistemas Interactivos Inteligentes** (UIE, 4º) · Yesica Bernal

Un diario que se rellena hablando. Cada día respondes en voz alta a dos preguntas
fijas y, si quieres, añades una nota libre. La app transcribe lo que dices y mide
**cómo** lo dices: ritmo, tono, pausas y variación del tono. Después te enseña en
qué se parece o se diferencia hoy de **tu propia forma habitual de hablar**.

> La app **describe datos, no diagnostica emociones.** Nunca dice "estás triste".
> Dice cosas como "hoy has hablado más despacio de lo habitual", y eres tú quien le
> da sentido, si quieres, en la anotación del final.

---

## Cómo funciona

1. **Dos preguntas ancla, siempre las mismas** ("¿Qué es lo que más te ha ocupado
   hoy?" y "¿Cómo te gustaría que fuera mañana?"). Al ser siempre iguales, las
   respuestas de días distintos se pueden comparar. La prosodia **solo se mide en
   estas respuestas**, no en la nota libre.
2. **Validación del audio** antes de medir nada: duración mínima de voz, proporción
   de silencio, ruido de fondo (relación señal/ruido, SNR) y saturación. Si el audio
   no sirve, la app te dice por qué y te deja repetir. Si **dos intentos** fallan,
   la sesión se guarda **solo como texto** y no cuenta para tu referencia.
3. **Calibración**: las primeras 5 sesiones válidas sirven para conocerte. Durante
   ese tiempo la app no compara nada.
4. **Comparación con tu referencia**: se usa la mediana ponderada de tus últimas
   14 sesiones, dando más peso a las recientes (vida media de 7 sesiones), y la
   dispersión medida con la MAD. Una medida solo se destaca si cambia a la vez
   **al menos un 15 %** y **al menos 1,5 desviaciones** respecto a lo habitual.
   Así se evitan avisos por cambios pequeños o por ruido.
5. **Historial**: racha de días, gráfica de cada medida explicada en lenguaje
   normal y con tu rango habitual, palabras más frecuentes y lista de sesiones
   (que puedes borrar una a una).
6. **Nota libre con ruleta**: al final puedes hablar de lo que quieras o pedir una
   pregunta al azar. Las preguntas ancla no cambian nunca; la ruleta solo existe en
   la nota libre, porque ahí no se mide la voz.

### Privacidad

- **Todo se procesa en tu ordenador.** Whisper, Praat y Silero funcionan en local,
  sin enviar nada a ningún servidor.
- **El audio no se guarda.** Se analiza y se borra. Solo se guardan el texto y las
  medidas numéricas, en una base de datos SQLite local.
- Antes de empezar se pide **consentimiento**, que puedes retirar en Ajustes.
  Desde Ajustes también puedes **exportar** tus datos (JSON), **borrarlos todos** o
  **volver a calibrar** tu voz (por ejemplo, si cambias de micrófono) sin borrar el
  historial.

---

## Instalación

Requisitos: **Python 3.11** (recomendado con conda) y un micrófono.

```bash
git clone <url-del-repositorio>
cd <carpeta-del-repositorio>

conda create -n diario python=3.11 -y
conda activate diario
pip install -r requirements.txt
```

La primera vez que transcribas, `faster-whisper` descargará el modelo `small`
(unos 500 MB). Después funciona sin conexión.

## Uso

Desde la raíz del proyecto:

```bash
streamlit run src/app.py
```

Se abre en el navegador (normalmente en `http://localhost:8501`). El navegador te
pedirá permiso para usar el micrófono.

### Demo con datos de ejemplo

Para ver la comparación y el historial sin esperar 5 días, crea un historial
**sintético** (10 sesiones inventadas, no son de nadie) en una base de datos aparte:

```bash
python scripts/sembrar_demo.py
DIARIO_DB=data/demo_seed/demo.db streamlit run src/app.py
```

Tu diario real (`data/historial/diario.db`) no se toca.

### Tests

```bash
pytest
```

---

## Experimentos de evaluación

Están en `experimentos/` y miden si el sistema avisa cuando debe y si se calla
cuando no hay nada.

1. **Grabar las muestras**: el mismo texto leído 8-10 veces, en momentos distintos.
   ```bash
   streamlit run experimentos/grabar_muestras.py
   ```
   Se guardan en `data/experimentos/`, que no se sube a git.
2. **Sensibilidad y falsas alarmas**:
   ```bash
   python experimentos/sensibilidad.py
   ```
   Cada grabación se compara con una referencia hecha con **las demás** (deja uno
   fuera). Después se modifica en cantidades conocidas con Praat (más lenta: 10–30 %;
   tono más agudo: 5–25 %) para ver a partir de qué cambio avisa la app. También se
   prueba con música de fondo al 5, 10 y 15 %, para comparar la detección de voz por
   energía con Silero.
3. **Qué modelo de Whisper usar** (`tiny`, `base` o `small`): tasa de error por
   palabra (WER) y tiempo de proceso.
   ```bash
   python experimentos/comparar_whisper.py
   ```

Los resultados (tablas CSV y gráficas PNG) quedan en `experimentos/resultados/`.

---

## Estructura

```
src/
  app.py             punto de entrada: decide qué pantalla se muestra
  pantallas.py       cada pantalla de la interfaz
  estilo.py          estilos y componentes visuales
  sesion.py          flujo de una sesión: procesar, combinar, cerrar
  transcripcion.py   voz a texto (faster-whisper)
  prosodia.py        medidas de ritmo, tono y pausas (Praat + Silero VAD)
  validacion.py      decide si un audio es válido y explica por qué no
  baseline.py        referencia personal y comparación
  almacenamiento.py  SQLite, consentimiento, exportar y borrar
  config.py          todos los umbrales y parámetros en un solo sitio
scripts/
  sembrar_demo.py    historial sintético para la demo
experimentos/        evaluación (ver arriba)
tests/               pruebas automáticas (pytest)
```

Todos los umbrales (validación, calibración, cuándo destacar un cambio…) están en
`src/config.py`, para poder ajustarlos sin tocar la lógica.

## Tecnologías

| Para | Uso |
|---|---|
| Interfaz | Streamlit (`st.audio_input`), Altair para las gráficas |
| Transcripción | faster-whisper, modelo `small`, en CPU (int8) |
| Detección de voz | Silero VAD (con energía como alternativa) |
| Tono | Praat vía `praat-parselmouth` |
| Audio | librosa, soundfile |
| Datos | SQLite, pandas |

## Limitaciones conocidas

- Las medidas dependen del micrófono y del entorno: conviene grabar siempre en
  condiciones parecidas.
- Con música de fondo baja (≈5 %) todavía aparecen algunas falsas alarmas que la
  validación de ruido no llega a filtrar.
- La referencia es personal: hasta tener 5 sesiones válidas no hay comparación, y
  un cambio de hábitos (otro micro, otra habitación) tarda unas sesiones en
  absorberse.
- No es una herramienta clínica ni detecta emociones.
