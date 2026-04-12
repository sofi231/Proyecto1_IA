# Clasificador de Tickets — Naive Bayes

Proyecto 1 de Inteligencia Artificial — Universidad Rafael Landívar, Primer Semestre 2026.

Implementa un motor de clasificación automática de tickets de soporte técnico en cinco categorías:

| Categoría | Descripción |
|---|---|
| Soporte Tecnico | Fallas técnicas, errores de sistema, accesos |
| Facturacion | Cobros, facturas, reembolsos, pagos |
| Consulta General | Preguntas, información, dudas sobre el servicio |
| Queja | Reclamos por mal servicio o atención |
| Cancelacion | Solicitudes de baja o cancelación de cuenta |

---

## Arquitectura

```
Usuario → Navegador Web (HTML/CSS/JS)
              ↓ POST /api/classify
         Flask Backend (app.py)
              ↓
         web_service.py → MultinomialNaiveBayes.predict()
              ↓
         nb_model.json (modelo entrenado)
```

### Estructura de archivos

```
Proyecto1_IA/
├── app.py                   # Punto de entrada del servidor Flask
├── train.py                 # Entrenamiento + K-Fold desde línea de comandos
├── show_report.py           # Visualiza el reporte K-Fold en terminal
├── requirements.txt
├── data/
│   ├── tickets_dataset.csv  # Dataset principal (10,000 tickets)
│   └── sample_tickets.csv   # Dataset mínimo de ejemplo
├── models/
│   └── nb_model.json        # Modelo entrenado (generado por train.py)
├── reports/
│   └── kfold_report.json    # Reporte K-Fold (generado por train.py)
├── scripts/
│   └── generate_dataset.py  # Generador del dataset sintético
├── src/
│   ├── config.py            # Clases, rutas y constantes
│   ├── preprocessing.py     # Limpieza, tokenización, stopwords, stemming
│   ├── data.py              # Carga de CSV
│   ├── naive_bayes.py       # Algoritmo Naive Bayes Multinomial (desde cero)
│   ├── metrics.py           # Matriz de confusión, precisión, recall, F1
│   ├── cross_validation.py  # K-Fold estratificado manual
│   ├── training_service.py  # Orquesta entrenamiento + evaluación
│   └── web_service.py       # API Flask
├── templates/
│   └── index.html           # Interfaz web del portal de tickets
└── static/
    ├── styles.css
    └── app.js
```

---

## Instalación

```bash
# 1. Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Descargar datos NLTK (solo primera vez)
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

---

## Entrenamiento con K-Fold

```bash
python train.py --data data/tickets_dataset.csv --k 5
```

Genera:
- `models/nb_model.json` — modelo entrenado serializado
- `reports/kfold_report.json` — métricas por fold en JSON

Opciones adicionales:

| Flag | Descripción | Default |
|---|---|---|
| `--k` | Número de folds | 5 |
| `--alpha` | Laplace smoothing alpha | 1.0 |
| `--no-stopwords` | Desactiva eliminación de stopwords | — |
| `--no-stemming` | Desactiva stemming | — |
| `--label-column` | Nombre de columna de categoría | category |
| `--text-columns` | Columnas de texto a combinar | subject description |

---

## Ver reporte de evaluación

```bash
python show_report.py
```

Muestra en terminal: accuracy por fold, varianza, precisión/recall/F1 por clase y matriz de confusión.

---

## Levantar la interfaz web

```bash
python app.py
```

Abrir en el navegador: `http://127.0.0.1:5000`

La interfaz permite:
- Ingresar **asunto** y **descripción** del ticket
- Obtener la **categoría predicha** con ID de ticket autogenerado
- Ver **barras de confianza** con probabilidad por clase

---

## Técnicas implementadas

### Preprocesamiento (`src/preprocessing.py`)
1. **Normalización**: conversión a minúsculas, eliminación de caracteres especiales
2. **Tokenización**: extracción de tokens alfanuméricos con regex `\b\w+\b`
3. **Eliminación de stopwords**: lista curada de 90+ palabras vacías en español
4. **Stemming**: NLTK SnowballStemmer en español (fallback manual si NLTK no disponible)

### Bag of Words (`src/naive_bayes.py`)
El vocabulario se construye durante el entrenamiento contando frecuencias de tokens por clase. Cada documento se representa como un vector de frecuencias de palabras.

### Naive Bayes Multinomial
Clasificación por máximo logaritmo de probabilidad posterior:

```
log P(c|d) ∝ log P(c) + Σ f(w,d) · log P(w|c)
```

### Laplace Smoothing
Para evitar probabilidad cero en palabras no vistas:

```
P(w|c) = (N(w,c) + α) / (N(c) + α·|V|)
```

Donde `α=1.0` por defecto y `|V|` es el tamaño del vocabulario.

### Suma de logaritmos
Se usa `log(P)` en lugar de multiplicar probabilidades para evitar underflow numérico con documentos largos.

### K-Fold Cross Validation (`src/cross_validation.py`)
- Implementado manualmente con estratificación por clase
- K=5 por defecto (configurable)
- Promedia accuracy, macro F1 y métricas por clase entre folds

---

## Dataset

**Archivo**: `data/tickets_dataset.csv`  
**Registros**: 10,000 tickets balanceados (2,000 por categoría)  
**Formato**: CSV con columnas `subject`, `description`, `category`  
**Generado con**: `python scripts/generate_dataset.py`

---

## Tecnologías

| Componente | Tecnología |
|---|---|
| Backend / Motor de inferencia | Python 3.x |
| Preprocesamiento NLP | NLTK (stemming + stopwords) |
| Servidor web | Flask 3.0.3 |
| Frontend | HTML5 + CSS3 + JavaScript (vanilla) |
| Serialización del modelo | JSON |
