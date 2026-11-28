"""Servicio de LLM (Groq en la nube, Ollama local como respaldo): extracción y justificación."""
import json
import os

import requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
MODELO = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
# En servidores pequeños (EC2 1 GB) poner USE_OLLAMA=0 para no caer a Ollama local
USAR_OLLAMA = os.getenv("USE_OLLAMA", "1") == "1"

# las 23 variables que exige la API (en el mismo orden del dataset)
CAMPOS = [
    "edad", "estado_civil", "dependientes", "nivel_educacion", "tipo_empleo",
    "antiguedad_laboral_anios", "tipo_vivienda", "ingreso_mensual", "monto_prestamo",
    "plazo_meses", "tasa_interes_anual", "cuota_mensual", "score_crediticio",
    "num_lineas_credito", "utilizacion_credito", "deuda_vigente", "ratio_deuda_ingreso",
    "ratio_prestamo_ingreso_anual", "pagos_atrasados_12m", "consultas_credito_6m",
    "historial_crediticio_meses", "tiene_cuenta_ahorro", "proposito_prestamo",
]


def clean_input(user_input):
    """Convierte el texto del solicitante en un dict con las 23 variables."""
    plantilla_json = json.dumps({k: None for k in CAMPOS}, indent=4)

    prompt = f"""
Tu tarea es extraer información de una solicitud de crédito.

Debes identificar los valores correspondientes a las variables
del JSON que aparece al final.

REGLAS IMPORTANTES:
1. Utiliza exactamente los nombres de las variables del JSON.
2. No cambies, traduzcas ni renombres las claves.
3. Extrae los valores que aparecen explícitamente en el texto.
4. No inventes información.
5. No coloques null si el dato aparece en el texto.
6. Si el dato no aparece, utiliza null.
7. Los números deben ser valores numéricos, no cadenas de texto.
8. Devuelve exclusivamente el JSON.

VALORES PERMITIDOS (usa exactamente estas palabras):
- estado_civil: Soltero, Casado, Divorciado, Viudo
- nivel_educacion: Secundaria, Técnico, Universitario, Posgrado
- tipo_empleo: Empleado, Independiente, Empresario, Jubilado, Desempleado
- tipo_vivienda: Propia, Alquilada, Familiar, Hipotecada
- proposito_prestamo: Vivienda, Vehículo, Negocio, Educación, Consumo, Consolidación de deuda
- tiene_cuenta_ahorro: 1 si tiene cuenta de ahorro, 0 si no tiene
- dependientes: número entero ("no tengo dependientes" = 0)

EJEMPLOS DE INTERPRETACIÓN:
- "soy casado" -> "estado_civil": "Casado"
- "vivo en casa alquilada" -> "tipo_vivienda": "Alquilada"
- "soy técnico" -> "nivel_educacion": "Técnico"
- "soy empleado" -> "tipo_empleo": "Empleado"
- "vivo con mi familia" -> "tipo_vivienda": "Familiar"
- "vivo en casa propia" -> "tipo_vivienda": "Propia"
- "soy empresario" o "trabajo como empresario" -> "tipo_empleo": "Empresario"
- "soy jubilado" -> "tipo_empleo": "Jubilado"
- "trabajo por cuenta propia" -> "tipo_empleo": "Independiente"
- "tuve 0 pagos atrasados en los últimos 12 meses" -> "pagos_atrasados_12m": 0
- "tuve 2 consultas de crédito en los últimos 6 meses" -> "consultas_credito_6m": 2
- "préstamo para vehículo" o "para comprar un carro" -> "proposito_prestamo": "Vehículo"
- "préstamo de consumo" -> "proposito_prestamo": "Consumo"
- "préstamo para consolidación de deuda" -> "proposito_prestamo": "Consolidación de deuda"
- "préstamo para vivienda" o "para comprar una casa" -> "proposito_prestamo": "Vivienda"
- "préstamo para mi negocio" -> "proposito_prestamo": "Negocio"
- "préstamo para estudios" -> "proposito_prestamo": "Educación"

TEXTO DEL USUARIO:
{user_input}

JSON:
{plantilla_json}
"""

    if GROQ_API_KEY:
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": GROQ_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0,
                    "reasoning_effort": "low",
                    "response_format": {"type": "json_object"}
                },
                timeout=20
            )
            resp.raise_for_status()
            datos = json.loads(resp.json()["choices"][0]["message"]["content"])
            if not isinstance(datos, dict):
                raise ValueError("Groq no devolvió un objeto JSON")
            return {k: datos.get(k) for k in CAMPOS}
        except Exception as e:
            print(f"Error con Groq API: {e}", flush=True)
            if not USAR_OLLAMA:
                raise RuntimeError(f"Groq no respondió ({e}). Revisa GROQ_API_KEY y GROQ_MODEL.")

    if not USAR_OLLAMA:
        raise RuntimeError("Falta GROQ_API_KEY en el .env del servidor.")

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": MODELO,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
        },
        timeout=300,
    )
    response.raise_for_status()

    texto = response.json().get("response", "")
    if not texto.strip():
        raise ValueError("Ollama devolvió una respuesta vacía")

    datos = json.loads(texto)
    if not isinstance(datos, dict):
        raise ValueError("Ollama no devolvió un objeto JSON")

    # garantiza las 23 llaves: las que falten quedan en null y se ven en el paso 2
    return {k: datos.get(k) for k in CAMPOS}


# código de riesgo -> (decisión, nivel, recomendación fija, instrucción extra para el LLM)
DECISIONES = {
    2: ("Rechazar solicitud y recomendar educación financiera", "alto",
        "Se recomienda educación financiera: reducir el uso de las líneas de crédito, "
        "mantener los pagos al día, evitar nuevas consultas de crédito y construir un historial sólido "
        "antes de volver a solicitar.",
        "Incluye 2 consejos breves y generales de educación financiera."),
    1: ("Solicitar documentación adicional y evaluar nuevamente", "medio",
        "Se solicita documentación adicional (comprobantes de ingresos, estados de cuenta y "
        "referencias) y la solicitud se evaluará nuevamente.",
        "Di que se necesita documentación adicional y que se reevaluará."),
    0: ("Aprobar solicitud con condiciones estándar", "bajo",
        "La solicitud se aprueba con las condiciones estándar del producto.",
        "Di que se aprueba con condiciones estándar, sin inventar condiciones."),
}

# frases que contradicen la decisión: si el LLM las usa, se descarta su texto
CONTRADICCIONES = {
    0: ["rechaz", "no aprob", "no se aprueba", "no consideramos", "no es posible aprobar"],
    1: ["se aprueba", "aprobamos", "rechaz"],
    2: ["se aprueba", "aprobamos", "fue aprobada", "ha sido aprobada", "aprueba la solicitud"],
}

# frases típicas de rechazo o salida de personaje del LLM (en cualquier nivel de riesgo)
RECHAZOS_LLM = ["lo siento", "no puedo", "no puedo cumplir", "como modelo", "como ia", "como asistente"]

# variables categóricas que la API convierte a columnas One-Hot (p. ej. tipo_empleo_Desempleado)
PREFIJOS_DUMMY = ("estado_civil", "nivel_educacion", "tipo_empleo", "tipo_vivienda", "proposito_prestamo")


def _describir(variable, features):
    """Nombre legible + valor real del cliente. tipo_empleo_Desempleado -> 'tipo empleo (Empleado)'."""
    base = variable
    for p in PREFIJOS_DUMMY:
        if variable.startswith(p + "_"):
            base = p
            break
    etiqueta = base.replace("_", " ")
    if features and base in features:
        return f"{etiqueta} ({features[base]})"
    return etiqueta


def _num(features, clave):
    """Valor numérico de una variable del solicitante (None si no es convertible)."""
    try:
        return float(features[clave])
    except (KeyError, TypeError, ValueError):
        return None


def _observaciones(features):
    """Puntos de atención concretos según los datos del solicitante (reglas simples)."""
    if not features:
        return []
    f = lambda k: _num(features, k)
    obs = []
    if f("score_crediticio") is not None and f("score_crediticio") < 600:
        obs.append(f"score crediticio bajo ({f('score_crediticio'):.0f})")
    if f("utilizacion_credito") is not None and f("utilizacion_credito") > 0.5:
        obs.append(f"alta utilización del crédito ({f('utilizacion_credito'):.0%})")
    if f("pagos_atrasados_12m") is not None and f("pagos_atrasados_12m") >= 2:
        obs.append(f"{f('pagos_atrasados_12m'):.0f} pagos atrasados en los últimos 12 meses")
    if f("consultas_credito_6m") is not None and f("consultas_credito_6m") >= 4:
        obs.append(f"{f('consultas_credito_6m'):.0f} consultas de crédito en los últimos 6 meses")
    if f("ratio_deuda_ingreso") is not None and f("ratio_deuda_ingreso") > 0.4:
        obs.append(f"ratio deuda-ingreso alto ({f('ratio_deuda_ingreso'):.2f})")
    if f("ratio_prestamo_ingreso_anual") is not None and f("ratio_prestamo_ingreso_anual") > 1:
        obs.append("el préstamo supera el ingreso anual")
    return obs


def make_decision(prediction, features=None):
    """Decide por reglas fijas (enunciado) y usa Ollama solo para explicar."""
    risk = prediction.get("risk_code")
    if risk not in DECISIONES:
        return "Riesgo no identificado"

    decision, nivel, recomendacion, extra = DECISIONES[risk]
    factores = ", ".join(
        dict.fromkeys(_describir(f["variable"], features) for f in prediction.get("top_features", []))
    )

    # justificación base: siempre disponible, no depende de Ollama
    base = (
        f"**Decisión: {decision}**\n\n"
        f"El modelo clasificó el riesgo como **{nivel}** "
        f"(certeza del modelo para esta clasificación: {prediction.get('score', 0):.0%}). "
        f"Factores que más pesan en el modelo: {factores}.\n\n"
        f"**Recomendación:** {recomendacion}"
    )

    # observaciones personalizadas (solo si hay algo que señalar y el riesgo no es bajo)
    observaciones = _observaciones(features) if risk != 0 else []
    if observaciones:
        base += "\n\n**Puntos a tener en cuenta:** " + "; ".join(observaciones) + "."

    prompt = f"""Eres un analista de crédito. Escribe en español, máximo 3 oraciones, dirigido al solicitante.
Resultado del modelo: riesgo {nivel}. Decisión (no la cambies): {decision}.
Factores que más pesaron en el modelo: {factores}.
Reglas: usa SOLO estos datos; no inventes montos, porcentajes, plazos ni condiciones; no menciones otros datos del solicitante. {extra}"""

    if GROQ_API_KEY:
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": GROQ_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.2,
                    "reasoning_effort": "low",
                    "max_tokens": 600
                },
                timeout=15
            )
            resp.raise_for_status()
            texto = (resp.json()["choices"][0]["message"].get("content") or "").strip()
            if texto and not any(p in texto.lower() for p in CONTRADICCIONES[risk] + RECHAZOS_LLM):
                return f"{base}\n\n{texto}"
            return base
        except Exception as e:
            print(f"Error con Groq API (justificación): {e}", flush=True)
            if not USAR_OLLAMA:
                return base

    if not USAR_OLLAMA:
        return base

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": MODELO,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "num_predict": 200},
            },
            timeout=300,
        )
        response.raise_for_status()

        texto = response.json().get("response", "").strip()
        if not texto:
            return base

        # si el LLM contradice la decisión o se niega, se muestra solo el resultado base
        if any(p in texto.lower() for p in CONTRADICCIONES[risk] + RECHAZOS_LLM):
            return base

        return f"{base}\n\n{texto}"

    except requests.RequestException:
        return base