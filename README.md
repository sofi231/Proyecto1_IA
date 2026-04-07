# Proyecto 1 IA - Clasificador de Tickets con Naive Bayes

Este proyecto implementa un **clasificador de tickets** en cinco categorias:

- Soporte Tecnico
- Facturacion
- Consulta General
- Queja
- Cancelacion

La solucion cumple con los requisitos tecnicos del curso:

- Motor de inferencia en **Python**
- Naive Bayes **implementado manualmente** (sin scikit-learn, TensorFlow, Keras, PyTorch, Hugging Face)
- **Bag of Words** con vocabulario construido desde el corpus
- **Laplace Smoothing** para $P(palabra|clase)$
- Inferencia por **suma de logaritmos** para evitar underflow
- **K-Fold Cross Validation manual (K=5 por defecto)**
- Matriz de confusion y metricas: Precision, Recall, F1 por clase, Accuracy global y Macro F1
- Modelo guardado en archivo JSON
- Interfaz web con HTML + CSS + JavaScript y backend con Flask

## Estructura del proyecto

```text
Proyecto1_IA/
	app.py
	train.py
	requirements.txt
	.gitignore
	data/
		sample_tickets.csv
	models/
	reports/
	src/
		__init__.py
		config.py
		preprocessing.py
		data.py
		naive_bayes.py
		metrics.py
		cross_validation.py
		training_service.py
		web_service.py
	templates/
		index.html
	static/
		styles.css
		app.js
```

## 1) Instalacion

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 2) Formato esperado del dataset

Archivo CSV con estas columnas minimas:

- `subject`
- `description`
- `category`

Ejemplo de categorias validas:

- Soporte Tecnico
- Facturacion
- Consulta General
- Queja
- Cancelacion

## 3) Entrenamiento + evaluacion K-Fold

```bash
python train.py --data data/sample_tickets.csv --k 5
```

Esto genera:

- Modelo en `models/nb_model.json`
- Reporte de evaluacion en `reports/kfold_report.json`

## 4) Levantar interfaz web

```bash
python app.py
```

Luego abre en tu navegador:

```text
http://127.0.0.1:5000
```

## 5) Flujo recomendado de trabajo por partes

1. Colocar dataset real en `data/`.
2. Ejecutar entrenamiento con K-Fold.
3. Analizar `reports/kfold_report.json`.
4. Reentrenar ajustando preprocesamiento y alpha (Laplace).
5. Levantar interfaz y probar casos reales.

## Notas academicas

- El clasificador usa **Multinomial Naive Bayes** sobre frecuencias de palabras.
- La prediccion se calcula con:

$$
\log P(c|d) \propto \log P(c) + \sum_i f_{i,d}\log P(w_i|c)
$$

- Donde con Laplace:

$$
P(w_i|c) = \frac{N_{w_i,c}+\alpha}{N_c + \alpha|V|}
$$

con $\alpha=1$ por defecto y $|V|$ el tamano del vocabulario.