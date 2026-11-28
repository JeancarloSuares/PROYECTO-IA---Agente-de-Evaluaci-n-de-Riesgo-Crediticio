# Sistema de Evaluación de Riesgo Crediticio con Machine Learning y Agentes de IA

Proyecto práctico de Inteligencia Artificial que integra **Machine Learning**, microservicios con **FastAPI**, un **Agente inteligente en Gradio** y modelos LLM (con soporte dual **Groq Cloud API** ultrarrápido y **Ollama local** como fallback), todo completamente orquestado con **Docker Compose** y desplegado en la nube de **AWS (EC2)**.

---

## 🏛️ Arquitectura del Sistema

El flujo de procesamiento sigue un pipeline desacoplado en microservicios:

```
[Usuario / Interfaz Gradio]
        │
        ▼ (Texto libre / 23 variables)
[Agente IA - Extracción de Variables]
   ├── Groq API (LLaMA 3.3 70B / LLaMA 3.2 1B - Latencia <1s) ⚡
   └── Fallback: Ollama Local (LLaMA 3.2 1B)
        │
        ▼ (JSON estructurado validado)
[API FastAPI - Microservicio /predict]
   ├── Validación estricta con Pydantic
   ├── One-Hot Encoding y alineación de 41 columnas
   └── Modelo Árbol de Decisión (.joblib)
        │
        ▼ (Nivel de riesgo: 0=Bajo, 1=Medio, 2=Alto + Confianza + Factores Clave)
[Motor de Reglas de Negocio del Agente]
   ├── Riesgo Alto: Rechazo + Recomendación de educación financiera
   ├── Riesgo Medio: Solicitud de documentación adicional + Reevaluación
   └── Riesgo Bajo: Aprobación con condiciones estándar
        │
        ▼
[Agente IA - Justificación del Analista]
   └── Explicación personalizada al solicitante basada en los factores clave
```

---

## 📦 Servicios y Puertos

| Servicio | Contenedor | Puerto | Descripción |
|---|---|---|---|
| **Agente** | `creditrisk-agent` | `7860` | Interfaz web interactiva construida con Gradio |
| **API** | `creditrisk-api` | `8000` | Microservicio FastAPI con endpoint `/predict` y Swagger docs |
| **Ollama** | `creditrisk-ollama` | `11434` | Servidor LLM local para inferencia offline |

---

## 📂 Estructura del Repositorio

```
PROYECTO-IA/
├── agent/                    # Microservicio del Agente (Gradio)
│   ├── app.py                # Interfaz web y flujo de interacción
│   ├── ollama_service.py     # Integración dual: Groq Cloud API + Ollama fallback
│   └── requirements.txt      # Dependencias del agente (Gradio, requests)
├── api/                      # Microservicio de Predicción (FastAPI)
│   ├── api.py                # Endpoints / y /predict con Pydantic
│   └── requirements.txt      # Dependencias de la API (FastAPI, scikit-learn, pandas)
├── data/                     # Datos y experimentación
│   ├── modelo.ipynb          # Notebook de análisis, limpieza y entrenamiento
│   └── riesgo_crediticio.csv # Dataset con 5,000 registros y 23 variables
├── docs/                     # Documentación adicional y manuales
├── models/                   # Artefactos del modelo entrenado
│   ├── modelo_riesgo.joblib  # Clasificador DecisionTreeClassifier
│   └── columnas_modelo.joblib# Columnas alineadas tras One-Hot Encoding
├── .dockerignore             # Exclusiones de construcción de imágenes
├── .env.example              # Plantilla de variables de entorno
├── .gitignore                # Exclusiones de control de versiones
├── Dockerfile                # Multi-stage build optimizado (targets: api y agent)
├── docker-compose.yml        # Orquestación de contenedores y redes
└── README.md                 # Documentación técnica completa
```

---

## 🚀 Despliegue y Ejecución

### Opción 1: Ejecución Local con Docker Compose

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/JeancarloSuares/PROYECTO-IA---Agente-de-Evaluaci-n-de-Riesgo-Crediticio.git
   cd PROYECTO-IA---Agente-de-Evaluaci-n-de-Riesgo-Crediticio
   ```

2. **Configurar las variables de entorno:**
   ```bash
   cp .env.example .env
   ```
   *(Opcional: Añade tu `GROQ_API_KEY` en `.env` para inferencia instantánea en menos de 1 segundo).*

3. **Construir y levantar los contenedores:**
   ```bash
   docker compose up -d --build
   ```

4. **Descargar el modelo en Ollama (solo la primera vez):**
   ```bash
   docker exec -it creditrisk-ollama ollama pull llama3.2:1b
   ```

5. **Acceder a los servicios:**
   - **Agente Gradio:** [http://localhost:7860](http://localhost:7860)
   - **Documentación API (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)

---

### Opción 2: Despliegue en AWS (EC2 - Free Tier)

El sistema está optimizado para ejecutarse en la capa gratuita de AWS (`t2.micro` / `t3.micro`):

1. **Lanzar una instancia EC2:**
   - **Sistema Operativo:** Ubuntu 24.04 LTS (64-bit).
   - **Tipo de instancia:** `t2.micro` (1 vCPU, 1 GB RAM - Free Tier).
   - **Almacenamiento:** 25 GB gp3.
   - **Security Group:** Abrir puertos entrantes `22` (SSH), `8000` (FastAPI) y `7860` (Gradio).

2. **Conectarse a la instancia por SSH:**
   ```bash
   ssh -i "tu-clave.pem" ubuntu@<TU_IP_PUBLICA>
   ```

3. **Crear memoria virtual SWAP de 4GB (para estabilidad de memoria en Linux):**
   ```bash
   sudo fallocate -l 4G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
   ```

4. **Instalar Docker y desplegar:**
   ```bash
   sudo apt update && sudo apt install -y docker.io docker-compose-v2 git
   sudo usermod -aG docker ubuntu
   newgrp docker

   git clone https://github.com/JeancarloSuares/PROYECTO-IA---Agente-de-Evaluaci-n-de-Riesgo-Crediticio.git
   cd PROYECTO-IA---Agente-de-Evaluaci-n-de-Riesgo-Crediticio

   cp .env.example .env
   # Agregar GROQ_API_KEY en .env para respuestas en <1s
   echo "GROQ_API_KEY=tu_api_key_aqui" >> .env

   docker compose up -d --build
   docker exec -it creditrisk-ollama ollama pull llama3.2:1b
   ```

5. **Acceso público:**
   - **Agente en AWS:** `http://<TU_IP_PUBLICA>:7860`
   - **API en AWS:** `http://<TU_IP_PUBLICA>:8000/docs`

---

## 🎯 Reglas de Negocio del Agente

| Nivel de Riesgo | Código | Decisión Automatizada | Acción del Agente |
|---|---|---|---|
| **Riesgo Alto** | `2` | Rechazo de solicitud | Recomienda educación financiera y hábitos crediticios saludables. |
| **Riesgo Medio** | `1` | Documentación adicional | Solicita comprobantes de ingresos, estados de cuenta y reevaluación. |
| **Riesgo Bajo** | `0` | Aprobación estándar | Aprueba la solicitud bajo las condiciones estándar del producto. |

---

## 🧪 Pruebas del Endpoint `/predict`

Puedes probar el microservicio directamente enviando una petición `POST` con las 23 variables:

```bash
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{
       "edad": 44,
       "estado_civil": "Soltero",
       "dependientes": 0,
       "nivel_educacion": "Universitario",
       "tipo_empleo": "Empleado",
       "antiguedad_laboral_anios": 14.3,
       "tipo_vivienda": "Familiar",
       "ingreso_mensual": 3633.19,
       "monto_prestamo": 8740.0,
       "plazo_meses": 36,
       "tasa_interes_anual": 10.15,
       "cuota_mensual": 282.63,
       "score_crediticio": 673,
       "num_lineas_credito": 5,
       "utilizacion_credito": 0.516,
       "deuda_vigente": 6525.07,
       "ratio_deuda_ingreso": 0.128,
       "ratio_prestamo_ingreso_anual": 0.200,
       "pagos_atrasados_12m": 0,
       "consultas_credito_6m": 1,
       "historial_crediticio_meses": 277,
       "tiene_cuenta_ahorro": 1,
       "proposito_prestamo": "Negocio"
     }'
```

**Respuesta JSON esperada:**
```json
{
  "risk_level": "low",
  "risk_code": 0,
  "score": 0.9421,
  "top_features": [
    {"variable": "score_crediticio", "importancia": 0.3542},
    {"variable": "ratio_deuda_ingreso", "importancia": 0.2215},
    {"variable": "pagos_atrasados_12m", "importancia": 0.1834}
  ]
}
```
