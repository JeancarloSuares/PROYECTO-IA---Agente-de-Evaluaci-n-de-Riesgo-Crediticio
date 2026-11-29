"""Interfaz Gradio del agente de riesgo crediticio.

Flujo: texto -> Ollama extrae variables -> revisión del JSON
       -> API FastAPI /predict -> regla de decisión + justificación.
"""
import json
import os

import gradio as gr
import requests

from ollama_service import clean_input, make_decision

# En Docker, la API corre en el servicio "api"; en local, en 127.0.0.1
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/predict")

# ---------- plantilla y ejemplos precargados ----------
ETIQUETAS = [
    "edad", "estado civil", "numero de dependientes económicos", "nivel educativo",
    "tipo de empleo", "años de antiguedad laboral", "tipo de vivienda", "ingreso mensual",
    "monto del prestamo", "plazo en meses", "tasa de interes anual", "cuota mensual",
    "score crediticio", "numero de lineas de credito", "utilizacion de credito",
    "deuda vigente", "ratio deuda-ingreso", "ratio prestamo-ingreso anual",
    "pagos atrasados en los ultimos 12 meses", "consultas de credito en los ultimos 6 meses",
    "meses de historial crediticio", "tiene cuenta de ahorro (1 si tiene, 0 si no)",
    "proposito del prestamo",
]


def _formato(valores):
    return "\n".join(f"{i}. {e}: {v}" for i, (e, v) in enumerate(zip(ETIQUETAS, valores), 1))


PLANTILLA = _formato([""] * len(ETIQUETAS))

EJ_1 = """Tengo 51 años, soy casado y tengo 0 dependientes. Mi nivel educativo es técnico y trabajo como empleado con 7.1 años de antigüedad laboral. Vivo en casa alquilada y mi ingreso mensual es de 1816.54. Solicito un préstamo de consumo por 12430 a un plazo de 36 meses, con tasa de interés anual de 8.51 y cuota mensual de 392.44. Mi score crediticio es 741, tengo 2 líneas de crédito, mi utilización de crédito es 0.103 y mi deuda vigente es 87.12. Mi ratio deuda-ingreso es 0.217 y mi ratio préstamo-ingreso anual es 0.57. En los últimos 12 meses tuve 1 pago atrasado, en los últimos 6 meses tuve 2 consultas de crédito y tengo 208 meses de historial crediticio. No tengo cuenta de ahorro (0)."""
EJ_2 = """Soy jubilado, tengo 51 años, estoy casado y tengo 1 dependiente. Mi nivel educativo es posgrado y llevo 5.9 años de antigüedad laboral. Vivo en casa propia y mi ingreso mensual es de 1985.65. Quiero un préstamo para consolidación de deuda por 26730 a un plazo de 60 meses, con tasa de interés anual de 13.34 y cuota mensual de 612.85. Mi score crediticio es 683, tengo 9 líneas de crédito, mi utilización de crédito es 0.508 y mi deuda vigente es 1044.57. Mi ratio deuda-ingreso es 0.323 y mi ratio préstamo-ingreso anual es 1.122. En los últimos 12 meses tuve 0 pagos atrasados, en los últimos 6 meses tuve 5 consultas de crédito y tengo 200 meses de historial crediticio. Sí tengo cuenta de ahorro (1)."""
EJ_3 = """Tengo 30 años, soy soltero y tengo 0 dependientes. Mi nivel educativo es técnico y trabajo como empresario con 4.8 años de antigüedad laboral. Vivo con mi familia y mi ingreso mensual es de 1030.89. Pido un préstamo de consumo por 2660 a un plazo de 60 meses, con tasa de interés anual de 15.26 y cuota mensual de 63.64. Mi score crediticio es 517, tengo 5 líneas de crédito, mi utilización de crédito es 0.542 y mi deuda vigente es 1317.77. Mi ratio deuda-ingreso es 0.097 y mi ratio préstamo-ingreso anual es 0.215. En los últimos 12 meses tuve 0 pagos atrasados, en los últimos 6 meses tuve 1 consulta de crédito y tengo 82 meses de historial crediticio. No tengo cuenta de ahorro (0)."""


# ---------- lógica ----------
def extract(texto):
    """Paso 1 -> 2: Ollama convierte el texto en un JSON editable."""
    if not texto.strip():
        raise gr.Error("Escribe o pega los datos del solicitante.")
    try:
        datos = clean_input(texto)
    except requests.ConnectionError:
        raise gr.Error("No se pudo conectar con Ollama. ¿Está corriendo (ollama serve)?")
    except requests.HTTPError as e:
        raise gr.Error(f"Ollama respondió con error {e.response.status_code}: {e.response.text}")
    except requests.RequestException:
        raise gr.Error("Ollama no respondió a tiempo.")
    except ValueError:
        raise gr.Error("Ollama devolvió una respuesta inválida. Prueba 'Volver a extraer'.")

    return json.dumps(datos, indent=2, ensure_ascii=False), gr.Tab(interactive=True), gr.Tabs(selected="step2")


def confirm(editor):
    """Paso 2 -> 3: valida el JSON revisado por el usuario."""
    try:
        features = json.loads(editor)
    except json.JSONDecodeError as e:
        raise gr.Error(f"El JSON no es válido: {e}")

    faltantes = [k for k, v in features.items() if v is None]
    if faltantes:
        raise gr.Error(f"Faltan datos: {', '.join(faltantes)}")

    return features, features, gr.Tab(interactive=True), gr.Tabs(selected="step3")


def predict(features):
    """Paso 3: consulta la API y devuelve (decisión con justificación, respuesta cruda)."""
    try:
        resp = requests.post(API_URL, json=features, timeout=30)
        resp.raise_for_status()
        prediction = resp.json()
        return make_decision(prediction, features), prediction
    except requests.Timeout:
        return " La API tardó demasiado en responder (timeout).", None
    except requests.ConnectionError:
        return " No se pudo conectar con la API. ¿Está corriendo?", None
    except requests.HTTPError as e:
        return f" La API rechazó los datos ({e.response.status_code}): {e.response.text}", None
    except Exception as e:
        return f" Error inesperado: {e}", None


# ---------- diseño: negro y celeste ----------
CSS = """
.fixed-box { height: 250px; overflow-y: auto; }
.gradio-container { width: min(920px, 94vw) !important; margin: auto; }
.hero { padding: 24px 28px; border: 1px solid #244458; border-radius: 18px; background: linear-gradient(135deg, #101c28, #0d131b 72%); margin: 10px 0 22px; }
.hero h1 { color: #7dd3fc !important; margin-bottom: 8px; }
.hero p { color: #c2d5e3; font-size: 1.05rem; }
.section-note { color: #a9bdce; }
button.primary { box-shadow: 0 0 16px rgba(56, 189, 248, 0.24); }
button[role="tab"] { border-radius: 10px !important; }
button[role="tab"][aria-selected="true"] { color: #7dd3fc !important; border-color: #38bdf8 !important; background: #122333 !important; }
@media (max-width: 640px) { .hero { padding: 18px; } .gradio-container { width: 96vw !important; } }
"""

TEMA = gr.themes.Base(primary_hue="sky", neutral_hue="slate").set(
    body_background_fill_dark="#080d13",
    background_fill_primary_dark="#0d141c",
    background_fill_secondary_dark="#141e29",
    block_background_fill_dark="#111a24",
    block_border_color_dark="#293b4d",
    input_background_fill_dark="#0b121a",
    button_primary_background_fill_dark="#38bdf8",
    button_primary_background_fill_hover_dark="#7dd3fc",
    button_primary_text_color_dark="#000000",
    button_secondary_background_fill_dark="#1c2b3a",
    button_secondary_text_color_dark="#bae6fd",
)

FORZAR_OSCURO = "() => { document.body.classList.add('dark'); }"


# ---------- interfaz ----------
with gr.Blocks(title="Riesgo crediticio", 
               css=CSS, theme=TEMA, js=FORZAR_OSCURO, 
               elem_classes=["notranslate"],
               head='<meta name="google" content="notranslate">') as demo:
    gr.Markdown(
        "# Evalúa tu solicitud de crédito con claridad\n"
        "Describe tu situación y los detalles del préstamo que necesitas. Revisaremos la información paso a paso: podrás comprobar y corregir los datos antes de continuar, y al final recibirás una decisión acompañada de una explicación sencilla sobre los factores que influyeron en la evaluación.",
        elem_classes=["hero"],
    )
    features_state = gr.State({})

    with gr.Tabs(selected="step1") as tabs:

        with gr.Tab("1 · Solicitud", id="step1"):
            gr.Markdown("Cuéntanos sobre la solicitud con tus propias palabras o carga un ejemplo.", elem_classes=["section-note"])
            with gr.Row():
                btn_plantilla = gr.Button("Usar plantilla", size="sm", scale=0)
            user_input = gr.Textbox(label="Información de la solicitud", placeholder="Incluye ingresos, monto solicitado, plazo y antecedentes crediticios…", lines=9, max_lines=14)
            btn_extraer = gr.Button("Continuar con la revisión", variant="primary")
            gr.Examples(
                examples=[[EJ_1], [EJ_2], [EJ_3]],
                example_labels=["Ejemplo 1", "Ejemplo 2", "Ejemplo 3"],
                inputs=user_input,
            )

        with gr.Tab("2 · Revisar", id="step2", interactive=False) as tab2:
            gr.Markdown("Comprueba que la información se haya interpretado correctamente. Puedes corregir cualquier dato antes de continuar.", elem_classes=["section-note"])
            editor = gr.Code(label="Datos identificados", language="json", interactive=True, lines=13)
            with gr.Row():
                btn_reextract = gr.Button("Volver a extraer")
                btn_confirm = gr.Button("Confirmar datos", variant="primary")

        with gr.Tab("3 · Resultado", id="step3", interactive=False) as tab3:
            gr.Markdown("La evaluación está lista. Aquí encontrarás la decisión y una explicación de los factores considerados.", elem_classes=["section-note"])
            preview = gr.JSON(label="Resumen de datos evaluados", elem_classes="fixed-box")
            btn_predecir = gr.Button("Ver resultado", variant="primary")
            gr.Markdown("## Resultado de la evaluación")
            decision_output = gr.Markdown(container=True)
            with gr.Accordion("Ver detalles del análisis", open=False):
                prediction_output = gr.JSON(elem_classes="fixed-box")

    # eventos
    btn_plantilla.click(lambda: PLANTILLA, outputs=user_input)
    btn_extraer.click(extract, user_input, [editor, tab2, tabs])
    btn_reextract.click(extract, user_input, [editor, tab2, tabs])
    btn_confirm.click(confirm, editor, [features_state, preview, tab3, tabs])
    btn_predecir.click(predict, features_state, [decision_output, prediction_output])

demo.launch(server_name="0.0.0.0", server_port=7860)
