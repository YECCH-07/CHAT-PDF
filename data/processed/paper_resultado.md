## Página 1

Desarrollo de una IA para la Comprensi´on de
Textos Acad´emicos y Papers
Yeison Emerson Ccoscco Chahua /Jean Marco Pacha Quispe ,
Universidad Nacional San Antonio Abad del Cusco
Escuela Profesional de Informatica y de sistemas
Abstract—El crecimiento acelerado de la producci´on cient´ıfica
ha transformado la manera en que investigadores y estudi-
antes acceden al conocimiento, pero tambi´en ha generado un
problema evidente: la dificultad de procesar grandes vol´umenes
de informaci´on en poco tiempo. Los m´etodos tradicionales de
b´usqueda y an´alisis ya no son suficientes frente a la complejidad y
estructura de los art´ıculos acad´emicos. Este trabajo explora c´omo
los avances en inteligencia artificial, especialmente en modelos
de lenguaje de gran escala (LLMs) y arquitecturas multimodales
como LayoutLM y LayoutQT, ofrecen nuevas oportunidades para
mejorar la comprensi´on de documentos cient´ıficos. Asimismo,
se analiza el papel de estrategias como la Retrieval-Augmented
Generation (RAG) y la adaptaci´on eficiente de modelos (LoRA)
para personalizar el acceso al conocimiento en contextos es-
pecializados. Con base en estas tendencias, se plantea una
propuesta metodol´ogica que integra extracci´on estructurada
de informaci´on, recuperaci´on sem´antica y post-procesamiento
inteligente. El objetivo es construir un sistema capaz de facilitar
la lectura, an´alisis y s´ıntesis de papers acad´emicos, reduciendo
las barreras en el acceso al conocimiento y apoyando tanto la
investigaci´on como la colaboraci´on interdisciplinaria.
I. INTRODUCCI ´ON
En la actualidad, el crecimiento exponencial de la pro-
ducci´on cient´ıfica y acad´emica ha generado un reto signi-
ficativo para investigadores, docentes y estudiantes: acceder,
comprender y sintetizar grandes vol´umenes de informaci´on
en un tiempo limitado. El an´alisis de textos acad´emicos y
art´ıculos cient´ıficos resulta especialmente complejo debido a
su estructura formal, la densidad conceptual y la necesidad
de identificar tanto el contexto como los aportes relevantes de
cada trabajo [1].
Las metodolog´ıas tradicionales de b´usqueda y an´alisis doc-
umental suelen ser insuficientes para gestionar de manera
eficiente la sobrecarga de informaci´on. En este contexto, los
avances en el Procesamiento de Lenguaje Natural (PLN)
y el aprendizaje profundo han permitido el desarrollo de
modelos de lenguaje de gran escala (LLMs, por sus siglas en
ingl´es), que han demostrado una capacidad notable en tareas
de comprensi´on sem´antica, an´alisis contextual y generaci´on de
texto [2], [3]. No obstante, su aplicaci´on directa en el ´ambito
acad´emico presenta limitaciones debido a la complejidad del
formato de los art´ıculos y la falta de integraci´on con marcos
especializados de an´alisis.
Entre los esfuerzos m´as destacados se encuentra la incor-
poraci´on de arquitecturas multimodales como LayoutLM y
sus variantes, que combinan texto y estructura visual de los
documentos para mejorar la extracci´on de informaci´on en
art´ıculos cient´ıficos y documentos acad´emicos [4], [5]. De
igual forma, propuestas como LayoutLM-QT buscan mejorar
la capacidad de razonamiento de los modelos al integrar
consultas sem´anticas y aspectos visuales, optimizando la re-
cuperaci´on de informaci´on en escenarios complejos [6].
En este escenario, surge la necesidad de desarrollar solu-
ciones espec´ıficas orientadas a la comprensi´on integral de
textos acad´emicos y papers. Este trabajo presenta un enfoque
para dise˜nar un sistema basado en inteligencia artificial que,
mediante la integraci´on de modelos de lenguaje, arquitec-
turas multimodales y t´ecnicas de recuperaci´on aumentada de
informaci´on, facilite la exploraci´on, an´alisis y s´ıntesis del
conocimiento. Con ello, se busca reducir las barreras en el
acceso a la informaci´on cient´ıfica, optimizar los procesos de
investigaci´on y fomentar la colaboraci´on interdisciplinaria en
entornos acad´emicos y cient´ıficos.
II. ANTECEDENTES
A. An´alisis de dise˜no de documentos y representaciones mul-
timodales
El an´alisis de la disposici´on (document layout analysis,
DLA) y la extracci´on de informaci´on de documentos han sido
campos activos debido a la enorme cantidad de documentos
digitalizados y la diversidad de formatos de p´agina (texto
en una o varias columnas, tablas, im´agenes, etc.). Diversos
enfoques han explorado la utilizaci´on exclusiva de se˜nales
visuales, se˜nales textuales o la combinaci´on de ambas para
tareas de recuperaci´on y clasificaci´on documental. En particu-
lar, trabajos recientes han mostrado que la inyecci´on de infor-
maci´on espacial cuantizada (tokens de posici´on) en modelos de
lenguaje mejora la capacidad de los sistemas de comprender la
estructura del documento sin recurrir necesariamente a se˜nales
visuales costosas [7].
En la pr´actica, la heterogeneidad de layouts (columnas,
encabezados, pie de p´agina, bloques centrales y elementos
gr´aficos) sigue siendo un reto central. Por ello, la literatura
distingue entre m´etodos basados en apariencia (segmentaci´on
p´agina / detecci´on de regiones textuales y no textuales) y
m´etodos sem´anticos o l´ogico-estructurales que buscan clasi-
ficar regiones en categor´ıas como t´ıtulos, p´arrafos o tablas.
Las soluciones h´ıbridas, que combinan segmentaci´on robusta
con representaciones textuales enriquecidas con metadatos
espaciales, se muestran particularmente eficaces para mejorar
la recuperaci´on y clasificaci´on documental con bajo costo
computacional [7].


## Página 2

B. OCR hist´orico, segmentaci´on de l´ıneas y preprocesado
La
digitalizaci´on
de
material
hist´orico
(incunables,
manuscritos)
introduce
desaf´ıos
adicionales:
tipograf´ıas
hist´oricas,
ortograf´ıas
no
est´andar,
ligaduras,
tinta
degradada y bleed-through. Herramientas de segmentaci´on y
reconocimiento de l´ınea adaptadas a estos dominios, como
Kraken, han demostrado ser adecuadas para documentos con
estructuras irregulares gracias a su soporte de entrenamiento
por l´ınea y salida en formato PAGE-XML, permitiendo una
integraci´on modular en pipelines de preservaci´on digital [8].
El preprocesado de imagen (p. ej. inversi´on de escala de
grises, eliminaci´on de bleed-through mediante filtros cl´asicos
o aproximaciones basadas en modelos estad´ısticos) mejora de
forma significativa la etapa de segmentaci´on y la posterior
OCR, y por tanto es requisito casi obligado en flujos de trabajo
de manuscritos hist´oricos [8].
C. Correcci´on post-OCR con modelos neuronales (ByT5 y
enfoques byte-level)
Tradicionalmente, la correcci´on post-OCR se ha apoyado en
reglas, diccionarios y optimizaciones del tipo m´ınima distancia
de edici´on. Sin embargo, para textos hist´oricos estas t´ecnicas
fracasan con frecuencia por la variabilidad ortogr´afica y la alta
tasa de ruido. En los ´ultimos a˜nos, los enfoques basados en
arquitecturas seq2seq y transformadores han tratado la cor-
recci´on OCR como un problema de traducci´on (texto ruidoso
→texto limpio). Modelos byte-level como ByT5 han mostrado
ventajas claras: al operar a nivel de bytes (sin tokenizaci´on
dependiente de vocabulario) son intr´ınsecamente robustos ante
ortograf´ıas raras, ligaduras y caracteres no est´andar, lo que
los convierte en una opci´on natural para la post-correcci´on en
corpus hist´oricos [8].
Los pipelines modulares que combinan segmentaci´on por
l´ınea (Kraken), reconocimiento lineal (TrOCR u otros modelos
entrenados en impresi´on hist´orica) y correcci´on con ByT5
ofrecen mejoras substantivas en la tasa de error de car´acter
(CER) y en la calidad ling¨u´ıstica final del texto transcrito [8].
D. Adaptaci´on eficiente de LLMs y estrategias h´ıbridas:
SensiLoRA-RAG
En dominios especializados (legal, salud, patrimonio) la
necesidad de mantener modelos actualizados y adaptados
sin incurrir en los costes de reentrenamiento completo ha
impulsado m´etodos de adaptaci´on parameter-efficient (PEFT).
T´ecnicas de baja parametrizaci´on como LoRA y sus variantes
din´amicas permiten ajustar modelos a datos de dominio con
una fracci´on de par´ametros entrenables. Recientemente, se
han propuesto extensiones que asignan rangos adaptativos
en funci´on de la sensibilidad de par´ametros para mejorar la
eficiencia de la adaptaci´on (parameter sensitivity LoRA), y
combinaciones con estrategias de recuperaci´on din´amica de
informaci´on (RAG) para incorporar conocimiento reciente sin
reentrenado masivo [9].
El enfoque combinado —adaptaci´on PEFT para absorber
caracter´ısticas del dominio local, y RAG para integrar in-
formaci´on externa actualizada durante la inferencia— resulta
especialmente atractivo para aplicaciones que requieren pre-
cisi´on factual y capacidad de actualizaci´on sin largos procesos
de retraining [9].
E. Sistemas RAG y chatbots universitarios / educativos
La arquitectura RAG (Retriever + Generator) ha permi-
tido desarrollar asistentes conversacionales que responden con
mayor fidelidad a datos institucionales (web, PDFs, bases lo-
cales). Plataformas modulares que integran RAG, capacidades
multimodales (im´agenes, audio) y capacidad de indexado
de documentos han sido propuestas como infraestructuras
adecuadas para entornos educativos y de investigaci´on [10].
Estudios aplicados en universidades han mostrado que RAG
combinado con modelos base proporciona buenas propiedades
de generalizaci´on y manejabilidad; mientras que el fine-tuning
con datos de chat (conversaciones reales) aporta mayor pre-
cisi´on en las respuestas orientadas al dominio, aunque con
riesgo de sobreajuste si los datos son limitados e inconsistentes
[11].
F. L´ıneas de trabajo abiertas (gaps) y oportunidades
A partir del conjunto de trabajos analizados emergen varias
lagunas y oportunidades de investigaci´on relevantes para tu
proyecto:
• Integraci´on
´optima
OCR–Postcorrection–DLA:
aunque los pipelines modulares (segmentaci´on →OCR
→correcci´on) han mostrado eficacia, la investigaci´on
sistem´atica sobre estrategias de retroalimentaci´on (p. ej.
usar salidas del corrector para reentrenar segmentadores
o para ajustar pasos de preprocesado) es a´un incipiente
[7], [8].
• Evaluaci´on estandarizada en corpora hist´oricos: falta
consenso sobre benchmarks y protocolos reproducibles
que cubran la riqueza tipogr´afica y los distintos tipos
de degradaci´on presentes en incunables. Disponer de
conjuntos anotados y m´etricas compartidas ayudar´ıa a
comparar m´etodos (CER, BLEU, m´etricas de utilidad
para filolog´ıa).
• Combinar PEFT + RAG para dominios documen-
tales: los trabajos de adaptaci´on eficiente (p. ej. Sen-
siLoRA) y RAG han mostrado beneficios en dominios
jur´ıdicos/medicos; sin embargo, su aplicaci´on conjunta
para corpus documentales (p. ej. correcci´on de OCR
con contexto recuperado din´amicamente) es un terreno
prometedor a´un poco explorado [9].
• Robustez frente a ortograf´ıas hist´oricas y normal-
izaci´on: aunque ByT5 corrige errores, el tratamiento de
variantes ortogr´aficas (para estudios ling¨u´ısticos que re-
quieren preservar variantes) exige estrategias duales: nor-
malizaci´on controlada vs. preservaci´on filol´ogica. Definir
pol´ıticas reproducibles para cu´ando normalizar es nece-
sario.
• Interoperabilidad y FAIR data pipelines: las solu-
ciones modulares deben priorizar formatos estandarizados
(PAGE-XML, CSV/JSON alineado) y metadatos para
facilitar reuso en humanidades digitales; en el trabajo


## Página 3

analizado se recomienda expl´ıcitamente esta visi´on [7],
[8].
G. Resumen
Los
art´ıculos
analizados
muestran
una
ten-
dencia
convergente:
la
modularidad
(seg-
mentaci´on/OCR/correcci´on/recuperaci´on)
y
las
t´ecnicas
byte-level o de baja parametrizaci´on (ByT5, LoRA y variantes)
constituyen los componentes clave para construir sistemas
escalables y robustos. Para material hist´orico la combinaci´on
Kraken + TrOCR (o motores especializados) seguida de un
corrector ByT5 afinado produce reducciones notables en
CER; por su parte, en aplicaciones conversacionales y de
consulta institucional, las arquitecturas RAG —posiblemente
complementadas con PEFT— ofrecen la mejor relaci´on entre
actualizaci´on de conocimiento y coste computacional. Estos
hallazgos orientan el dise˜no de pipelines reproducibles y
econ´omicos para proyectos de preservaci´on, recuperaci´on
y asistencia sobre corpus patrimoniales y administrativos
[7]–[11].
III. ESTADO DEL ARTE
El desarrollo de sistemas inteligentes capaces de com-
prender y responder de manera interactiva sobre documen-
tos acad´emicos requiere integrar avances en distintas ´areas
de investigaci´on: an´alisis de disposici´on documental, re-
conocimiento ´optico de caracteres (OCR), correcci´on post-
OCR, t´ecnicas de recuperaci´on aumentada (RAG), y m´etodos
de adaptaci´on eficiente de modelos de lenguaje de gran escala
(LLMs). A continuaci´on, se presenta una revisi´on estructurada
en ejes tem´aticos de los principales enfoques y tendencias que
constituyen el estado del arte en este ´ambito.
A. Extracci´on y comprensi´on de documentos acad´emicos
Una de las principales barreras para la construcci´on de
asistentes sobre documentos PDF es la capacidad de extraer la
informaci´on de manera estructurada, respetando la disposici´on
y la sem´antica del texto. Los enfoques tradicionales han
utilizado modelos visuales que procesan im´agenes completas
de p´agina, mientras que otros se han centrado en el texto plano
extra´ıdo mediante t´ecnicas de OCR. Sin embargo, ambos en-
foques presentan limitaciones: los m´etodos puramente visuales
son computacionalmente costosos y poco escalables, mientras
que la extracci´on basada en OCR tiende a perder informaci´on
de formato y relaciones espaciales cr´ıticas en documentos
acad´emicos [12].
Recientes investigaciones han demostrado que la combi-
naci´on de texto y se˜nales espaciales puede mejorar signi-
ficativamente la comprensi´on documental. En particular, [7]
introducen LayoutQT, un mecanismo que codifica posiciones
mediante tokens de cuadrante, logrando un equilibrio entre
eficiencia y precisi´on. Este trabajo evidencia que, para la com-
prensi´on de documentos complejos como papers acad´emicos,
no siempre es necesario incorporar representaciones visuales
pesadas; basta con enriquecer el texto con metadatos espa-
ciales.
De forma complementaria, [13] presentan LayoutLMv2, un
modelo multimodal que integra texto, im´agenes y estruc-
turas de dise˜no, alcanzando mejoras sustanciales en tareas
de clasificaci´on y respuesta a preguntas sobre documentos
digitalizados. Esta l´ınea sugiere que la riqueza multimodal es
relevante cuando los documentos presentan una gran densidad
de elementos gr´aficos (figuras, tablas, f´ormulas). Sin embargo,
para entornos de chat con PDF, donde se prioriza la rapidez de
consulta y la ligereza del procesamiento, enfoques m´as ligeros
como LayoutQT resultan m´as adecuados.
Por otro lado, estudios recientes sobre miner´ıa de PDFs
acad´emicos han resaltado la importancia de preservar estruc-
turas jer´arquicas tales como secciones, referencias cruzadas
y numeraciones [14]. Estas estructuras son fundamentales
para mantener la coherencia de la informaci´on y permitir
la recuperaci´on segmentada de fragmentos espec´ıficos del
documento, lo cual es crucial para un asistente inteligente
orientado a la educaci´on superior.
En el ´ambito acad´emico, esta l´ınea resulta esencial, pues
los art´ıculos contienen formatos normativos que incluyen
t´ıtulos, subt´ıtulos, res´umenes, figuras y referencias que deben
preservarse para lograr respuestas coherentes en un entorno de
chat con PDF. La modularidad de estas propuestas permite
integrar segmentaci´on, extracci´on y an´alisis sem´antico en
un mismo flujo reproducible, ofreciendo un balance entre
precisi´on estructural y eficiencia computacional.
Finalmente, los avances en representaciones basadas en
grafos de documentos [15] han mostrado que es posible mode-
lar las relaciones l´ogicas entre los componentes de un art´ıculo
cient´ıfico (por ejemplo, entre un p´arrafo y su figura asociada).
Este tipo de enfoques abre una v´ıa prometedora hacia sistemas
de comprensi´on m´as robustos, capaces de ir m´as all´a de la
extracci´on textual para construir representaciones conceptuales
´utiles para aplicaciones educativas y de investigaci´on.
El trabajo de [8] propone un pipeline modular que com-
bina Kraken para segmentaci´on de l´ıneas, TrOCR para re-
conocimiento y ByT5 para post-correcci´on. El hallazgo clave
es que los modelos byte-level, como ByT5, superan a los
enfoques basados en vocabularios tokenizados, debido a su ro-
bustez frente a caracteres raros y ortograf´ıas no estandarizadas.
Este tipo de arquitecturas es extrapolable al dominio
acad´emico: si un sistema de chat con PDF busca funcionar
con materiales escaneados, la post-correcci´on es indispensable
para garantizar precisi´on en las respuestas. No obstante, a´un
persisten retos como la preservaci´on de variantes ortogr´aficas
(cuando son de inter´es filol´ogico) y la ausencia de benchmarks
estandarizados en este campo.
B. Chatbots acad´emicos y arquitecturas RAG
Una vez extra´ıda la informaci´on de los documentos, el
paso cr´ıtico consiste en dotar al sistema de capacidades
conversacionales que permitan interacci´on natural y contex-
tualizada con el contenido acad´emico. La arquitectura RAG
(Retrieval-Augmented Generation) ha emergido como una
de las estrategias m´as efectivas para este prop´osito, ya que
combina la recuperaci´on de fragmentos relevantes del corpus


## Página 4

con la generaci´on de respuestas coherentes a nivel sem´antico,
optimizando tanto la precisi´on como la pertinencia [10].
En entornos educativos y de investigaci´on, la adopci´on
de RAG permite que los asistentes conversacionales mane-
jen informaci´on heterog´enea y din´amica. Por ejemplo, [10]
presentan una plataforma modular que integra RAG con ca-
pacidades multimodales, demostrando que la combinaci´on de
recuperaci´on basada en vectores y generaci´on por LLM facilita
la asistencia en tareas interdisciplinarias. Esta arquitectura per-
mite que el modelo genere respuestas adaptadas al contexto del
usuario, manteniendo consistencia con el contenido acad´emico
subyacente y respetando la estructura de los documentos.
De manera complementaria, [11] eval´uan dos enfoques
en un chatbot universitario: (i) la utilizaci´on de RAG para
consultar documentos institucionales en tiempo real, y (ii) el
fine-tuning de un LLM con datos espec´ıficos de conversaciones
acad´emicas, incluyendo PDFs y mensajes de plataformas de
comunicaci´on. Los resultados indican que RAG proporciona
mayor capacidad de generalizaci´on y manejo de informaci´on
diversa sin necesidad de reentrenar el modelo ante la incor-
poraci´on de nuevos documentos. En contraste, el fine-tuning
produce respuestas m´as precisas dentro del dominio espec´ıfico,
pero con riesgo de sobreajuste y limitada adaptabilidad frente
a nuevos materiales acad´emicos.
Adem´as, los trabajos analizados subrayan que la efectividad
de RAG depende cr´ıticamente de la calidad de la repre-
sentaci´on de los documentos y de los mecanismos de recu-
peraci´on utilizados. Por ejemplo, la integraci´on de embeddings
sem´anticos basados en transformadores especializados permite
que los fragmentos recuperados sean altamente relevantes para
la pregunta del usuario, mejorando tanto la coherencia de las
respuestas como la cobertura de contenido [10], [11].
Estos hallazgos son directamente aplicables al proyecto
de un sistema de chat con PDF, ya que la combinaci´on
de extracci´on estructurada de informaci´on con RAG asegura
que los documentos acad´emicos se mantengan accesibles y
actualizados sin necesidad de reentrenamientos constantes.
Al mismo tiempo, esta arquitectura facilita la generaci´on de
respuestas explicativas, res´umenes y an´alisis contextualizados,
elementos clave para mejorar la comprensi´on y la eficiencia
en entornos educativos y de investigaci´on.
C. Adaptaci´on eficiente de LLMs para dominios especializa-
dos
La personalizaci´on de modelos de lenguaje para dominios
espec´ıficos representa un reto central en la implementaci´on
de asistentes acad´emicos: adaptar LLMs de gran escala de
manera eficiente, sin necesidad de entrenar miles de millones
de par´ametros desde cero, y al mismo tiempo preservar la
capacidad de generar respuestas precisas y contextualizadas.
En este contexto, [9] presentan SensiLoRA, una variante
de LoRA que ajusta din´amicamente los rangos de par´ametros
en funci´on de su sensibilidad y relevancia para la tarea. Esta
estrategia permite que solo los par´ametros cr´ıticos sean mod-
ificados durante la adaptaci´on, reduciendo significativamente
el costo computacional y la memoria requerida. Al integrarse
con arquitecturas RAG, SensiLoRA facilita la incorporaci´on de
conocimiento actualizado durante la inferencia, permitiendo
que el modelo acceda a informaci´on externa relevante sin
perder consistencia con los datos de dominio previamente
aprendidos.
Los experimentos reportados muestran que la combinaci´on
de RAG con SensiLoRA proporciona un equilibrio ´optimo
entre precisi´on y eficiencia: los modelos adaptados conservan
la capacidad de generalizaci´on, mientras que la recuperaci´on
de fragmentos garantiza que la informaci´on m´as reciente o
espec´ıfica de un campo acad´emico se incluya en las respues-
tas generadas. Este enfoque es particularmente valioso para
asistentes de lectura de papers y documentos acad´emicos,
donde la terminolog´ıa especializada y los cambios frecuentes
en la informaci´on requieren tanto flexibilidad como fidelidad
al contenido.
Adem´as, los an´alisis realizados evidencian que la adaptaci´on
selectiva de par´ametros contribuye a minimizar el riesgo
de sobreajuste que puede ocurrir en estrategias tradicionales
de fine-tuning, especialmente cuando los conjuntos de datos
de dominio son limitados. De esta manera, SensiLoRA y
t´ecnicas similares ofrecen una v´ıa pr´actica para implementar
chatbots acad´emicos capaces de manejar distintos campos
de conocimiento (medicina, ingenier´ıa, derecho, ciencias so-
ciales) con recursos computacionales moderados, manteniendo
al mismo tiempo la integridad y coherencia de las respuestas
[9].
D. Representaci´on y embeddings de documentos
La representaci´on vectorial de documentos acad´emicos con-
stituye un paso cr´ıtico para habilitar la b´usqueda sem´antica y
la comprensi´on autom´atica. Los PDFs, especialmente aquellos
que contienen estructuras complejas como figuras, tablas y
referencias, requieren m´etodos que preserven tanto el con-
tenido textual como la disposici´on espacial. Investigaciones
recientes han demostrado que la combinaci´on de texto plano
con metadatos espaciales mejora significativamente la calidad
de los embeddings y la recuperaci´on de informaci´on [7].
Para documentos extensos, se recomienda generar embed-
dings a nivel de frases, p´arrafos o secciones completas, lo que
permite mantener el contexto local y facilita la construcci´on
de ´ındices vectoriales eficientes. Este enfoque modular ha sido
empleado en pipelines acad´emicos donde cada secci´on de
un paper se codifica de manera independiente, conservando
informaci´on sem´antica y relacional entre bloques de texto.
La alineaci´on de estos embeddings con modelos de
lenguaje permite mapear consultas de usuario a vectores
sem´anticamente cercanos, optimizando la relevancia de las
respuestas generadas por sistemas conversacionales. Adem´as,
en documentos que incluyen elementos gr´aficos o tablas, los
embeddings multimodales, que combinan informaci´on textual
y visual, han mostrado mejorar la comprensi´on de contenido
heterog´eneo, permitiendo a los LLMs integrar la informaci´on
visual con el texto circundante de manera efectiva [?].


## Página 5

E. Recuperaci´on de informaci´on y b´usqueda sem´antica
Una vez representados los documentos en vectores, la
recuperaci´on de informaci´on se centra en localizar los frag-
mentos m´as relevantes para responder consultas. La indexaci´on
de PDFs y otros documentos acad´emicos puede realizarse
mediante vector stores, que almacenan embeddings de manera
que la b´usqueda sem´antica sea eficiente incluso en colecciones
extensas.
Las estrategias de b´usqueda sem´antica superan a los en-
foques tradicionales basados en palabras clave, ya que con-
sideran similitudes contextuales y relaciones impl´ıcitas en
el texto. Estudios recientes indican que combinar chunking
(segmentaci´on de documentos en bloques manejables) con sis-
temas de puntuaci´on basados en relevancia permite mantener
la precisi´on en la recuperaci´on, incluso cuando se trabaja con
papers largos o con estructuras complejas [10], [11].
Para chatbots acad´emicos, estas t´ecnicas aseguran que las
respuestas generadas provengan de fragmentos relevantes,
mejorando la coherencia y pertinencia del di´alogo. El uso de
pipelines modulables que integran embeddings, recuperaci´on
y generaci´on textual garantiza escalabilidad y reproducibilidad
en entornos educativos y de investigaci´on.
F. Post-procesamiento y correcci´on
El post-procesamiento constituye un paso esencial para
garantizar
la
fiabilidad
y
coherencia
de
los
resultados
obtenidos. En documentos acad´emicos digitalizados, errores
de OCR pueden introducir inconsistencias sem´anticas que
afectan la interpretaci´on. Por ello, la normalizaci´on de los
resultados y la correcci´on de caracteres son fundamentales
antes de la generaci´on de respuestas [?].
Adicionalmente, es necesario manejar errores de inter-
pretaci´on sem´antica que puedan surgir durante la recuperaci´on
de informaci´on o la generaci´on autom´atica de texto. Es-
trategias basadas en LLMs finamente ajustados (fine-tuning)
permiten ajustar las respuestas para mantener consistencia
terminol´ogica y acad´emica, evitando contradicciones o am-
big¨uedades. La combinaci´on de RAG con modelos adap-
tados de manera eficiente garantiza que el sistema integre
informaci´on de dominio actualizada, corrigiendo desviaciones
producidas por errores de OCR o por la segmentaci´on de
documentos complejos [9], [11].
En conjunto, la integraci´on de t´ecnicas de representaci´on
vectorial, recuperaci´on sem´antica y post-procesamiento ro-
busto establece un flujo de trabajo coherente para asistentes
acad´emicos basados en documentos PDF, maximizando la
precisi´on, relevancia y consistencia de las respuestas.
G. Comparaci´on cr´ıtica y brechas de
De la revisi´on realizada, emergen varias tendencias y lim-
itaciones relevantes:
• Eficiencia vs. precisi´on: m´etodos como LayoutQT mues-
tran que representaciones ligeras son suficientes para
an´alisis estructural, mientras que los enfoques OCR +
ByT5 son m´as pesados pero necesarios para documentos
escaneados.
• Generalizaci´on vs. especializaci´on: RAG proporciona
adaptabilidad inmediata a nuevos documentos, pero los
m´etodos de fine-tuning y LoRA siguen siendo necesarios
para dominios especializados.
• Falta de estandarizaci´on: en OCR y post-correcci´on
hist´orica a´un no existen benchmarks consensuados; en
chatbots universitarios, las m´etricas son heterog´eneas y
dificultan la comparaci´on entre m´etodos.
• Integraci´on
modular:
la
literatura
converge
ha-
cia pipelines modulares que permiten combinar seg-
mentaci´on, extracci´on, recuperaci´on y generaci´on. Sin
embargo, a´un no se ha explorado en profundidad la
retroalimentaci´on entre m´odulos (por ejemplo, usar la
salida del corrector para mejorar la extracci´on previa).
H. S´ıntesis
En suma, el estado del arte revela que la comprensi´on de
textos acad´emicos mediante IA requiere articular tres pilares:
(i) extracci´on estructurada eficiente, (ii) correcci´on y normal-
izaci´on robusta, y (iii) generaci´on de respuestas con apoyo
en RAG y modelos adaptados. La propuesta de este proyecto
se ubica precisamente en la intersecci´on de estas l´ıneas:
dise˜nar un sistema modular que combine dichas t´ecnicas para
ofrecer una experiencia de interacci´on fluida y confiable con
documentos acad´emicos en formato PDF.
IV. PROPOSED METHODOLOGY
V. EXPECTED RESULTS / EXPERIMENTS
VI. CONCLUSION AND FUTURE WORK
ACKNOWLEDGMENT
El autor agradece a la instituci´on y asesores que hicieron
posible esta investigaci´on.
REFERENCES
[1] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, “Bert: Pre-training of
deep bidirectional transformers for language understanding,” Proceed-
ings of the 2019 Conference of the North American Chapter of the
Association for Computational Linguistics, pp. 4171–4186, 2019.
[2] Z. Yang, Z. Dai, Y. Yang, J. Carbonell, R. Salakhutdinov, and Q. V. Le,
“Xlnet: Generalized autoregressive pretraining for language understand-
ing,” Advances in Neural Information Processing Systems (NeurIPS),
vol. 32, pp. 5754–5764, 2019.
[3] J. Howard and S. Ruder, “Universal language model fine-tuning for
text classification,” Proceedings of the 56th Annual Meeting of the
Association for Computational Linguistics (ACL), pp. 328–339, 2018.
[4] Y. Xu, M. Li, L. Cui, S. Huang, F. Wei, and M. Zhou, “Layoutlm:
Pre-training of text and layout for document image understanding,” in
Proceedings of the 26th ACM SIGKDD International Conference on
Knowledge Discovery & Data Mining, 2020, pp. 1192–1200.
[5] Y. Huang, Y. Xu, L. Cui, J. Wu, H. Bao, L. Wu, J. Gao, and M. Hu,
“Layoutlmv3: Pre-training for document ai with unified text and image
masking,” Proceedings of the 60th Annual Meeting of the Association
for Computational Linguistics (ACL), pp. 404–419, 2022.
[6] A, “Layoutlm-qt: Enhancing document understanding with query-based
training.”
[7] P. M. L. de Lucena Drumond, L. P. Leite, T. E. de Campos et al.,
“Layoutqt: Layout quadrant tags for lightweight textual+layout fusion
in document understanding,” Engineering Applications of Artificial In-
telligence, vol. 122, p. 106091, 2023.
[8] Y. Momtaz et al., “A modular ocr pipeline for early printed books:
Kraken segmentation + trocr + byt5 post-correction,” Electronics,
vol. 14, p. 3083, 2025.


## Página 6

[9] Y. Hu, H. Wang, X. Zhou, D. Li et al., “Sensilora-rag: Parameter-
sensitive lora and chain-of-thought retrieval-augmented generation for
efficient domain adaptation,” Electronics, vol. 14, no. 10, p. 1961, 2025.
[10] A. Forootani, D. E. Aliabadi, and D. Thr¨an, “Bio-eng-llm ai assist: A
modular chatbot platform for interdisciplinary research and education,”
SoftwareX, vol. 31, p. 102260, 2025.
[11] A. del estudio, “Chatbot universitario con rag y finetuning: comparaci´on
de rag y ajuste fino sobre datos de whatsapp y documentos institu-
cionales,” International Journal of Engineering, Science and Information
Technology, vol. 5, no. 3, pp. 268–277, 2025.
[12] T. Gilbert, X. Chen, N. Doss et al., “Document ai: Benchmarks, models
and applications,” Proceedings of the IEEE, 2021.
[13] Y. Xu, M. Xu, L. Lv et al., “Layoutlmv2: Multi-modal pre-training
for visually-rich document understanding,” in Proceedings of the 58th
Annual Meeting of the Association for Computational Linguistics, 2020.
[14] D. Kang, J. Chen et al., “Pdfminer++: A framework for accurate extrac-
tion of structured information from academic papers,” in Proceedings of
the ACM/IEEE Joint Conference on Digital Libraries (JCDL), 2022.
[15] X. Li, Y. Cui et al., “Structtext: Structured text understanding with
multi-modal transformers,” in Proceedings of the AAAI Conference on
Artificial Intelligence, 2022.
