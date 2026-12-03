"""Build the Spanish explanatory guide using the recorded final experiment.

Run with the Codex bundled Python (reportlab). Generate the PNG figures first
with generar_graficas_es.py in the existing benchmark environment.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import hashlib
import json
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "token-budget-selector"
OUT = ROOT / "output/pdf"
OUT.mkdir(parents=True, exist_ok=True)
PDF = OUT / "Explicacion_proyecto_LLM_Token_Optimization.pdf"
RESULTS = MOD / "results/gemini-final"
A = json.loads((RESULTS / "aggregate.json").read_text(encoding="utf-8"))
CONFIG = json.loads((MOD / "config/benchmark.json").read_text(encoding="utf-8"))
CHECK = json.loads((RESULTS / "integrity_check.json").read_text(encoding="utf-8"))
assert A["complete_run"] and A["completed"] == 1053 and not A["simulated"]
assert CHECK["raw_sha256"] == hashlib.sha256((RESULTS / "raw.jsonl").read_bytes()).hexdigest()
NAMES = {"full": "Completo", "knapsack": "Mochila 0/1", "coverage": "Cobertura", "top-k": "Top-k", "MMR": "MMR"}
SIZES = ["small", "medium", "large"]
LABELS = {"small": "Pequeño", "medium": "Mediano", "large": "Grande"}

for name, filename in [("TNR", "times.ttf"), ("TNR-Bold", "timesbd.ttf"), ("TNR-Italic", "timesi.ttf"), ("TNR-BoldItalic", "timesbi.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(Path("C:/Windows/Fonts") / filename)))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-Bold", italic="TNR-Italic", boldItalic="TNR-BoldItalic")
ST = getSampleStyleSheet()
ST.add(ParagraphStyle(name="BodyES", fontName="TNR", fontSize=12, leading=14.4, spaceAfter=6))
ST.add(ParagraphStyle(name="TitleES", fontName="TNR-Bold", fontSize=19, leading=22, spaceAfter=9))
ST.add(ParagraphStyle(name="HeadES", fontName="TNR-Bold", fontSize=15, leading=18, spaceAfter=9, keepWithNext=True))
ST.add(ParagraphStyle(name="SubES", fontName="TNR-Bold", fontSize=12, leading=14.4, spaceBefore=8, spaceAfter=5, keepWithNext=True))
ST.add(ParagraphStyle(name="NoteES", fontName="TNR", fontSize=10, leading=12, spaceAfter=6))
ST.add(ParagraphStyle(name="CaptionES", fontName="TNR-Italic", fontSize=10, leading=12, spaceBefore=3, spaceAfter=8))
ST.add(ParagraphStyle(name="CellES", fontName="TNR", fontSize=10.5, leading=12.4))
ST.add(ParagraphStyle(name="CellRightES", parent=ST["CellES"], alignment=TA_RIGHT))
ST.add(ParagraphStyle(name="CellHeadES", parent=ST["CellES"], fontName="TNR-Bold", textColor=white))
ST.add(ParagraphStyle(name="CodeES", fontName="TNR", fontSize=10, leading=12.6, spaceAfter=4, leftIndent=10))
ST.add(ParagraphStyle(name="FormulaES", fontName="TNR", fontSize=12, leading=24, spaceBefore=2, spaceAfter=10))
story = []
W = 468


def g(w, m, b=600):
    return next(x for x in A["groups"] if x["workload"] == w and x["method"] == m and x["budget"] == (None if m == "full" else b))


def num(x, places=1):
    return f"{x:,.{places}f}".replace(",", " ").replace(".", ",")


def p(text, style="BodyES"):
    story.append(Paragraph(text, ST[style]))


def h(text):
    p(text, "HeadES")


def sub(text):
    p(text, "SubES")


def source(text):
    p("<i>Fuente:</i> " + text, "NoteES")


def table(headers, rows, widths, numeric=()):
    content = [[Paragraph(str(v), ST["CellHeadES"]) for v in headers]]
    for row in rows:
        content.append([Paragraph(str(v), ST["CellRightES"] if i in numeric else ST["CellES"]) for i, v in enumerate(row)])
    t = Table(content, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), HexColor("#254A63")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [white, HexColor("#F3F5F6")]),
        ("GRID", (0,0), (-1,-1), .45, HexColor("#D9D9D9")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 7))


def fig(name, caption, width=W):
    path = OUT / "graficas" / (name + ".png")
    iw, ih = ImageReader(str(path)).getSize()
    im = Image(str(path), width=width, height=width*ih/iw)
    im.hAlign = "CENTER"
    story.append(KeepTogether([im, Paragraph(caption, ST["CaptionES"])]))


def page():
    story.append(PageBreak())


def flow():
    d = Drawing(W, 66)
    labels = [("XML", "oficial"), ("Fragmentos", "y grafo"), ("Índice", "TF-IDF"), ("Selección", "y conteo"), ("Gemini", "respuesta"), ("Rúbrica", "y reporte")]
    for i, pair in enumerate(labels):
        x = i*80
        d.add(Rect(x, 9, 68, 44, fillColor=HexColor("#F3F5F6"), strokeColor=HexColor("#9AA5AC"), strokeWidth=.65))
        for j, s in enumerate(pair):
            d.add(String(x+34, 36-j*13, s, textAnchor="middle", fontName="TNR", fontSize=10))
        if i < 5:
            d.add(Line(x+69, 31, x+78, 31, strokeColor=black, strokeWidth=.7))
            d.add(Polygon([x+78,31,x+74,33,x+74,29], fillColor=black, strokeColor=black))
    story.append(d)


# Page 1: reader-oriented opening.
p("Selección de contexto para LLM", "TitleES")
p("Proyecto LLM-Token-Optimization<br/>Guía del proyecto, la implementación y los resultados", "BodyES")
p("TC2038. Análisis y diseño de algoritmos avanzados<br/>Evaluación cerrada al 2 de diciembre de 2026", "NoteES")
sub("La idea en una frase")
p("El sistema elige qué partes de un documento enviar a Gemini para responder una pregunta con menos tokens, procurando conservar juntas las reglas y sus excepciones.")
sub("Qué se construyó y qué se encontró")
p("Se implementó un selector que combina un grafo de dependencias, representaciones TF-IDF y optimización de cobertura. Se comparó con documento completo, Mochila 0/1, Top-k y MMR. La evaluación real terminó con <b>1 053 respuestas</b>, 351 por tamaño de documento, sin condiciones pendientes. [R1, R3]")
p("Con el presupuesto principal de 600 tokens de contexto, cobertura ahorró <b>73,75 %, 94,59 % y 98,41 %</b> de tokens de entrada en los tamaños pequeño, mediano y grande. Sin embargo, no alcanzó todos los umbrales de calidad en ninguno de los tres. El resultado más importante es que <b>optimizar la cobertura del texto no basta para conservar todos los hechos que exige una pregunta</b>. [R1, R2]")
p("El selector sí respetó el presupuesto real de contexto y las dependencias declaradas. Sus decisiones fueron idénticas entre repeticiones con la misma entrada y orden. Estas propiedades describen al algoritmo; la calidad de las respuestas se mide por separado. [R5]")
sub("Cómo leer esta guía")
p("Las páginas 2 a 5 explican el funcionamiento y el experimento. Las páginas 6 a 10 presentan resultados y gráficas. La página 11 analiza un caso real de fallo, la 12 reúne validación y reproducción, la 13 ayuda a exponerlo y la 14 contiene el entorno técnico y las fuentes.")
p("Todas las gráficas se construyen a partir del experimento real completo. La simulación se utiliza para comprobar el flujo del programa y no se mezcla con los resultados de Gemini.", "NoteES")
page()

h("1. Problema y recorrido del sistema")
p("Enviar un documento completo en cada pregunta repite contenido que muchas veces no se necesita. El proyecto busca reducir esa entrada sin perder información esencial. La dificultad es elegir fragmentos relevantes, evitar repeticiones y conservar relaciones como una regla con su excepción.")
p("<b>Entrada:</b> un documento dividido en fragmentos, una pregunta, dependencias anotadas y un presupuesto B. <b>Salida:</b> los fragmentos seleccionados en orden documental, la respuesta del modelo y sus métricas. Un token es una unidad de texto del modelo; no equivale siempre a una palabra.")
flow()
for title, text in [
    ("Preparar el documento", "El XML oficial se normaliza y se divide por oraciones completas. Cada fragmento conserva un identificador, su texto y encabezados de contexto."),
    ("Representar el contenido", "TF-IDF convierte fragmentos y pregunta en vectores de 4 096 dimensiones. La similitud coseno estima relevancia y parecido entre fragmentos."),
    ("Elegir y comprobar", "El algoritmo selecciona bajo un costo estimado. Después, countTokens mide el contexto exacto y se retiran unidades completas si hace falta."),
    ("Responder y evaluar", "Gemini recibe la pregunta y el contexto seleccionado. Se le pide citar identificadores y abstenerse si falta información. Las respuestas de referencia se usan después para evaluar y no se envían al modelo.")]:
    p(f"<b>{title}.</b> {text}")
table(["Etapa", "Aporte"], [
    ["M1 y M2", "TF-IDF determinista, dependencias, cobertura, CELF y benchmark sintético."],
    ["M3", "Presupuestos medidos, rúbrica, criterios de calidad y umbrales fijados."],
    ["M4", "Gemini, Mochila 0/1, documentos reales, repeticiones, recuperación y reportes."]
], [75,393])
source("implementación y protocolo [R3]; preparación y referencias [R4].")
page()

h("2. El algoritmo propuesto, paso a paso")
sub("Agrupar lo que debe viajar junto")
p("El grafo tiene un nodo por fragmento. Una arista indica que dos fragmentos se seleccionan juntos o se excluyen juntos. Union-find obtiene sus componentes conexas: cada componente se vuelve un bloque indivisible. Si A depende de B y B de C, los tres quedan en el mismo bloque.")
p("Las relaciones se anotan a partir de la estructura del documento; el sistema no descubre automáticamente todas las dependencias de significado. Se agrupan las oraciones de un párrafo y algunos pares explícitos de permiso/cierre y regla/exención. [R3, R4]")
sub("Cubrir información sin pagar repetidamente por lo mismo")
p("La función objetivo mide la cobertura ponderada:")
p("f(S) = Σ<sub size='8'>i</sub> r<sub size='8'>i</sub> max<sub size='8'>j en S</sub> s<sub size='8'>ij</sub>", "FormulaES")
p("Aquí S es el conjunto elegido, r es la relevancia respecto a la pregunta y s es la similitud entre fragmentos. Cada fragmento cuenta según lo bien que lo representa alguno de los seleccionados.")
p("La función tiene rendimientos decrecientes: un fragmento parecido a otro ya elegido aporta menos información nueva. CELF usa una cola de prioridad para escoger el bloque con mayor <b>ganancia marginal por costo</b>, recalculando una prioridad solo cuando puede cambiar la siguiente decisión. Al final compara lo obtenido con el mejor bloque individual factible.")
table(["Ejemplo didáctico", "Costo supuesto"], [
    ["Regla: solo encender fuego en lugares designados", "55"],
    ["Excepción o cierre: restricciones por peligro alto", "35"],
    ["Bloque completo de ambas piezas", "90"],
    ["Presupuesto disponible B", "100"]
], [365,103], numeric=(1,))
p("Si se elige la regla del ejemplo, también debe entrar la pieza conectada: el bloque cuesta 90 y deja 10 disponibles. Los costos anteriores solo ilustran el mecanismo; no son mediciones del experimento.", "NoteES")
p("<b>Propiedades comprobadas:</b> se seleccionan bloques completos, el costo local no supera B y los desempates siguen índices fijos. CELF reproduce el criterio del greedy de referencia. La solución es heurística: estas propiedades no implican encontrar todos los hechos necesarios para contestar. [R3, R5]")
page()

h("3. Comparadores, presupuesto y complejidad")
table(["Método", "Qué decide", "Dependencias"], [
    ["Completo", "Envía todos los fragmentos. Es el baseline o referencia sin optimización.", "Incluye todo; no usa B."],
    ["Mochila 0/1", "Programación dinámica: maximiza la suma de relevancias bajo B.", "Trabaja con los mismos bloques de cobertura."],
    ["Cobertura", "CELF busca información adicional por unidad de costo.", "Selecciona bloques completos."],
    ["Top-k", "Ordena fragmentos por relevancia y agrega los que caben.", "Puede separar piezas conectadas."],
    ["MMR", "Equilibra relevancia y diversidad con λ = 0,7.", "Puede separar piezas conectadas."]
], [84,252,132])
p("Mochila es exacta para su objetivo <b>aditivo</b>, con los costos estimados. Cobertura usa un objetivo que descuenta redundancia. Por ello resuelven problemas distintos; una solución óptima de Mochila tampoco garantiza una respuesta correcta. La reparación posterior por tokens puede modificar la selección inicial.")
p("El costo local de un fragmento es el redondeo hacia arriba de sus bytes UTF-8 divididos entre tres. Incluye IDs, encabezados y separadores. Después se cuenta el contexto real. En cobertura y Mochila se retiran bloques completos; Top-k y MMR retiran fragmentos completos. <b>B limita solo el contexto</b>; instrucciones y pregunta sí se incluyen al medir el consumo total de entrada.")
table(["Etapa", "Orden de crecimiento y efecto"], [
    ["Union-find", "O((n + e) α(n)): prácticamente lineal en nodos y aristas."],
    ["Similitudes", "O(n²d) en tiempo y O(n²) en memoria para la matriz densa."],
    ["CELF", "Evita recálculos, pero su peor caso conserva una cota cúbica en n."],
    ["Mochila", "O(bB) en tiempo y memoria: b bloques y presupuesto entero B."]
], [91,377])
p("n es el número de fragmentos; e, el de aristas; d = 4 096. En el benchmark real se usan todos los candidatos. La poda a m = 200 pertenece al benchmark sintético anterior y no justifica afirmar escalabilidad lineal para la evaluación real. No se implementó paralelismo ni GPU. [R3, R7]", "NoteES")
page()

h("4. Cómo se hizo la evaluación real")
p('Se empleó texto oficial de <a href="https://www.govinfo.gov/bulkdata/CFR/2025/title-36/CFR-2025-title36-vol1.xml" color="#254A63">GovInfo, 36 CFR, volumen 1, edición 2025</a>, Parte 2. Se evalúa la comprensión de esa edición histórica. Las tres cargas están anidadas y añaden texto distractor manteniendo las mismas nueve preguntas en inglés. [R4]')
table(["Carga", "Secciones", "Fragmentos", "Tokens del contexto completo"], [
    ["Pequeña", "3", "41", "2 411"], ["Mediana", "12", "167", "11 643"], ["Grande", "35", "522", "39 983"]
], [83,76,88,221], numeric=(1,2,3))
p("Las nueve preguntas incluyen tres directas, tres sobre excepciones y tres que combinan incisos. Cada condición se repitió tres veces. Se probaron B = 150, 300 y 600; 600 es el presupuesto principal. Completo se genera una sola vez por pregunta, repetición y tamaño, y se comparte como referencia emparejada entre presupuestos.")
p("<b>Conteo:</b> 3 tamaños × 9 preguntas × 3 repeticiones × (1 completo + 4 métodos × 3 presupuestos) = <b>1 053 respuestas</b>. Cada grupo de método, tamaño y B tiene 27 observaciones; hay 39 grupos. [R1, R2]")
table(["Criterio fijado antes de ejecutar", "Umbral de éxito"], [
    ["Ahorro de tokens de entrada", "Al menos 50 % frente a completo."],
    ["Caída de exactitud", "Como máximo 5 puntos porcentuales."],
    ["Caída de completitud", "Como máximo 5 puntos porcentuales."],
    ["Consistencia de hechos", "Acuerdo de al menos 95 %."],
    ["Determinismo del selector", "100 % de coincidencia de IDs y orden."]
], [247,221])
p("<b>Exactitud:</b> proporción de respuestas con todos los hechos requeridos, sin contradicciones ni abstención. <b>Completitud:</b> fracción de hechos correctos por respuesta. <b>Consistencia:</b> acuerdo entre repeticiones sobre hechos presentes, omitidos o contradichos. La rúbrica es léxica y se complementa con 66 revisiones registradas por agente, no por un evaluador humano independiente. [R4, R5]")
p("Los umbrales son decisiones del equipo. No son cifras exigidas por las instrucciones académicas. [R2, R6]", "NoteES")
page()

h("5. Comparación principal con B = 600")
rows = []
for w in SIZES:
    for m in NAMES:
        z = g(w,m)
        rows.append([LABELS[w], NAMES[m], num(z["input_tokens"]["mean"],0), num(z["accuracy"]["mean"]*100), num(z["completeness"]["mean"]*100), str(z["broken_dependency_answers"])])
table(["Tamaño", "Método", "Entrada<br/>tokens", "Exactitud<br/>%", "Complet.<br/>%", "Con<br/>roturas"], rows, [64,91,83,81,81,68], numeric=(2,3,4,5))
p("Medias de 27 respuestas por fila. Completo no está limitado por B. Entrada incluye pregunta e instrucciones. La última columna cuenta respuestas con al menos una dependencia declarada rota, de 27 posibles; no equivale al número de respuestas incorrectas.", "NoteES")
p("En el tamaño pequeño, cobertura, Top-k y MMR alcanzan 88,9 % de exactitud y 94,4 % de completitud, pero solo cobertura conserva todas las dependencias anotadas entre esos tres. En el grande, Top-k y Mochila recuperan más hechos que cobertura; sus restricciones y objetivos son diferentes.")
p("Completo también puede fallar: en pequeño tiene 92,6 % de exactitud y 100 % de completitud. Una respuesta puede mencionar todos los hechos y aun así abstenerse; la rúbrica separa ambas métricas. Las revisiones concretas se conservan en el log. [R1, R5]")
source("aggregate.json y poster_primary.csv del experimento real [R1].")
page()

h("6. Qué pasa al reducir el presupuesto")
p("Cada panel mantiene el tamaño del documento y cambia B. Una línea más alta representa más hechos recuperados. La línea discontinua corresponde a enviar el documento completo.")
fig("calidad_por_presupuesto_es", "Figura 1. Completitud media frente al presupuesto. Las barras muestran desviación estándar muestral entre las 27 observaciones, que mezclan preguntas y repeticiones; no son intervalos de confianza de muestras independientes. Fuente: [R1].")
p("En pequeño, aumentar B mejora la recuperación de hechos. En grande, cobertura sigue cerca de 39 % incluso con 600 tokens: disponer de más presupuesto no corrige por sí mismo la elección de evidencia. Top-k y Mochila alcanzan 88,9 % de completitud en esa condición.")
page()

h("7. Ahorro de tokens y cumplimiento de calidad")
fig("tokens_entrada_es", "Figura 2. Tokens medios de entrada en la condición principal. La escala vertical es logarítmica para mostrar en una misma figura los aproximadamente 600 a 670 tokens de los selectores y los 40 084 del documento grande completo. Fuente: [R1].")
rows=[]
for w in SIZES:
    z=g(w,"coverage")
    rows.append([LABELS[w], num(z["paired_input_saving"]*100,2)+" %", num(z["paired_accuracy_drop"]*100,2), num(z["paired_completeness_drop"]*100,2)])
table(["Cobertura", "Ahorro de entrada", "Caída exactitud<br/>puntos", "Caída completitud<br/>puntos"], rows, [84,120,132,132], numeric=(1,2,3))
p("Los tres tamaños cumplen el ahorro mínimo de 50 %. En pequeño se cumple la caída máxima de exactitud, pero la completitud cae 5,56 puntos y supera el límite de 5. En mediano y grande fallan ambos criterios de calidad. <b>La hipótesis conjunta de ahorro y preservación de calidad no se confirma en estas condiciones.</b>")
p("Con B = 600, cobertura sí alcanza 100 % de consistencia de hechos y de determinismo en los tres tamaños. Una omisión puede repetirse y producir consistencia perfecta. Por eso este indicador se interpreta junto con exactitud y completitud.")
p("Ahorro = 1 - tokens de entrada del método / tokens de entrada del completo, con las mismas preguntas y repeticiones. Las caídas se calculan como calidad de completo menos calidad del método. Un cambio de 100 % a 95 % equivale a cinco puntos porcentuales. [R1, R2]", "NoteES")
page()

h("8. Latencia y memoria: cómo leerlas")
fig("recursos_es", "Figura 3. Tiempo total y RSS local máxima, medias y desviaciones estándar con B = 600. El tiempo total incluye comprobaciones de tokens y esperas de reintento. RSS mide el proceso local, no la memoria del servidor de Gemini. Fuente: [R1, R8].")
p("La red y las cuotas introducen diferencias grandes. En pequeño, cobertura tarda 6,55 s de media frente a 0,89 s de completo; una parte importante son esperas de la API. En grande, sus medias son 0,96 s y 7,47 s. Estas razones describen las sesiones observadas y no aíslan el efecto causal del selector.")
p("El speedup de cobertura en grande es 7,81 veces con el tiempo total y 1,77 veces al restar solo las esperas explícitas registradas. Esa resta no elimina variación de red, carga del proveedor o caché. La RSS incluye la matriz de similitudes, el estado del proceso y resultados previos cargados al reanudar; no se demostró un ahorro general de memoria local.")
p("Se publica también throughput: respuestas completadas dividido entre el tiempo acumulado de sus condiciones. En grande y B = 600, cobertura registra 1,05 respuestas/s y completo 0,13. Son medidas de ejecución secuencial, con índice ya construido; no incluyen preparación ni reporte.", "NoteES")
page()

h("9. Costo del selector, salida y costo estimado")
fig("tiempo_selector_es", "Figura 4. Tiempo medio de la función de selección con B = 600; excluye el cálculo previo del índice y de las similitudes por pregunta, el conteo de tokens y Gemini. Fuente: [R1].")
p("Cobertura emplea aproximadamente 1,98 ms, 15,99 ms y 40,17 ms en los tres tamaños. Su trabajo local crece aunque el contexto enviado permanezca cerca de 600 tokens. La implementación real usa todos los fragmentos y forma una matriz densa de similitudes.")
rows=[]
for w in SIZES:
    for m in ("full","coverage"):
        z=g(w,m)
        rows.append([LABELS[w], NAMES[m], num(z["output_tokens"]["mean"],1), num(z["estimated_cost_usd"]["mean"],6)])
table(["Tamaño", "Método", "Tokens medios de salida", "USD estimados/respuesta"], rows, [76,88,152,152], numeric=(2,3))
p("La estimación acumulada de las 1 053 respuestas completadas es <b>0,6049 USD</b>, calculada con la tarifa estándar versionada en la configuración. No es una factura ni representa necesariamente un cargo: se usaron credenciales con condiciones de cuenta que el benchmark no controla. El uso sin respuesta o sin metadatos no se imputa a esta cifra.")
p("Se registraron 1 871 421 tokens de entrada, 55 373 de salida y 351 800 de entrada en caché. La API reportó cero tokens de pensamiento en estas respuestas. El ahorro principal está en la entrada; reducir la salida también puede significar que se omitió información. [R1, R2]", "NoteES")
page()

h("10. Un caso real que explica el fallo")
p("La pregunta fires-end-use exige combinar dos hechos: si se puede dejar una fogata sin supervisión y qué hacer al terminar de usarla. En el documento, la prohibición está en 2.13(a)(4) y el apagado conforme a condiciones del superintendente, en 2.13(b). [R4]")
table(["Parte de la respuesta esperada", "Cobertura en el caso observado"], [
    ["No dejar una fogata sin supervisión.", "Hecho presente y reconocido."],
    ["Apagarla al terminar, según las condiciones establecidas.", "Hecho omitido; el modelo declara falta de contexto."]
], [250,218])
p("Con carga pequeña, B = 600 y repetición 0, el contexto de cobertura tenía <b>577 tokens</b>. La respuesta indicó que dejar el fuego sin supervisión está prohibido y que no había información suficiente sobre lo que debía hacerse al terminar. Es una descripción traducida del registro real, no una nueva consulta al modelo.")
p("La rúbrica asigna estados [1, 0]: un hecho correcto y otro omitido. La completitud de esa respuesta es 50 % y su exactitud estricta es cero. El selector conservó las dependencias anotadas, pero el grafo no incluía la relación entre esos dos incisos. [R1, R4, R5]")
sub("Qué permite concluir")
p("Conservar las aristas declaradas protege las relaciones conocidas. La pregunta puede requerir otras conexiones. Además, una función que representa texto parecido no está obligada a cubrir cada subpregunta. El experimento muestra el fallo, aunque no separa cuánto corresponde a relevancia léxica, anotación de dependencias o elección de la función objetivo.")
sub("Qué conviene probar después")
p("Primero, seleccionar evidencia para cada parte de la pregunta y ampliar las dependencias operativas en un protocolo nuevo. Después, comparar relevancia semántica y costos medidos por bloques. Las dependencias dirigidas pueden evitar que toda relación obligue a incluir dos fragmentos en ambos sentidos. Las nuevas variantes deben evaluarse con preguntas de prueba separadas; no se deben ajustar los hechos de referencia o los umbrales para borrar los fallos ya observados.")
source("raw.jsonl, caso small / coverage / B=600 / fires-end-use / repeat=0; preguntas e incisos de respaldo [R4].")
page()

h("11. Validación, límites y reproducción")
table(["Comprobación", "Evidencia disponible"], [
    ["Pruebas locales", "29 pruebas aprobadas: presupuesto, cierre, empates, determinismo, óptimos conocidos, recuperación y métricas."],
    ["Integridad del experimento", "1 053 IDs únicos y exactamente las condiciones previstas. Los 39 grupos tienen 27 respuestas emparejadas."],
    ["Presupuesto y dependencias", "Cero excesos del contexto real. Cero roturas de aristas declaradas en cobertura y Mochila."],
    ["Decisiones repetidas", "100 % de coincidencia de IDs y orden antes y después de comprobar tokens, con las mismas entradas."],
    ["Auditoría de calidad", "66 revisiones por agente con motivos y hash; respuestas y puntuaciones automáticas originales preservadas."]
], [137,331])
p("La evaluación se reanudó después de interrupciones por cuotas y permisos. Un identificador por condición permite omitir éxitos guardados. Código del benchmark, datos, preguntas, prompt y configuración están protegidos por hashes; modificar esos elementos requiere otra carpeta experimental. El cambio de credencial se anotó sin guardar secretos. [R5, R8]")
p("Los límites principales son nueve preguntas en inglés de un mismo reglamento, cargas anidadas, una rúbrica léxica con auditoría parcial, dependencias manuales y diferencias de sesión/red/caché. No se afirma generalización a otros documentos, revisión humana independiente ni memoria observable del servidor. Las 33 respuestas piloto y la simulación se guardan aparte y no entran en los promedios finales.")
sub("Dónde revisar y cómo reproducir")
p("Desde token-budget-selector, con las dependencias instaladas y la clave local configurada para las llamadas reales:", "NoteES")
for cmd in ["python -m pytest -q", "python experiments/report.py results/gemini-final", "python experiments/benchmark.py --provider mock --output results/mi-simulacion", "python experiments/benchmark.py --provider gemini --output results/mi-evaluacion"]:
    p(escape(cmd), "CodeES")
p("REPORT.md contiene tablas; DISCUSSION.md interpreta los resultados; raw.jsonl conserva cada respuesta; aggregate.json registra dispersión y métricas; integrity_check.json valida el conjunto completo. Una evaluación nueva consume API. Reanudar gemini-final sin cambiar el protocolo omite las 1 053 condiciones ya completadas.", "NoteES")
page()

h("12. Guía para explicar y defender el proyecto")
for title, text in [
    ("Problema e hipótesis", "Queremos responder sobre documentos largos usando menos tokens de entrada. La hipótesis combina ahorro de al menos 50 % con pérdidas de calidad de hasta cinco puntos."),
    ("Aporte algorítmico", "Usamos grafos para formar bloques que deben viajar juntos y cobertura submodular con CELF para distribuir el presupuesto. La selección ocurre antes y de forma independiente a Gemini."),
    ("Correctitud y escala", "Garantizamos el presupuesto y el cierre de las dependencias anotadas. El cálculo de similitudes es cuadrático en el número de fragmentos; el caso real no usa la poda del prototipo sintético."),
    ("Resultado", "Completamos 1 053 respuestas. El ahorro de entrada fue alto, pero cobertura no conservó todos los niveles de calidad exigidos. La consistencia perfecta puede representar la misma omisión repetida."),
    ("Siguiente paso", "Probar selección por partes de la pregunta y mejores dependencias o relevancia, con un experimento nuevo que mantenga referencias verificables y una prueba separada.")]:
    p(f"<b>{title}.</b> {text}")
sub("Términos para explicar sin complicaciones")
table(["Término", "Explicación breve"], [
    ["Baseline", "Método de referencia contra el que se mide una mejora."],
    ["TF-IDF", "Da peso a palabras según su frecuencia y su capacidad para distinguir fragmentos."],
    ["Ganancia marginal", "Información adicional que aporta un bloque al conjunto ya elegido."],
    ["Submodularidad", "Rendimientos decrecientes: algo repetido aporta cada vez menos."],
    ["CELF", "Acelera el greedy reutilizando prioridades y recalculándolas cuando hace falta."],
    ["Cierre de dependencias", "Elegir un fragmento implica incluir todo su componente conectado."],
    ["Abstención", "El modelo declara que falta información para responder."],
    ["RSS", "Memoria física ocupada por el proceso local en el instante muestreado."]
], [127,341])
page()

h("13. Entorno técnico y fuentes")
table(["Elemento", "Configuración observada"], [
    ["Modelo solicitado", "gemini-3.5-flash-lite, REST v1beta."],
    ["Versión", "getModel: 3.5-flash-lite-07-2026. Las respuestas devolvieron el alias gemini-3.5-flash-lite."],
    ["Generación", "Mismo prompt; maxOutputTokens = 768 y salida de texto. Sin temperature, topP, topK ni candidateCount explícitos; valores por defecto no expuestos."],
    ["Equipo y software", "Windows 11; Intel64 Family 6 Model 154, 8 núcleos físicos y 12 lógicos; RAM local de aproximadamente 16 GB. Python 3.13.17, NumPy 2.5.5, Matplotlib 3.11.2 y psutil 7.2.2."],
    ["Ejecución", "Secuencial, un hilo numérico e índice compartido ya construido. Orden aleatorio fijo con semilla 2038 dentro de cada tamaño. RSS muestreada cada 10 ms."]
], [111,357])
sub("Fuentes y ubicaciones en el repositorio")
p("Las rutas siguientes se interpretan desde token-budget-selector. Las cifras corresponden a los archivos locales al cierre de la evaluación.", "NoteES")
refs = [
    ("R1", "Resultados reales", "Carpeta results/gemini-final/: aggregate.json, REPORT.md, DISCUSSION.md, poster_primary.csv y raw.jsonl."),
    ("R2", "Protocolo fijado", "config/benchmark.json y doc/M3_M4.md; objetivos, umbrales y tarifa versionada."),
    ("R3", "Implementación", "Carpeta tokenopt/: selector.py, embed.py, pipeline.py, context.py, gemini.py y evaluation.py; experiments/benchmark.py."),
    ("R4", "Corpus y rúbrica", "Carpeta data/: workloads.json, questions.json, README.md y sources/; fuente oficial GovInfo enlazada en la página 5."),
    ("R5", "Validación y revisión", "results/VALIDATION.md, results/gemini-final/integrity_check.json y data/manual_reviews.jsonl."),
    ("R6", "Requisitos académicos", "Midterm_2_Instructions.txt; M3, M4 y las cinco áreas de defensa."),
    ("R7", "Antecedente M1-M2", "doc/onepager.tex y results/synthetic-verification.json. Sus medidas sintéticas no se presentan como calidad real de Gemini."),
    ("R8", "Entorno y sesiones", "Carpeta results/gemini-final/: sessions.jsonl, errors.jsonl, session_notes.jsonl; results/document_tokens_gemini.json.")
]
for code,title,loc in refs:
    p(f"<b>[{code}] {title}.</b> {escape(loc)}", "NoteES")


class NumberedCanvas(canvas.Canvas):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.states=[]
    def showPage(self):
        self.states.append(dict(self.__dict__))
        self._startPage()
    def save(self):
        total=len(self.states)
        for state in self.states:
            self.__dict__.update(state)
            self.setFont("TNR",9)
            self.setFillColor(HexColor("#444444"))
            self.drawString(72,39,"TC2038. Guía del proyecto y evaluación real")
            self.drawRightString(540,39,f"{self._pageNumber} de {total}")
            super().showPage()
        super().save()


def header(c,doc):
    c.saveState()
    c.setFont("TNR",9)
    c.setFillColor(HexColor("#555555"))
    c.drawString(72,751,"LLM-Token-Optimization")
    c.drawRightString(540,751,"2 de diciembre de 2026")
    c.restoreState()


doc=SimpleDocTemplate(str(PDF),pagesize=(612,792),rightMargin=72,leftMargin=72,topMargin=72,bottomMargin=66,
                      title="Selección de contexto para LLM: proyecto, implementación y resultados",
                      author="Proyecto TC2038",subject="Guía en español de LLM-Token-Optimization")
doc.build(story,onFirstPage=header,onLaterPages=header,canvasmaker=NumberedCanvas)
print(PDF)
