"""
Genera un dataset sintético de tickets de soporte con 10,000+ registros.
Uso: python scripts/generate_dataset.py
Salida: data/tickets_dataset.csv
"""
import csv
import random
from pathlib import Path

random.seed(42)

# ---------------------------------------------------------------------------
# Plantillas y vocabulario por categoría
# ---------------------------------------------------------------------------

# SOPORTE TECNICO -----------------------------------------------------------
ST_SUBJECTS = [
    "No puedo iniciar sesión",
    "Error al abrir la aplicación",
    "El sistema no responde",
    "Problema con la contraseña",
    "La app se cierra inesperadamente",
    "Error 500 en el servidor",
    "No carga el panel de control",
    "Pantalla en blanco después de login",
    "Falla en la sincronización de datos",
    "Problema con la instalación",
    "La actualización falló",
    "Error de conexión con el servidor",
    "No puedo subir archivos",
    "El módulo de reportes no funciona",
    "Problema de rendimiento en la plataforma",
    "Error al guardar cambios",
    "No recibo correos de confirmación",
    "La integración con terceros no funciona",
    "Error en la autenticación de dos factores",
    "El sistema está muy lento",
    "No puedo restablecer mi contraseña",
    "Fallo al exportar datos",
    "El chat de soporte no carga",
    "Error al procesar solicitud",
    "Incompatibilidad con mi navegador",
    "La API devuelve errores",
    "No puedo acceder desde dispositivo móvil",
    "El historial de actividad desapareció",
    "Error al imprimir documentos",
    "La notificación push no llega",
]

ST_TEMPLATES = [
    "Desde {tiempo} el sistema {falla} cuando intento {accion}. He probado {solucion} pero el problema persiste. El error que aparece es {error}.",
    "Estoy experimentando {falla} en la plataforma. Al intentar {accion} recibo el mensaje '{error}'. Mi sistema operativo es {so} y uso el navegador {browser}.",
    "El módulo de {modulo} dejó de funcionar {tiempo}. Cuando hago clic en {accion} el sistema {falla}. Necesito resolver esto urgentemente.",
    "Reporto un problema técnico: {falla} al {accion}. He reiniciado la sesión {repeticiones} veces sin éxito. Código de error: {error}.",
    "Mi cuenta presenta {falla}. No puedo {accion} desde hace {tiempo}. Esto está afectando mi trabajo diariamente.",
    "La aplicación muestra '{error}' cada vez que intento {accion}. El problema comenzó {tiempo} sin ningún cambio de mi parte.",
    "Solicito asistencia técnica por {falla} en el sistema. El proceso de {accion} se interrumpe con el error {error}.",
    "Tras la última actualización, {falla} al realizar {accion}. Antes funcionaba correctamente. Requiero soporte técnico.",
    "Problema detectado: {falla} en {modulo}. Al ejecutar {accion} el sistema se congela. Mi versión es {version}.",
    "No logro {accion} debido a {falla}. El sistema devuelve '{error}'. He verificado mi conexión a internet sin cambios.",
]

ST_FALLAS = ["un error crítico", "una falla constante", "bloqueos frecuentes", "un error de acceso",
             "problemas de carga", "fallos intermitentes", "un error de autenticación",
             "una pantalla de error", "una falla de sincronización", "errores de validación"]
ST_ACCIONES = ["iniciar sesión", "acceder al módulo", "guardar datos", "generar el reporte",
               "subir archivos", "actualizar la información", "exportar registros",
               "ejecutar la búsqueda", "confirmar el pedido", "verificar el estado"]
ST_ERRORES = ["Error 403 Forbidden", "Error 500 Internal Server Error", "Error 404 Not Found",
              "Timeout de conexión", "Error de autenticación", "Sesión expirada",
              "Error de validación de datos", "Fallo de red", "Error de base de datos",
              "Código de error: 0x800704CF"]
ST_TIEMPOS = ["ayer por la mañana", "desde hace dos días", "esta semana", "desde el lunes pasado",
              "hace unas horas", "desde la actualización", "desde el inicio del mes",
              "desde el viernes", "en las últimas 24 horas", "repentinamente hoy"]
ST_SOLUCIONES = ["borrar caché y cookies", "reiniciar el navegador", "usar otro dispositivo",
                 "vaciar el historial", "desinstalar y reinstalar", "revisar el antivirus"]
ST_MODULOS = ["facturación", "reportes", "administración de usuarios", "gestión de inventario",
              "control de accesos", "dashboard analítico", "notificaciones", "configuración"]
ST_SO = ["Windows 11", "Windows 10", "macOS Ventura", "Ubuntu 22.04", "Android 13", "iOS 16"]
ST_BROWSERS = ["Chrome", "Firefox", "Edge", "Safari", "Opera"]
ST_VERSIONES = ["v3.2.1", "v4.0.0", "v2.8.5", "la más reciente", "v3.9.2"]
ST_REPETICIONES = ["tres", "cuatro", "varias", "múltiples", "más de cinco"]

def gen_st():
    tpl = random.choice(ST_TEMPLATES)
    return tpl.format(
        falla=random.choice(ST_FALLAS),
        accion=random.choice(ST_ACCIONES),
        error=random.choice(ST_ERRORES),
        tiempo=random.choice(ST_TIEMPOS),
        solucion=random.choice(ST_SOLUCIONES),
        modulo=random.choice(ST_MODULOS),
        so=random.choice(ST_SO),
        browser=random.choice(ST_BROWSERS),
        version=random.choice(ST_VERSIONES),
        repeticiones=random.choice(ST_REPETICIONES),
    )

# FACTURACION ---------------------------------------------------------------
FAC_SUBJECTS = [
    "Cobro duplicado en mi cuenta",
    "Factura incorrecta del mes",
    "Solicitud de reembolso",
    "No reconozco un cargo",
    "Error en el monto facturado",
    "Pago no registrado",
    "Necesito factura con datos fiscales",
    "Mi tarjeta fue cobrada dos veces",
    "El descuento no se aplicó",
    "Cambio de método de pago",
    "Solicitud de nota de crédito",
    "Cargo indebido en mi cuenta",
    "No puedo descargar mi factura",
    "Mi plan fue cambiado sin autorización",
    "Cobro por servicio no contratado",
    "Devolución de dinero urgente",
    "La fecha de corte no es correcta",
    "No recibí comprobante de pago",
    "Me cobraron penalización injusta",
    "Quiero factura electrónica",
]

FAC_TEMPLATES = [
    "El {mes} pasado me realizaron un cobro de {monto} que no corresponde a mi plan {plan}. Necesito que revisen la factura y procesen un reembolso.",
    "Detecté un cargo duplicado de {monto} en mi estado de cuenta con fecha {fecha}. Solicito la devolución inmediata del monto cobrado incorrectamente.",
    "Mi factura del {mes} muestra {monto} pero según mi plan {plan} debería ser {monto2}. Requiero una factura rectificada.",
    "Realicé un pago de {monto} el {fecha} pero el sistema sigue mostrando mi cuenta como pendiente. Adjunto comprobante de transferencia.",
    "Se realizó un cobro no autorizado de {monto} a mi {metodo}. No reconozco esta transacción y solicito investigación urgente.",
    "El descuento promocional del {descuento}% no fue aplicado en mi factura de {mes}. El monto cobrado fue {monto} en lugar de {monto2}.",
    "Solicito nota de crédito por cobro incorrecto de {monto} correspondiente al período {mes}. Mi número de cuenta es {cuenta}.",
    "Mi tarjeta {metodo} fue debitada dos veces por {monto} el {fecha}. Una de las transacciones debe ser revertida.",
    "Necesito factura electrónica del servicio {plan} por el período {mes} para mis registros contables. El monto es {monto}.",
    "Recibí un cargo extra de {monto} que no está contemplado en mi contrato del plan {plan}. Solicito explicación y devolución.",
]

FAC_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
             "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
FAC_MONTOS = ["Q150.00", "Q299.99", "Q450.00", "Q89.99", "Q1,200.00", "Q75.50",
              "Q349.00", "Q599.99", "Q125.00", "Q2,500.00"]
FAC_MONTOS2 = ["Q99.99", "Q199.99", "Q349.00", "Q59.99", "Q900.00", "Q50.00"]
FAC_PLANES = ["Básico", "Premium", "Empresarial", "Starter", "Pro", "Business"]
FAC_FECHAS = ["el 5 de marzo", "el 12 de enero", "el 28 del mes pasado",
              "el primer día del mes", "hace tres días", "el 15 de febrero"]
FAC_METODOS = ["tarjeta Visa", "tarjeta Mastercard", "cuenta bancaria", "débito automático"]
FAC_DESCUENTOS = ["10", "15", "20", "25", "30"]
FAC_CUENTAS = ["#001234", "#009876", "#005567", "#007890"]

def gen_fac():
    tpl = random.choice(FAC_TEMPLATES)
    return tpl.format(
        mes=random.choice(FAC_MESES),
        monto=random.choice(FAC_MONTOS),
        monto2=random.choice(FAC_MONTOS2),
        plan=random.choice(FAC_PLANES),
        fecha=random.choice(FAC_FECHAS),
        metodo=random.choice(FAC_METODOS),
        descuento=random.choice(FAC_DESCUENTOS),
        cuenta=random.choice(FAC_CUENTAS),
    )

# CONSULTA GENERAL ----------------------------------------------------------
CG_SUBJECTS = [
    "Información sobre planes disponibles",
    "Horarios de atención al cliente",
    "Cómo funciona el proceso de registro",
    "Diferencia entre planes",
    "Consulta sobre características del servicio",
    "Pregunta sobre compatibilidad",
    "Información sobre período de prueba",
    "Cómo integrar con otras herramientas",
    "Opciones de pago disponibles",
    "Límites del plan actual",
    "Consulta sobre política de privacidad",
    "Información sobre tiempo de respuesta de soporte",
    "Cómo agregar usuarios al equipo",
    "Funcionalidades del plan empresarial",
    "Consulta sobre almacenamiento disponible",
    "Qué incluye el mantenimiento",
    "Información sobre certificaciones",
    "Opciones de idioma de la plataforma",
    "Cómo cambiar de plan",
    "Consulta sobre contratos y plazos",
]

CG_TEMPLATES = [
    "Me gustaría obtener información sobre {tema}. ¿Podrían explicarme {pregunta}? Estoy evaluando si el servicio se adapta a mis necesidades.",
    "Tengo una consulta sobre {tema}. Específicamente, quisiera saber {pregunta}. Esto es importante para tomar una decisión de compra.",
    "Quisiera conocer más detalles sobre {tema}. En particular, {pregunta}. Agradezco su respuesta a la brevedad.",
    "Antes de contratar el servicio, necesito aclarar {pregunta} relacionada con {tema}. ¿Podrían orientarme?",
    "Como cliente potencial, tengo dudas sobre {tema}. Mi consulta específica es: {pregunta}.",
    "Solicito información sobre {tema}. ¿{pregunta}? Esto me ayudará a entender mejor el servicio.",
    "Para evaluar su plataforma correctamente, necesito saber {pregunta} sobre {tema}. Gracias de antemano.",
    "Me interesa su servicio pero tengo una duda: {pregunta}. Esto es relacionado con {tema}.",
    "¿Podrían proporcionarme información sobre {tema}? En especial, {pregunta}. Es fundamental para mi decisión.",
    "Necesito orientación sobre {tema}. La pregunta concreta es: {pregunta}. Espero su pronta respuesta.",
]

CG_TEMAS = [
    "los planes de suscripción disponibles",
    "las funcionalidades de la plataforma",
    "el período de prueba gratuito",
    "los horarios de atención",
    "las integraciones con herramientas externas",
    "las opciones de almacenamiento",
    "los métodos de pago aceptados",
    "la política de cancelación",
    "la seguridad y privacidad de datos",
    "el proceso de migración de datos",
]

CG_PREGUNTAS = [
    "¿cuántos usuarios puedo incluir en el plan básico?",
    "¿el sistema es compatible con dispositivos móviles?",
    "¿tienen soporte en español las 24 horas?",
    "¿cómo se realiza la migración de datos desde otra plataforma?",
    "¿cuál es el tiempo de respuesta promedio del soporte?",
    "¿se puede personalizar la interfaz según la identidad corporativa?",
    "¿ofrecen capacitación para nuevos usuarios?",
    "¿cuánto espacio de almacenamiento incluye cada plan?",
    "¿existe un período de prueba sin costo?",
    "¿el contrato tiene permanencia mínima?",
    "¿qué integraciones nativas están disponibles?",
    "¿cómo funciona el proceso de facturación mensual?",
    "¿pueden emitir facturas con datos fiscales de Guatemala?",
    "¿el sistema tiene certificación de seguridad ISO?",
]

def gen_cg():
    tpl = random.choice(CG_TEMPLATES)
    return tpl.format(
        tema=random.choice(CG_TEMAS),
        pregunta=random.choice(CG_PREGUNTAS),
    )

# QUEJA ---------------------------------------------------------------------
QJ_SUBJECTS = [
    "Pésima atención recibida",
    "Agente irrespetuoso durante llamada",
    "Llevo semanas sin solución",
    "Respuestas automatizadas inútiles",
    "Mi problema fue cerrado sin resolverse",
    "El soporte no sabe lo que hace",
    "Tiempo de espera inaceptable",
    "Me transfirieron múltiples veces sin ayuda",
    "Promesas incumplidas por el equipo de soporte",
    "El servicio no cumple lo que promete",
    "Fui ignorado por el soporte",
    "Servicio degradado sin comunicación previa",
    "Atención deficiente y poco profesional",
    "Mi ticket fue cerrado incorrectamente",
    "Nadie responde mis correos",
    "El agente fue condescendiente",
    "Cansado del pésimo servicio",
    "Problema recurrente sin solución definitiva",
    "El servicio ha empeorado notablemente",
    "Exijo una solución inmediata",
]

QJ_TEMPLATES = [
    "Estoy muy {emocion} con el servicio que he recibido. Mi ticket #{numero} lleva {tiempo} sin {estado}. Esto es completamente {calificativo} y exijo una {demanda}.",
    "El agente {agente} con quien hablé el {fecha} fue {comportamiento}. No solo no resolvió mi problema sino que {accion_negativa}. Solicito una {demanda}.",
    "Es la {vez} vez que reporto el mismo problema y nadie lo ha resuelto. Llevo {tiempo} esperando una {demanda}. El nivel de servicio es {calificativo}.",
    "Nunca pensé que un servicio profesional pudiera ser tan {calificativo}. Mi caso {numero} fue cerrado sin {estado}. Exijo {demanda} de inmediato.",
    "Estoy {emocion} con la falta de respuesta de su equipo. Envié {cantidad} correos sin obtener respuesta en {tiempo}. Esto afecta directamente mi negocio.",
    "El soporte técnico demostró ser completamente {calificativo} al manejar mi caso. Me dieron {cantidad} respuestas automatizadas sin {estado}.",
    "Tras {tiempo} de espera y {cantidad} comunicaciones, mi problema sigue sin resolverse. El servicio prestado ha sido {calificativo}. Necesito {demanda}.",
    "Me resulta {calificativo} que, siendo cliente desde hace {antiguedad}, no reciba la atención que merece mi caso #{numero}.",
    "El trato recibido por parte del equipo fue {comportamiento}. Esperaba profesionalismo y recibí {calificativo} servicio. Exijo {demanda}.",
    "Presento queja formal por el servicio {calificativo} recibido. Mi solicitud lleva {tiempo} sin {estado}. Evaluaré cambiar de proveedor.",
]

QJ_EMOCIONES = ["decepcionado", "frustrado", "indignado", "molesto", "furioso", "insatisfecho"]
QJ_NUMEROS = ["#45231", "#67890", "#12345", "#98765", "#54321", "#11111"]
QJ_TIEMPOS = ["más de una semana", "dos semanas", "un mes", "varios días", "tres semanas",
              "más de diez días", "desde el mes pasado"]
QJ_ESTADOS = ["recibir respuesta", "ser atendido", "obtener solución", "ser escalado correctamente"]
QJ_CALIFICATIVOS = ["inaceptable", "deplorable", "deficiente", "lamentable", "vergonzoso", "pésimo"]
QJ_DEMANDAS = ["disculpa formal", "solución inmediata", "escalación urgente",
               "compensación", "llamada del supervisor", "respuesta formal por escrito"]
QJ_AGENTES = ["el agente", "la persona", "el representante", "el técnico", "el asesor"]
QJ_COMPORTAMIENTOS = ["irrespetuoso", "condescendiente", "poco profesional", "indiferente", "grosero"]
QJ_ACCIONES_NEG = ["me cortó la llamada", "me puso en espera indefinida",
                   "cerró el ticket prematuramente", "no escuchó mis argumentos",
                   "me transfirió sin explicación"]
QJ_VECES = ["segunda", "tercera", "cuarta", "quinta"]
QJ_CANTIDADES = ["tres", "cuatro", "cinco", "varios", "numerosos"]
QJ_FECHAS = ["el lunes", "la semana pasada", "ayer", "el martes por la tarde"]
QJ_ANTIGUEDADES = ["dos años", "un año", "seis meses", "año y medio", "tres años"]

def gen_qj():
    tpl = random.choice(QJ_TEMPLATES)
    return tpl.format(
        emocion=random.choice(QJ_EMOCIONES),
        numero=random.choice(QJ_NUMEROS),
        tiempo=random.choice(QJ_TIEMPOS),
        estado=random.choice(QJ_ESTADOS),
        calificativo=random.choice(QJ_CALIFICATIVOS),
        demanda=random.choice(QJ_DEMANDAS),
        agente=random.choice(QJ_AGENTES),
        fecha=random.choice(QJ_FECHAS),
        comportamiento=random.choice(QJ_COMPORTAMIENTOS),
        accion_negativa=random.choice(QJ_ACCIONES_NEG),
        vez=random.choice(QJ_VECES),
        cantidad=random.choice(QJ_CANTIDADES),
        antiguedad=random.choice(QJ_ANTIGUEDADES),
    )

# CANCELACION ---------------------------------------------------------------
CAN_SUBJECTS = [
    "Solicitud de cancelación de cuenta",
    "Dar de baja mi suscripción",
    "Cancelar plan inmediatamente",
    "Solicito cierre de mi cuenta",
    "Baja definitiva del servicio",
    "No deseo renovar mi plan",
    "Terminar contrato de servicio",
    "Cancelar membresía activa",
    "Solicitud de desactivación de cuenta",
    "Confirmar cancelación de suscripción",
    "Anular renovación automática",
    "Cancelar todos los servicios contratados",
    "Solicitud de portabilidad y baja",
    "No quiero continuar con el servicio",
    "Cancelar plan antes de la renovación",
    "Solicitar eliminación de datos y cuenta",
    "Terminar relación comercial",
    "Dar de baja plan anual",
    "Cancelar trial de prueba",
    "Solicito confirmación de cancelación",
]

CAN_TEMPLATES = [
    "Por medio del presente, solicito la {accion} de mi cuenta con efecto {momento}. Mi razón principal es {razon}. Por favor confirmen la {accion} por correo.",
    "Deseo {accion} mi suscripción al plan {plan}. {razon}. Necesito que el proceso se complete antes de {fecha} para evitar cargos adicionales.",
    "Me dirijo a ustedes para solicitar formalmente la {accion} de todos los servicios contratados. La decisión se debe a {razon}.",
    "Solicito dar de baja mi cuenta de manera {modo}. {razon}. Agradezco que confirmen la {accion} y la fecha efectiva.",
    "He tomado la decisión de {accion} el servicio debido a {razon}. Por favor procedan con el trámite a la brevedad.",
    "Requiero la {accion} inmediata de mi plan {plan}. {razon}. Necesito asegurarme de que no se realice ningún cobro futuro.",
    "A partir de {fecha}, ya no deseo continuar con el servicio. {razon}. Solicito {accion} y la eliminación de mis datos personales.",
    "Por razones {razon}, he decidido {accion} mi cuenta. Agradezco el servicio prestado pero no continuaré como cliente.",
    "Notifico mi intención de {accion} el servicio contratado. {razon}. Favor confirmar el proceso por email.",
    "Solicito {accion} de mi suscripción antes de la próxima fecha de renovación {fecha}. {razon}.",
]

CAN_ACCIONES = ["cancelación", "baja", "desactivación", "terminación", "cierre"]
CAN_PLANES = ["Básico", "Premium", "Empresarial", "Pro", "Mensual", "Anual"]
CAN_MOMENTOS = ["inmediato", "al finalizar el ciclo de facturación", "al término del mes", "al vencimiento del contrato"]
CAN_RAZONES = [
    "encontré una alternativa más económica",
    "ya no necesito el servicio",
    "el servicio no cumplió mis expectativas",
    "problemas económicos que me obligan a reducir gastos",
    "mi empresa cambió de proveedor",
    "el plan no se adapta a mis necesidades actuales",
    "la relación costo-beneficio no es favorable",
    "decidí usar una solución interna",
    "el servicio presenta demasiados fallos técnicos",
    "no utilizo todas las funcionalidades incluidas",
]
CAN_FECHAS = ["el 1 del próximo mes", "antes del 30", "el 15 de este mes",
              "esta semana", "antes de la renovación automática"]
CAN_MODOS = ["definitiva", "temporal", "inmediata"]

def gen_can():
    tpl = random.choice(CAN_TEMPLATES)
    return tpl.format(
        accion=random.choice(CAN_ACCIONES),
        plan=random.choice(CAN_PLANES),
        momento=random.choice(CAN_MOMENTOS),
        razon=random.choice(CAN_RAZONES),
        fecha=random.choice(CAN_FECHAS),
        modo=random.choice(CAN_MODOS),
    )

# ---------------------------------------------------------------------------
# Generación del dataset
# ---------------------------------------------------------------------------

CATEGORIES = {
    "Soporte Tecnico":  (ST_SUBJECTS,  gen_st),
    "Facturacion":      (FAC_SUBJECTS, gen_fac),
    "Consulta General": (CG_SUBJECTS,  gen_cg),
    "Queja":            (QJ_SUBJECTS,  gen_qj),
    "Cancelacion":      (CAN_SUBJECTS, gen_can),
}

PER_CATEGORY = 2000  # 5 × 2000 = 10,000 registros

output_path = Path(__file__).parent.parent / "data" / "tickets_dataset.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)

rows = []
for category, (subjects, desc_fn) in CATEGORIES.items():
    for i in range(PER_CATEGORY):
        subject = random.choice(subjects)
        description = desc_fn()
        rows.append({"subject": subject, "description": description, "category": category})

random.shuffle(rows)

with output_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["subject", "description", "category"])
    writer.writeheader()
    writer.writerows(rows)

print(f"Dataset generado: {output_path}")
print(f"Total registros: {len(rows)}")

from collections import Counter
dist = Counter(r["category"] for r in rows)
for cat, count in sorted(dist.items()):
    print(f"  {cat}: {count}")
