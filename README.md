# Agente de Evaluación de Riesgo Crediticio

Proyecto de la clase de IA que consiste en un sistema funcional que evalúa solicitudes de crédito y toma decisiones automatizadas basadas en un modelo predictivo (Árbol de Decisión).

## Arquitectura

```
Usuario (Gradio) → Ollama (extracción) → API FastAPI /predict → Regla de negocio → Ollama (justificación)
```

| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| **API** (FastAPI) | 8000 | Expone el modelo predictivo vía `/predict` |
| **Agente** (Gradio) | 7860 | Interfaz web con lógica de decisión |
| **Ollama** | 11434 | LLM local para extracción y justificación |

## Estructura del Proyecto

```
Proyecto-IA/
├── agent/                    # Agente Gradio + Ollama service
│   ├── app.py
│   ├── ollama_service.py
│   └── requirements.txt
├── api/                      # Microservicio FastAPI
│   ├── api.py
│   └── requirements.txt
├── data/                     # Dataset y notebook de entrenamiento
│   ├── modelo.ipynb
│   └── riesgo_crediticio.csv
├── docs/                     # Documentación adicional
├── models/                   # Modelo entrenado (.joblib)
│   ├── modelo_riesgo.joblib
│   └── columnas_modelo.joblib
├── src/                      # Código fuente compartido
├── .dockerignore
├── .env                      # Variables de entorno
├── .env.example              # Plantilla de variables de entorno
├── .gitignore
├── Dockerfile                # Multi-stage (api + agent)
├── docker-compose.yml        # Orquesta los 3 servicios
└── README.md
```

## Requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado y corriendo
- Al menos 4 GB de RAM disponible (Ollama necesita memoria para el LLM)

## Instalación y Ejecución con Docker

### 1. Clonar o descargar el proyecto

```bash
cd Proyecto-IA
```

### 2. Levantar todos los servicios

```bash
docker compose up --build
```

Esto construye y levanta los 3 contenedores (API, Agente, Ollama).

### 3. Descargar el modelo de Ollama (solo la primera vez)

En otra terminal, ejecuta:

```bash
docker exec -it creditrisk-ollama ollama pull llama3.2:1b
```

### 4. Acceder a la aplicación

- **Interfaz Gradio (Agente):** [http://localhost:7860](http://localhost:7860)
- **API FastAPI (Docs):** [http://localhost:8000/docs](http://localhost:8000/docs)

### 5. Detener los servicios

```bash
docker compose down
```

## Ejecución Local (sin Docker)

### 1. Instalar dependencias

```bash
pip install -r api/requirements.txt
pip install -r agent/requirements.txt
```

### 2. Iniciar Ollama

```bash
ollama serve
ollama pull llama3.2:1b
```

### 3. Iniciar la API

```bash
cd api
uvicorn api:app --port 8000
```

### 4. Iniciar el Agente

En otra terminal:

```bash
cd agent
python app.py
```

## Uso de la Aplicación

1. **Paso 1:** Escribe o pega los datos del solicitante en texto libre (23 variables).
2. **Paso 2:** Revisa y edita el JSON extraído por Ollama.
3. **Paso 3:** Haz clic en "Predecir" para obtener la evaluación de riesgo.

### Reglas de Decisión

| Predicción | Decisión |
|------------|----------|
| Riesgo alto (2) | Rechazar solicitud y recomendar educación financiera |
| Riesgo medio (1) | Solicitar documentación adicional y evaluar nuevamente |
| Riesgo bajo (0) | Aprobar solicitud con condiciones estándar |

## Componentes Técnicos

### Modelo Predictivo
- **Algoritmo:** Árbol de Decisión (`DecisionTreeClassifier`)
- **Dataset:** `riesgo_crediticio.csv` (5000 registros, 23 características)
- **Preprocesamiento:** Limpieza de nulos, eliminación de outliers (IQR), One-Hot Encoding
- **Salida:** 0 (bajo), 1 (medio), 2 (alto)

### API FastAPI
- **Endpoint:** `POST /predict`
- **Validación:** Pydantic con 23 campos tipados
- **Respuesta:** `{ "risk_level": "...", "risk_code": N, "score": 0.XX, "top_features": [...] }`

### Agente
- **Interfaz:** Gradio (3 pestañas: datos, revisión, predicción)
- **LLM:** Ollama (llama3.2:1b) para extracción de variables y justificación
- **Reglas:** Decisión determinista basada en la predicción del modelo
