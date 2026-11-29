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
6. [Cómo ponerlo en internet con un servidor (AWS)](#cómo-ponerlo-en-internet-con-un-servidor-aws)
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
- **Acierto:** aproximadamente 70% en las pruebas.
- **Archivos:** el modelo entrenado está en `models/` y el proceso de entrenamiento está en `data/modelo.ipynb`.

---

## Qué decisión toma el sistema

| Riesgo | Decisión | Qué recomienda |
|---|---|---|
| Alto | Rechazar la solicitud | Educación financiera: reducir el uso del crédito, pagar a tiempo y construir un buen historial antes de volver a pedir. |
| Medio | Pedir documentación adicional | Presentar comprobantes de ingresos, estados de cuenta y referencias, y volver a evaluar. |
| Bajo | Aprobar | La solicitud se aprueba con las condiciones estándar. |

El modelo de predicción acierta aproximadamente el 70% de las veces en las pruebas que se hicieron. Es decir, se puede equivocar, y por eso este proyecto es solo una demostración.

---

## Cómo se usa la página

Al abrir la página verás tres pestañas:

1. **1 · Solicitud.** Escribe o pega la información del solicitante. Si no sabes qué escribir, pulsa "Usar plantilla" para ver los 23 datos que se necesitan, o prueba alguno de los tres ejemplos que aparecen abajo. Luego pulsa "Continuar con la revisión".
2. **2 · Revisar.** Aquí aparecen los datos que el sistema entendió. Revísalos con calma: si algo está mal, corrígelo directamente. Si quieres que el sistema vuelva a leer el texto, pulsa "Volver a extraer". Cuando todo esté bien, pulsa "Confirmar datos". Si falta algún dato, el sistema te avisará cuál es.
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

**Lo que necesitas:** Docker Desktop, que se descarga gratis desde docker.com. Ábrelo y espera a que diga que está funcionando antes de seguir.

1. Crea tu archivo de configuración a partir de la plantilla:
   ```bash
   cp .env.example .env
   ```
   En Windows PowerShell también sirve: `copy .env.example .env`

2. Abre el archivo `.env` con cualquier editor de texto (por ejemplo el Bloc de notas) y agrega estas líneas al final. Reemplaza `pega_aqui_tu_clave` por la clave que copiaste, sin comillas ni espacios:
   ```
   GROQ_API_KEY=pega_aqui_tu_clave
   GROQ_MODEL=openai/gpt-oss-120b
   USE_OLLAMA=0
   ```
   Si alguna de esas líneas ya existe en el archivo, cámbiala por esta.

3. Enciende la página y el servicio que calcula el riesgo:
   ```bash
   docker compose up -d --build api agent
   ```
   La primera vez tarda unos minutos porque descarga e instala lo necesario. No enciendas todo el conjunto en tu computador: el componente de dirección segura (Caddy) solo sirve en un servidor con dominio propio.

4. Abre en el navegador la dirección **http://localhost:7860**.

Para apagar el sistema: `docker compose down`.

### Opción B: sin Docker, solo con Python

**Lo que necesitas:** Python 3.11 o 3.12 (python.org). Al instalarlo en Windows, marca la casilla "Add Python to PATH".

Hay que encender dos programas, cada uno en su propia terminal. Abre las dos desde la carpeta del proyecto.

**Terminal 1: el servicio que calcula el riesgo**

En Windows (PowerShell):

```powershell
cd api
python -m venv venv
venv\Scripts\activate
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

Debe aparecer el mensaje `Uvicorn running on http://127.0.0.1:8000`. Deja esa terminal abierta.

**Terminal 2: la página**

En Windows (PowerShell):

```powershell
cd agent
python -m venv venv
venv\Scripts\activate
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

Después abre en el navegador la dirección **http://localhost:7860**.

**Nota:** la terminal puede mostrar un enlace que dice `http://0.0.0.0:7860`. Ese enlace no se abre en el navegador. Escribe tú mismo `http://localhost:7860`.

Las instalaciones con `pip install` solo se hacen la primera vez. Las siguientes veces basta con activar el entorno (`venv\Scripts\activate`) y ejecutar los comandos de encendido. Para apagar todo, cierra las terminales o pulsa Ctrl+C en cada una.

### Usar el modelo de lenguaje sin internet (opcional, solo con Docker)

Si no quieres usar Groq, puedes usar **Ollama**, un programa que ejecuta el modelo de lenguaje directamente en tu computador, sin internet. Para eso, deja `USE_OLLAMA=1` en el archivo `.env`, enciende todo con `docker compose up -d --build api agent ollama` y descarga el modelo una sola vez:

```bash
docker exec -it creditrisk-ollama ollama pull llama3.2:1b
```

Ten en cuenta que Ollama necesita bastante memoria (al menos 2 GB libres solo para el modelo) y es mucho más lento que Groq si el computador no es potente.

---

## Cómo ponerlo en internet con un servidor (AWS)

El proyecto está probado en un servidor de Amazon (AWS EC2) con Ubuntu. La página se ve en una dirección segura (con candado, `https://`) gracias a Caddy, un programa que consigue y renueva el certificado de seguridad por sí solo y gratis. El detalle completo, con diagramas, está en el [manual de despliegue](docs/Manual_Docker_AWS.pdf). Aquí va el resumen:

1. Crea una instancia EC2 con Ubuntu 24.04. Se recomienda un tipo con **al menos 2 GB de memoria** (por ejemplo `t3.small`). Con solo 1 GB (`t2.micro` o `t3.micro`) funciona, pero queda muy justo y puede ir lento.
2. Asígnale una **IP elástica**, para que la dirección del servidor no cambie al reiniciarlo.
3. Crea un nombre de dominio gratis en duckdns.org y apúntalo a esa IP. En este proyecto se usa `riesgo-crediticio-ia.duckdns.org`.
4. En las reglas de seguridad de la instancia, abre únicamente los puertos **22** (para conectarte), **80** y **443** (la página segura). No hace falta abrir el 7860, el 8000 ni el 11434.
5. Conéctate al servidor, instala Docker y Git, descarga el proyecto y crea el archivo `.env` como en la Opción A.
6. Abre el archivo `Caddyfile` y comprueba que tenga tu dominio:
   ```
   riesgo-crediticio-ia.duckdns.org {
       reverse_proxy agent:7860
   }
   ```
7. Si tu servidor tiene solo 1 GB de memoria, crea memoria de respaldo (swap) para evitar que se quede sin recursos:
   ```bash
   sudo fallocate -l 4G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
   ```
8. Enciende todo. En un servidor pequeño, usa siempre Groq con `USE_OLLAMA=0` y apaga Ollama para ahorrar memoria:
   ```bash
   docker compose up -d --build
   docker compose stop ollama
   ```
9. Entra desde el navegador a `https://riesgo-crediticio-ia.duckdns.org` (o a tu propio dominio). La primera vez puede tardar un minuto mientras se consigue el certificado.

### Cómo actualizar el servidor cuando cambias el proyecto

Después de subir tus cambios a GitHub, en el servidor ejecuta:

```bash
git pull
docker compose up -d --build agent
```

Si cambiaste el archivo `.env`, aplica los cambios con `docker compose up -d --force-recreate agent`. Solo reiniciar no es suficiente.

---

## Problemas frecuentes

**El enlace `http://0.0.0.0:7860` no abre.**
Ese enlace no sirve en el navegador. Escribe `http://localhost:7860`.

**La página no responde al pulsar "Continuar con la revisión".**
Con Docker, revisa los mensajes del sistema con `docker compose logs agent --tail 30`. Sin Docker, mira lo que aparece en la terminal de la página. Las causas más comunes son una clave de Groq incorrecta, mal copiada o que falta, o un nombre de modelo que ya no existe.

**Aparece un error que dice que el modelo de Groq no existe (error 404).**
Groq retira modelos con el tiempo. Revisa su lista de modelos vigentes y cambia el valor de `GROQ_MODEL`. Con Docker, edita el archivo `.env` y aplica el cambio con `docker compose up -d --force-recreate agent`. Sin Docker, vuelve a escribir la variable y reinicia `python app.py`.

**Dice que no se pudo conectar con el servicio de predicción (la API).**
Con Docker, comprueba que todo esté encendido con `docker compose ps`. Sin Docker, revisa que la Terminal 1 siga abierta y muestre `Uvicorn running on http://127.0.0.1:8000`.

**Aparece un error por no encontrar el modelo (archivos `.joblib`) al encender el servicio.**
Sin Docker, falta la variable que indica dónde está el modelo. En la Terminal 1, escribe antes de encender: `$env:MODEL_DIR="../models"` (Windows) o `export MODEL_DIR=../models` (Linux/Mac).

**Los botones tienen nombres raros o no funcionan.**
La página incluye una indicación para que el navegador no la traduzca. Si aun así el navegador la está traduciendo, vuelve al idioma original desde el menú de traducción o desactiva la traducción automática para este sitio.

**El navegador dice que la conexión no es segura (solo en el servidor).**
Revisa que los puertos 80 y 443 estén abiertos en las reglas de seguridad del servidor y que el dominio apunte a la IP correcta. Puedes ver cómo va el certificado con `docker compose logs caddy --tail 20`.

**Todo va muy lento.**
Casi siempre es falta de memoria o de internet. Usa Groq (`USE_OLLAMA=0`), apaga Ollama o usa un servidor con más memoria.

**Aparece un error por límite de uso de Groq.**
La cuenta gratuita tiene un límite de uso por minuto y por día. Espera unos minutos y vuelve a intentar.

---

## Probar el servicio de predicción por separado

El servicio que calcula el riesgo también se puede usar solo, sin la página. Su documentación interactiva está en `http://localhost:8000/docs`. Desde ahí puedes enviar los 23 datos de un cliente y recibir el resultado: el nivel de riesgo, qué tan clara fue la respuesta del modelo y las tres variables que más influyen en general.

Un detalle: esas tres variables son las que más pesan en el modelo para todos los clientes, y no una explicación individual de cada caso.

---

## Qué hay en cada carpeta

```
agent/    La página web y la comunicación con el modelo de lenguaje
api/      El servicio que calcula el riesgo
data/     El conjunto de datos y el cuaderno donde se entrenó el modelo
models/   El modelo ya entrenado
docs/     Los manuales en PDF (usuario y despliegue)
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
