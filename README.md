# Agente de Evaluación de Riesgo Crediticio

Este proyecto es un asistente que ayuda a evaluar solicitudes de crédito. Tú escribes los datos de una persona que quiere pedir un préstamo, y el sistema te dice qué tan riesgoso sería prestarle dinero y qué decisión conviene tomar: aprobar, pedir más documentos o rechazar.

Es un proyecto académico de la materia de Inteligencia Artificial. Sirve para aprender y demostrar cómo se combinan varias herramientas, y no debe usarse para tomar decisiones reales sobre créditos de personas.

**Página en funcionamiento:** https://riesgo-crediticio-ia.duckdns.org

**Manual de usuario (PDF):** [docs/Manual_de_usuario.pdf](docs/Manual_de_usuario.pdf)

**Manual de usuario (RESPALDO):** https://drive.google.com/file/d/18QfGHylJ2gzEMR2wBzO1WYfq5RdqDebb/view?usp=sharing

Este archivo también es el **manual de instalación** del proyecto: más abajo se explica, paso a paso, cómo ponerlo a funcionar en tu computador.

---

## Contenido

1. [Cómo funciona](#cómo-funciona)
2. [Qué modelo se usó](#qué-modelo-se-usó)
3. [Qué decisión toma el sistema](#qué-decisión-toma-el-sistema)
4. [Cómo se usa la página](#cómo-se-usa-la-página)
5. [Instalación en tu computador](#instalación-en-tu-computador)
   - [Paso previo: conseguir la clave de Groq](#paso-previo-conseguir-la-clave-de-groq)
   - [Opción A: con Docker](#opción-a-con-docker)
   - [Opción B: sin Docker, solo con Python](#opción-b-sin-docker-solo-con-python)
6. [Cómo está publicado en internet (AWS)](#cómo-está-publicado-en-internet-aws)
7. [Problemas frecuentes](#problemas-frecuentes)
8. [Probar el servicio de predicción por separado](#probar-el-servicio-de-predicción-por-separado)
9. [Qué hay en cada carpeta](#qué-hay-en-cada-carpeta)
10. [Palabras que aparecen en este documento](#palabras-que-aparecen-en-este-documento)

---

## Cómo funciona

El sistema trabaja en cuatro pasos sencillos:

1. **Escribes los datos del solicitante.** Puedes redactarlos con tus propias palabras, por ejemplo: "Tengo 51 años, soy casado y mi ingreso mensual es de 1816 dólares...".
2. **Un modelo de lenguaje lee el texto y ordena los datos.** Es el mismo tipo de tecnología que usan los asistentes de chat. Su única tarea aquí es convertir tu texto en una lista de 23 datos (edad, ingresos, deudas, etc.). Tú puedes revisar y corregir esa lista antes de continuar.
3. **Un modelo de predicción calcula el riesgo.** Aprendió de un conjunto de datos de 5,000 clientes. Con base en los datos, indica si el riesgo es bajo, medio o alto, y qué tan clara fue su respuesta.
4. **El sistema toma la decisión y la explica.** La decisión sale de reglas fijas (ver la tabla más abajo), y se acompaña de una explicación con los puntos que más pesaron en el resultado.

Una aclaración importante: el modelo de lenguaje no decide nada. Solo ayuda a leer el texto y a redactar la explicación. La decisión final siempre depende del modelo de predicción y de las reglas.

---

## Qué modelo se usó

Para calcular el riesgo se usó un **árbol de decisión**. Funciona como una serie de preguntas encadenadas sobre los datos del solicitante (por ejemplo, si su score crediticio supera cierto valor o si su utilización del crédito está por debajo de otro) hasta clasificar el riesgo como bajo, medio o alto. Se eligió porque permite seguir y explicar el camino de preguntas que lleva a cada resultado, algo importante en decisiones relacionadas con créditos.

- **Datos de entrenamiento:** 5,000 clientes del archivo `data/riesgo_crediticio.csv`.
- **Datos de entrada:** 23 datos del solicitante. Los datos de texto, como estado civil o tipo de empleo, se convierten en columnas de 0 y 1; el modelo trabaja finalmente con 41 columnas.
- **Profundidad:** hasta 6 niveles de preguntas, para evitar que el modelo memorice los ejemplos y funcione mejor con casos nuevos.
- **Acierto:** aproximadamente 70% en las pruebas. Es decir, se puede equivocar, y por eso este proyecto es solo una demostración.
- **Archivos:** el modelo entrenado está en `models/` y el proceso de entrenamiento está en `data/modelo.ipynb`.

---

## Qué decisión toma el sistema

| Riesgo | Decisión | Qué recomienda |
|---|---|---|
| Alto | Rechazar la solicitud | Educación financiera: reducir el uso del crédito, pagar a tiempo y construir un buen historial antes de volver a pedir. |
| Medio | Pedir documentación adicional | Presentar comprobantes de ingresos, estados de cuenta y referencias, y volver a evaluar. |
| Bajo | Aprobar | La solicitud se aprueba con las condiciones estándar. |

---

## Cómo se usa la página

Al abrir la página verás tres pestañas:

1. **1 · Solicitud.** Escribe o pega la información del solicitante. Si no sabes qué escribir, pulsa "Usar plantilla" para ver los 23 datos que se necesitan, o prueba alguno de los tres ejemplos que aparecen abajo. Luego pulsa "Continuar con la revisión".
2. **2 · Revisar.** Aquí aparecen los datos que el sistema entendió. Revísalos y, si algo está mal, corrígelo directamente. Si quieres que el sistema vuelva a leer el texto, pulsa "Volver a extraer". Cuando todo esté bien, pulsa "Confirmar datos". Si falta algún dato, el sistema te avisará cuál es.
3. **3 · Resultado.** Pulsa "Ver resultado" y verás la decisión, la recomendación y una explicación con los puntos que más pesaron. Si quieres ver el detalle técnico del cálculo, abre "Ver detalles del análisis".

En el resultado aparece una frase como "certeza del modelo para esta clasificación: 98%". Significa qué tan clara fue la señal del modelo para ese nivel de riesgo. No es la probabilidad de que la persona pague, ni asegura que la respuesta sea correcta.

Ejemplo para probar (debería dar riesgo bajo y aprobación):

```
Tengo 51 años, soy casado y tengo 0 dependientes. Mi nivel educativo es técnico y trabajo como empleado con 7.1 años de antigüedad laboral. Vivo en casa alquilada y mi ingreso mensual es de 1816.54. Solicito un préstamo de consumo por 12430 a un plazo de 36 meses, con tasa de interés anual de 8.51 y cuota mensual de 392.44. Mi score crediticio es 741, tengo 2 líneas de crédito, mi utilización de crédito es 0.103 y mi deuda vigente es 87.12. Mi ratio deuda-ingreso es 0.217 y mi ratio préstamo-ingreso anual es 0.57. En los últimos 12 meses tuve 1 pago atrasado, en los últimos 6 meses tuve 2 consultas de crédito y tengo 208 meses de historial crediticio. No tengo cuenta de ahorro (0).
```

Un consejo: escribe cada dato con su número, incluso cuando el valor es cero (por ejemplo, "0 dependientes" o "0 pagos atrasados"). Así el sistema entiende mejor el texto.

---

## Instalación en tu computador

Hay dos formas de instalarlo. Las dos necesitan la clave de Groq y conexión a internet.

- **Opción A: con Docker.** Más ordenada. Enciende todo con un solo comando.
- **Opción B: sin Docker, solo con Python.** Más rápida de probar, y útil como plan de respaldo.

Antes de empezar, necesitas **Git** para descargar el proyecto (git-scm.com).

### Paso previo: conseguir la clave de Groq

Groq es un servicio en internet que ejecuta el modelo de lenguaje de forma muy rápida. El uso básico es gratuito. Para usarlo necesitas una "clave", que es como una contraseña personal:

1. Entra a [console.groq.com](https://console.groq.com) e inicia sesión (con Google o GitHub).
2. En el menú, abre **API Keys**.
3. Pulsa **Create API Key**, ponle un nombre cualquiera y pulsa crear.
4. Copia la clave que aparece (empieza con `gsk_`). Guárdala en un lugar seguro: Groq no la vuelve a mostrar.

**Importante:** no subas tu clave a GitHub ni la compartas con nadie. Quien la tenga puede usar tu cuenta de Groq.

### Descargar el proyecto

Abre una terminal (PowerShell en Windows) y ejecuta:

```bash
git clone https://github.com/JeancarloSuares/PROYECTO-IA---Agente-de-Evaluaci-n-de-Riesgo-Crediticio.git
cd PROYECTO-IA---Agente-de-Evaluaci-n-de-Riesgo-Crediticio
```

### Opción A: con Docker

**Lo que necesitas:** Docker Desktop (gratis, en docker.com). Ábrelo y espera a que diga "Engine running" antes de seguir. Si no está abierto, los comandos fallan con un error de conexión al motor de Docker.

1. Crea tu archivo de configuración a partir de la plantilla:
   ```bash
   cp .env.example .env
   ```
   En Windows PowerShell también sirve: `copy .env.example .env`

2. Abre el archivo `.env` con cualquier editor de texto (por ejemplo el Bloc de notas) y agrega estas líneas al final. Reemplaza `pega_aqui_tu_clave` por la clave que copiaste, sin comillas ni espacios (si alguna línea ya existe, cámbiala):
   ```
   GROQ_API_KEY=pega_aqui_tu_clave
   GROQ_MODEL=openai/gpt-oss-120b
   USE_OLLAMA=0
   ```

3. Enciende la página y el servicio que calcula el riesgo:
   ```bash
   docker compose up -d --build api agent
   ```
   La primera vez tarda unos minutos. No enciendas todo el conjunto en tu computador: Caddy, el componente de dirección segura, solo sirve en un servidor con dominio propio.

4. Abre en el navegador la dirección **http://localhost:7860**.

Para apagar el sistema: `docker compose down`.

### Opción B: sin Docker, solo con Python

**Lo que necesitas:** Python **3.11 o 3.12** (python.org). No uses 3.13 ni 3.14: las librerías del proyecto no se instalan en esas versiones. En Windows, marca "Add Python to PATH" al instalarlo.

Hay que encender dos programas, cada uno en su propia terminal. Abre las dos desde la carpeta del proyecto.

**Terminal 1: el servicio que calcula el riesgo**

En Windows (PowerShell):

```powershell
cd api
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:MODEL_DIR="../models"
python -m uvicorn api:app --port 8000
```

En Linux o Mac:

```bash
cd api
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export MODEL_DIR=../models
python -m uvicorn api:app --port 8000
```

Debe aparecer `Uvicorn running on http://127.0.0.1:8000`. Deja esa terminal abierta. Puede salir un aviso sobre la versión de scikit-learn: se puede ignorar.

**Terminal 2: la página**

En Windows (PowerShell):

```powershell
cd agent
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:GROQ_API_KEY="pega_aqui_tu_clave"
$env:GROQ_MODEL="openai/gpt-oss-120b"
$env:USE_OLLAMA="0"
python app.py
```

En Linux o Mac:

```bash
cd agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export GROQ_API_KEY="pega_aqui_tu_clave"
export GROQ_MODEL="openai/gpt-oss-120b"
export USE_OLLAMA=0
python app.py
```

Después abre en el navegador la dirección **http://localhost:7860**. La terminal puede mostrar el enlace `http://0.0.0.0:7860`, pero ese no abre en el navegador: escribe tú mismo `http://localhost:7860`.

Notas útiles:
- Las variables de Groq solo valen en la terminal donde las escribes. Si abres otra, hay que escribirlas de nuevo.
- Si PowerShell no deja activar el entorno, ejecuta antes `Set-ExecutionPolicy -Scope Process Bypass`.
- Los `pip install` solo se hacen la primera vez. Después basta con activar el entorno y encender. Para apagar, pulsa Ctrl+C en cada terminal.

### Usar el modelo de lenguaje sin internet (opcional, solo con Docker)

En lugar de Groq puedes usar **Ollama**, que ejecuta el modelo de lenguaje en tu computador. Deja `USE_OLLAMA=1` en el archivo `.env`, enciende todo con `docker compose up -d --build api agent ollama` y descarga el modelo una sola vez:

```bash
docker exec -it creditrisk-ollama ollama pull llama3.2:1b
```

Necesita al menos 2 GB de memoria libre y es mucho más lento que Groq si el computador no es potente.

---

## Cómo está publicado en internet (AWS)

El proyecto está desplegado en un servidor de Amazon (AWS EC2) con Ubuntu 24.04 y Docker. La dirección segura (`https://`) la da Caddy, que consigue y renueva el certificado solo, y el nombre `riesgo-crediticio-ia.duckdns.org` se creó gratis en duckdns.org apuntando a una IP elástica del servidor. Resumen de cómo se hizo:

1. Crear la instancia EC2 (recomendado 2 GB de memoria o más; con 1 GB funciona, pero queda justo) y asignarle una **IP elástica**.
2. En las reglas de seguridad, abrir solo los puertos **22** (conexión), **80** y **443** (página segura).
3. Instalar Docker y Git, descargar el proyecto y crear el `.env` como en la Opción A.
4. Comprobar que el `Caddyfile` tenga el dominio:
   ```
   riesgo-crediticio-ia.duckdns.org {
       reverse_proxy agent:7860
   }
   ```
5. Con 1 GB de memoria, crear memoria de respaldo (swap):
   ```bash
   sudo fallocate -l 4G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
   ```
6. Encender todo y apagar Ollama (con Groq no hace falta):
   ```bash
   docker compose up -d --build
   docker compose stop ollama
   ```

Para actualizar el servidor después de subir cambios a GitHub:

```bash
git pull
docker compose up -d --build agent
```

Si cambias el archivo `.env`, aplica el cambio con `docker compose up -d --force-recreate agent` (solo reiniciar no basta).

---

## Problemas frecuentes

**El enlace `http://0.0.0.0:7860` no abre.**
Escribe `http://localhost:7860`.

**La página no responde al pulsar "Continuar con la revisión", o aparece un error de Ollama.**
Casi siempre es la clave de Groq: falta, está mal copiada o se escribió en otra terminal. Con Docker, revisa los mensajes con `docker compose logs agent --tail 30`; sin Docker, mira la terminal de la página. En PowerShell las variables se escriben con `$env:` (por ejemplo `$env:USE_OLLAMA="0"`); el comando `set` no sirve.

**Error 404: el modelo de Groq no existe.**
Groq retira modelos con el tiempo. Cambia el valor de `GROQ_MODEL` por uno vigente. Con Docker, edita el `.env` y ejecuta `docker compose up -d --force-recreate agent`; sin Docker, vuelve a escribir la variable y reinicia `python app.py`.

**"No se pudo conectar con la API".**
Con Docker, comprueba con `docker compose ps`. Sin Docker, revisa que la Terminal 1 siga abierta y muestre `Uvicorn running on http://127.0.0.1:8000`.

**"Solo se permite un uso de cada dirección" al encender el servicio.**
Ya hay otra copia corriendo en el puerto 8000. Ciérrala, o abre `http://localhost:8000/docs`: si carga, ya está funcionando y no hace falta encenderla otra vez.

**No encuentra el modelo (archivos `.joblib`).**
Sin Docker, falta indicar dónde está. En la Terminal 1, antes de encender: `$env:MODEL_DIR="../models"` (Windows) o `export MODEL_DIR=../models` (Linux/Mac).

**`pip install` falla o intenta compilar librerías.**
Estás usando una versión de Python muy nueva. Usa Python 3.11 o 3.12 y crea el entorno con `py -3.12 -m venv venv`.

**Docker dice que no se puede conectar al motor.**
Docker Desktop no está abierto. Ábrelo y espera a que diga "Engine running".

**Los botones tienen nombres raros o no funcionan.**
El traductor automático del navegador puede alterar la página, aunque ya lleva una indicación para evitarlo. Desactiva la traducción para este sitio o usa una ventana de incógnito.

**El navegador dice que la conexión no es segura (solo en el servidor).**
Revisa que los puertos 80 y 443 estén abiertos y que el dominio apunte a la IP correcta. El estado del certificado se ve con `docker compose logs caddy --tail 20`.

**Todo va muy lento, o aparece un error de límite de uso.**
Lo primero suele ser falta de memoria o de internet: usa Groq (`USE_OLLAMA=0`) o un servidor con más memoria. Lo segundo es el límite de la cuenta gratuita de Groq: espera unos minutos y vuelve a intentar.

---

## Probar el servicio de predicción por separado

El servicio que calcula el riesgo también se puede usar solo, sin la página. Su documentación interactiva está en `http://localhost:8000/docs`. Desde ahí puedes enviar los 23 datos de un cliente y recibir el nivel de riesgo, qué tan clara fue la respuesta del modelo y las tres variables que más influyen en general.

Un detalle: esas tres variables son las que más pesan en el modelo para todos los clientes, y no una explicación individual de cada caso.

---

## Qué hay en cada carpeta

```
agent/    La página web y la comunicación con el modelo de lenguaje
api/      El servicio que calcula el riesgo
data/     El conjunto de datos y el cuaderno donde se entrenó el modelo
models/   El modelo ya entrenado
docs/     El manual de usuario en PDF
```

Otros archivos importantes: `docker-compose.yml` (enciende todo junto), `Dockerfile` (instrucciones para empaquetar los programas), `Caddyfile` (configuración de la dirección segura) y `.env.example` (plantilla de configuración).

---

## Palabras que aparecen en este documento

- **Modelo de lenguaje:** programa de inteligencia artificial que entiende y escribe texto, como los asistentes de chat.
- **Modelo de predicción:** programa que aprendió de muchos ejemplos reales a estimar el riesgo de un nuevo caso.
- **Árbol de decisión:** tipo de modelo que clasifica con una serie de preguntas encadenadas.
- **Servicio (o API):** un programa que otros programas pueden consultar para obtener una respuesta.
- **Clave de Groq:** contraseña personal que permite usar el modelo de lenguaje de Groq.
- **Docker:** herramienta para empaquetar un programa y ejecutarlo igual en cualquier computador.
- **Groq y Ollama:** dos formas de ejecutar el modelo de lenguaje. Groq lo hace en internet y Ollama en tu computador.
- **Caddy:** programa que da a la página una dirección segura (`https://`) con candado.
