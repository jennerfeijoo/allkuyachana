"""Genera HTML estático para GitHub Pages. Requiere Python 3.10+."""
import json,re,math,os,unicodedata
from pathlib import Path
from html import escape,unescape
from bibliografia import bibliography, citations as sources
from recursos import TEMAS,GRUPOS,NOTAS,FUENTES,DUDAS,DATOS
os.chdir(Path(__file__).resolve().parent.parent)
def read(path):return Path(path).read_text(encoding="utf-8")
def save(path,data):Path(path).write_text(data.strip()+"\n",encoding="utf-8")
def plain(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>',' ',s))).strip()
def fold(s):return ''.join(c for c in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(c))
def icon(n):
    return f'<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#{n}"/></svg>'
def href(slug):
    page,mark,anchor=slug.partition('#')
    return page+'.html'+mark+anchor
def link(slug,title):return f'<a class="link" href="{href(slug)}">{title} {icon("arrow-right")}</a>'
def photo(image,alt='',loading='lazy'):
    return f'<img src="images/{image}.webp" loading="{loading}" alt="{escape(alt)}">'
def button(slug,title,ico,style=''):
    return f'<a class="btn {style}" href="{href(slug)}">{icon(ico)} {title}</a>'
def heading(name,action=''):
    return f'<div class="section-title"><h2>{name}</h2>{action}</div>'
def body_for(slug,lines):
    if not lines:
        return read('_src/textos/'+slug+'.html')
    text=[]
    listing=False
    for line in lines:
        if listing and not line.startswith('- '):
            text.append('</ol>');listing=False
        if line.startswith('- ') and not listing:
            text.append('<ol>');listing=True
        tag={'# ':'h2','! ':'blockquote','- ':'li'}.get(line[:2],'p')
        text.append(f'<{tag}>'+escape(line if tag=='p' else line[2:])+f'</{tag}>')
    if listing:text.append('</ol>')
    return '\n'.join(text)
book={}
index=[]
for entry in read('_src/guias.txt').strip().split('@ ')[1:]:
    meta,*lines=entry.strip().splitlines()
    slug,topic,title,desc,refs=meta.split('|')
    body=body_for(slug,lines)
    book[slug]=dict(topic=topic,title=title,desc=desc,body=body,refs=refs.split(),minutes=max(1,math.ceil(len(plain(body).split())/205)))
    keys=' '.join(plain(h) for h in re.findall(r'<(?:h[23]|summary)\b[^>]*>(.*?)</',body))
    index.append([title,href(slug),TEMAS[topic][0],desc+' '+keys+' '+' '.join(sorted(set(re.findall(r'[a-z]{4,}',fold(plain(body))))))])
breeds=sorted(json.loads(read('_src/razas.json')),key=lambda row:fold(row[0]))
PICS={'articulo-kaminski':'cachorro','nariz':'sentidos','juego-social':'juego','genetica':'razas','instintos':'sentidos','pausa':'familia','vocalizaciones':'lenguaje','paseo':'conducta','llamada':'juego','basicos':'aprendizaje','moldeado':'trucos','juegos':'sentidos','deportes':'conducta','visitas':'familia','higiene':'cachorro','adolescentes':'conducta','mayores':'problemas','alimentacion':'aprendizaje','cuidados':'familia','convivencia':'juego','emociones':'problemas','socializacion':'juego','bienestar-enriquecimiento':'sentidos','clicker-training':'aprendizaje'}
PROJECT='Allku Yachana'
URL='https://jennerfeijoo.github.io/allkuyachana/'
PAGES=[]
brand='<a class="brand" href="index.html"><img src="assets/allku.svg" width="48" height="48" alt="">Allku Yachana</a>'
paw='<svg viewBox="0 0 40 38" class="paw" aria-hidden="true" fill="currentColor"><ellipse cx="6" cy="16" rx="4.5" ry="6.4" transform="rotate(-25 6 16)"/><ellipse cx="14.8" cy="7.5" rx="4.6" ry="6.6" transform="rotate(-12 14.8 7.5)"/><ellipse cx="26" cy="7.5" rx="4.6" ry="6.6" transform="rotate(12 26 7.5)"/><ellipse cx="34" cy="17" rx="4.5" ry="6.4" transform="rotate(25 34 17)"/><path d="M10 25Q20 5 30 25C37 34 30 39 22 35Q20 34 18 35C8 39 3 33 10 25"/></svg>'
def navbar(page):
    current='guia' if page in book and book[page]['topic']!='blog' else 'blog' if page in book else page
    def tab(slug,title):
        state=' aria-current="page"' if current==slug else ''
        return f'<a{state} href="{href(slug)}">{title}</a>'
    submenu=''.join(f'<a href="guia.html?tema={t}">{icon(ic)}{name}</a>' for t,(name,ic) in TEMAS.items() if t!='blog')
    return f"""<a class="skip" href="#contenido-principal">Saltar al contenido</a>
<header class="site"><div class="wrap bar">{brand}
<nav id="nav" aria-label="Principal">
{tab('index','Inicio')}<div class="drop"><button id="topics-toggle" aria-expanded="false" aria-controls="topics-menu" class="{'active' if current=='guia' else ''}">Guía canina {icon('chevron-down')}</button>
<div id="topics-menu" hidden><div>{submenu}</div>{link('guia','Ver toda la guía')}{link('fuentes','Bibliografía')}</div></div>
{tab('razas','Razas')}{tab('curiosidades','Curiosidades')}{tab('blog','Blog')}{tab('sobre-mi','Sobre mí')}
<a class="small-only" href="guardados.html">Mis lecturas</a><a class="small-only" href="apoyame.html">Apoya el proyecto</a>
</nav><div class="actions"><details class="language"><summary aria-label="ES · Cambiar idioma">ES {icon('chevron-down')}</summary><div>
<a lang="es" hreflang="es" href="{href(page)}">Español</a><a lang="en" hreflang="en" href="en/{href(page)}">English</a><a lang="da" hreflang="da" href="da/{href(page)}">Dansk</a>
</div></details><button aria-label="Buscar en la web" class="round" id="search-open">{icon('search')}</button>
{button('apoyame','Apoyar','heart','small')}
<button id="mobile" class="round small-only" aria-controls="nav" aria-expanded="false" aria-label="Menú de navegación">{icon('menu')}</button></div>
</div></header>"""
footer=f"""<footer class="end"><div class="wrap"><div class="foot-grid">
<div>{brand}<p>Educación canina para todas las familias.</p></div>
<div><strong>Aprender</strong><a href="guia.html">Guía canina</a><a href="razas.html">Directorio de razas</a><a href="test.html">Test canino</a><a href="guardados.html">Mis lecturas</a></div>
<div><strong>Consultar</strong><a href="dudas.html">Preguntas frecuentes</a><a href="glosario.html">Glosario</a><a href="prevencion.html">Salud y urgencias</a><a href="servicios.html">Ayuda profesional</a></div>
<div><strong>El proyecto</strong><a href="sobre-mi.html">Sobre mí</a><a href="blog.html">Blog científico</a><a href="fuentes.html">Bibliografía</a><a href="apoyame.html">Apoyar</a></div>
</div><div class="legal"><span>© Allku Yachana</span><span>Información educativa. Ante dudas de salud, consulta con tu veterinario.</span></div></div></footer>
<dialog id="search" aria-label="Buscar en Allku Yachana"><div class="searchline">{icon('search')}<input type="search" id="query" placeholder="Buscar guías, razas, preguntas…" aria-label="Término de búsqueda" autofocus><button class="round" aria-label="Cerrar buscador" id="close">{icon('x')}</button></div><div class="results" id="results"></div></dialog>"""
def page(slug,title,desc,body,img='amigo',scripts=''):
    PAGES.append(slug)
    alternate=''.join(f'<link rel="alternate" hreflang="{lang}" href="{URL}{folder}{href(slug) if slug!="index" else ""}">' for lang,folder in [('es',''),('en','en/'),('da','da/'),('x-default','')])
    save(href(slug),f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · {PROJECT}</title><meta name="description" content="{escape(desc)}">
{alternate}<link rel="canonical" href="{URL+href(slug) if slug!='index' else URL}">
<link rel="icon" href="assets/allku.svg"><link rel="preload" href="assets/dm.woff2" as="font" type="font/woff2" crossorigin>
<meta property="og:title" content="{escape(title)} · {PROJECT}"><meta property="og:description" content="{escape(desc)}"><meta property="og:image" content="{URL}images/{img}.webp">
<link rel="stylesheet" href="assets/style.css">
<script defer src="assets/ui.js"></script><script defer src="assets/indice.js"></script>{scripts}<script defer src="assets/site.js"></script></head>
<body data-page="{slug}">{navbar(slug)}<main id="contenido-principal">{body}</main>
{footer}</body></html>""")
def card(slug):
    a=book[slug];topic=a['topic']
    return f"""<a class="card" data-slug="{slug}" data-topic="{topic}" href="{href(slug)}">
{photo(PICS.get(slug,topic))}<div><small>{TEMAS[topic][0]} · {a['minutes']} min</small><h3>{a['title']}</h3><p>{a['desc']}</p></div></a>"""
def cards(slugs):
    return '<div class="grid">'+''.join(card(slug) for slug in slugs)+'</div>'
def intro(label,title,desc,img=''):
    return f"""<div class="intro"><div class="wrap"><div><div class="kicker">{paw}{label}</div><h1>{title}</h1><p>{desc}</p></div>{photo(img,'','eager') if img else ''}</div></div>"""
def faq(limit=100):
    return '<div class="faqs">'+''.join(f'<details id="d{i}"><summary>{q}</summary><p>{ans}</p>{link(slug,"Ampliar la respuesta")}</details>' for i,(q,ans,slug) in enumerate(DUDAS[:limit]))+'</div>'
def fact(i):
    title,text,slug=DATOS[i]
    return f'<h3>{title}</h3><p>{text}</p>'+link(slug,'Saber más')
def home():
    topics=''.join(f'<a class="topic" href="guia.html?tema={k}">{photo(k,"","eager")}<span>{TEMAS[k][0]}{icon("arrow-up-right")}</span></a>' for k in list(TEMAS)[:4])
    body=f"""<section class="hero"><div class="wrap">
<div class="copy"><div class="kicker">{paw} Guía canina abierta</div>
<h1>Entiende mejor<br>a tu <span>perro<svg aria-hidden="true" viewBox="0 0 250 22" preserveAspectRatio="none"><path fill="currentColor" d="M2 14Q96 -7 219 5Q248 8 249 14Q249 18 225 15Q110 8 10 21Q-2 22 2 14Z"/></svg></span><b>.</b></h1>
<p>Aprende a interpretar su lenguaje, comprender su comportamiento y educarlo con respeto.</p>
<div class="ctas">{button('guia','Explorar la guía','book-open')}{button('test','Hacer el test','circle-play','outline')}</div></div>
<div class="art"><img src="images/amigo.webp" fetchpriority="high" alt="Pastor australiano con pañuelo naranja y la cabeza inclinada">
<svg class="marks" viewBox="0 0 660 570" aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M98 132l-38-16m59-4L85 70m63 24-7-31" stroke="#fff" stroke-width="9"/>
<path d="M569 216c43 2 62 70 31 80-30 9-30-50 18-40 42 9 44 68 13 119" stroke="#fff" stroke-width="4.5" stroke-dasharray="9 12"/>
<g transform="translate(581 106) rotate(23) scale(3.1)" stroke="white" stroke-width="1.55"><use href="assets/icons.svg#bone" width="24" height="24"/></g>
<path d="M49 344c-26-41-63 2 6 43C116 327 58 309 49 344Z" stroke="#fff" stroke-width="6" transform="rotate(-16 49 344)"/>
</svg></div></div>
<svg class="wave" viewBox="0 0 1440 64" preserveAspectRatio="none" aria-hidden="true"><path fill="white" d="M0 31C302 88 507 -2 777 28S1189 78 1440 12V64H0Z"/></svg></section>
<section class="wrap block topics">{heading('Explora por temas',link('guia','Ver todos los temas'))}<div class="topics-grid">{topics}</div></section>
<section class="wrap block">{heading('Guías para el día a día',link('guia','Todas las guías'))}{cards(['paseo','soledad','juegos'])}</section>
<section class="wrap block"><div class="fact"><div>{icon('lightbulb')}<span>¿Sabías que…?</span></div><div class="slides" aria-live="polite">{''.join(f'<div class="slide">{fact(i)}</div>' for i in range(len(DATOS)))}</div><div class="controls"><button aria-label="Dato anterior" class="round" id="prev">{icon('arrow-left')}</button><button aria-label="Siguiente dato" class="round" id="next">{icon('arrow-right')}</button></div></div></section>
<section class="wrap block two"><div><h2>Preguntas frecuentes</h2>{link('dudas','Ver todas las preguntas')}</div>{faq(5)}</section>
<section class="wrap block">{heading('Blog científico',link('blog','Ir al blog'))}{cards(['articulo-kaminski','nariz','juego-social'])}</section>"""
    page('index','Guía canina abierta','Aprende sobre lenguaje, comportamiento, cuidados, razas y educación canina con guías prácticas y ciencia en español.',body)
home()

def article(slug,a):
    title,desc,topic=a['title'],a['desc'],a['topic']
    img=PICS.get(slug,topic)
    toc=[]
    def anchor(m):
        key='parte-'+str(len(toc)+1)
        toc.append(f'<a href="#{key}">{plain(m[2])}</a>')
        return f'<h2{m[1]}><span id="{key}">{m[2]}</span></h2>'
    body=re.sub(r'<h2([^>]*)>(.*?)</h2>',anchor,a['body'])
    back='blog.html' if topic=='blog' else 'guia.html?tema='+topic
    related=[s for s in book if s!=slug]
    related.sort(key=lambda s:(book[s]['topic']!=topic,-len(set(book[s]['refs'])&set(a['refs']))))
    page(slug,title,desc,f"""<div class="intro reading"><div class="wrap"><div><a class="link" href="{back}">{icon('arrow-left')} {TEMAS[topic][0]}</a>
<h1>{title}</h1><p>{desc}</p><div class="tools"><span>{icon('clock-3')}{a['minutes']} min de lectura</span><button id="save">{icon('bookmark')}Guardar</button>
<button id="print">{icon('printer')}Imprimir</button></div></div>{photo(img,'','eager')}</div></div>
<div class="wrap read"><aside><strong>En esta lectura</strong>{''.join(toc)}<a href="#bibliografia">Bibliografía</a><a href="guardados.html">{icon('bookmark')}Mis lecturas</a></aside>
<article class="prose">{body}<section id="bibliografia"><h2>Bibliografía</h2>{sources(a['refs'])}{link('fuentes','Ver bibliografía completa')}</section>
<div class="note">Esta guía es educativa. Si hay dolor, cambios repentinos de conducta o riesgo de mordida, consulta con tu veterinario. <a href="servicios.html">Cómo buscar ayuda.</a></div>
</article></div><section class="wrap block">{heading('Para seguir aprendiendo',link('guia','Toda la guía'))}{cards(related[:3])}</section>""",img)
for slug,a in book.items():article(slug,a)
def library():
    btns=''.join(f'<button data-group="{t}">{n}</button>' for t,(n,_) in TEMAS.items() if t!='blog')
    guides=[s for s,a in book.items() if a['topic']!='blog']
    blog=[s for s in book if s not in guides]
    desc='Elige un tema o encuentra una guía para lo que te preocupa hoy.'
    page('guia','Guía canina',desc,intro('Biblioteca abierta','Guía canina',desc)+f"""<section class="wrap listing">
<div class="filter"><input type="search" id="filter" placeholder="Buscar por tema, palabra o pregunta…" aria-label="Buscar en la guía">{link('guardados','Mis lecturas')}</div>
<div class="tags"><button data-group="all" aria-pressed="true">Todos los temas</button>{btns}</div>
<div id="status" role="status"></div><button hidden class="link reset">Quitar filtros</button>
{cards(guides)}
<div class="guide-links">{button('razas','Directorio de razas','dog','outline')}{button('dudas','Dudas comunes','messages-square','outline')}{button('glosario','Glosario','book-open','outline')}{button('test','Hacer el test','circle-play')}</div></section>""")
    desc='Estudios sobre perros explicados con su contexto, sus límites y ejemplos cotidianos.'
    page('blog','Blog científico',desc,intro('Investigación','Blog científico',desc)+f'<section class="wrap block">{cards(blog)}</section>')
    desc='Tus guías y artículos guardados en este navegador. Puedes quitarlos desde cada lectura.'
    page('guardados','Mis lecturas',desc,intro('Biblioteca personal','Mis lecturas',desc)+f'<section class="wrap listing"><p id="empty">Todavía no has guardado ninguna lectura. Abre una guía y pulsa «Guardar».</p>{cards(book)}<div class="ctas">{button("guia","Explorar la guía","book-open")}</div></section>')
    desc='Respuestas breves y guías para profundizar en cada situación.'
    page('dudas','Preguntas frecuentes',desc,intro('Convivencia','Preguntas frecuentes',desc)+'<section class="wrap block">'+faq()+'</section>')
    desc='Doce historias sobre los sentidos, la comunicación y los orígenes del perro.'
    page('curiosidades','Curiosidades',desc,intro('¿Sabías que…?','Curiosidades caninas',desc,'sentidos')+'<section class="wrap block grid facts">'+''.join(f'<div class="note" id="dato{i}"><small>Dato {i+1:02}</small>{fact(i)}</div>' for i in range(len(DATOS)))+'</section>','sentidos')
library()
def directory():
    items=[]
    for name,num,g,country,section,alias,path,prov in breeds:
        country=re.sub(r' (Y|De|Del)\b',lambda m:m[0].lower(),country)
        label=escape(country or 'Reconocimiento provisional')
        note=f'<p>{NOTAS[num]}</p>' if num in NOTAS else ''
        aliastext='<p>'+escape(alias)+'</p>' if alias else ''
        url='razas.html#r'+str(num)
        index.append([name,url,'Raza · Grupo '+str(g),alias+' '+country+' '+GRUPOS[g]+' '+str(num)])
        items.append(f"""<details class="breed" data-group="{g}" id="r{num}"><summary><span><small>Grupo {g} · {label}</small>{escape(name)}</span></summary>
{aliastext}<p>{escape(re.sub(r'^[.0-9 ]+','',section) or GRUPOS[g])} · FCI {num}</p>{note}<a class="link" href="https://www.fci.be/es/nomenclature/{escape(path)}">Ficha oficial {icon('external-link')}</a></details>""")
    options=''.join(f'<option value="{i}">{str(i)+" · " if i else ""}{g}</option>' for i,g in enumerate(GRUPOS))
    desc=f'Explora {len(items)} razas de los diez grupos de la FCI, incluidas las de reconocimiento provisional.'
    page('razas','Directorio de razas',desc,intro('Razas y tipos','Directorio de razas',desc,'razas')+f"""<section class="wrap listing">
<p>Consulta su procedencia y clasificación. Abre cada nombre para acceder a su ficha oficial.</p>
<div class="shortcuts">{link('tipos','Los diez grupos y los mestizos')}{link('genetica','¿La raza predice el carácter?')}</div>
<div class="filter"><input type="search" id="filter" aria-label="Buscar raza" placeholder="Buscar por raza, país o variedad…"><select aria-label="Grupo de razas" id="group">{options}</select></div>
<div role="status" id="status"></div><button hidden class="link reset">Quitar filtros</button>
<div class="breed-list">{''.join(items)}</div><p class="fine">Consulta también la <a href="https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-information/brachycephalic-obstructive-airway-syndrome-boas">guía de la Universidad de Cornell sobre problemas respiratorios en perros braquicéfalos</a>. Clasificación según la <a href="https://www.fci.be/es/nomenclature/">nomenclatura de la FCI</a>. Las notas prácticas de las razas destacadas son orientativas. Cada perro tiene sus propias preferencias.</p></section>""",'razas')
directory()
def simple(slug,title,label,desc,content,img=''):
    page(slug,title,desc,intro(label,title,desc,img)+f'<article class="wrap solo prose">{content}</article>',img or 'amigo')
simple('sobre-mi','Sobre mí','Allku Yachana','Soy Jenner. En esta guía comparto formas de entender mejor a los perros y de aprender junto a ellos.',f"""
<figure>{photo('jenner','Jenner y Punku al aire libre','eager')}<figcaption>Jenner y Punku</figcaption></figure>
<h2>Por qué existe esta guía</h2><p>Un perro se para en mitad de la acera. Antes de insistir en que camine, podemos mirar qué hay delante, escuchar el ruido de la calle o comprobar si algo le molesta. Ese momento de curiosidad es el punto de partida de Allku Yachana.</p>
<p>He querido reunir en español lo que muchas familias buscan por separado en manuales de conducta, artículos científicos y guías de educación. El acceso es gratuito y no requiere registro.</p>
<h2>Cómo entiendo la educación</h2><p>Observar primero, adaptar el entorno y enseñar con recompensas. En las guías encontrarás pasos pequeños, señales para detenerte y criterios para pedir ayuda. En el blog distingo lo que se observó en cada estudio de las conclusiones que podemos llevar a casa.</p>
<p><a href="fuentes.html">Consultar bibliografía y criterios editoriales</a></p>{button("guia","Explorar la guía","book-open")}""")
simple('apoyame','Apoya el proyecto','Guía canina abierta','Ayuda a mantener el acceso gratuito a los recursos de Allku Yachana.',f"""<h2>Una aportación voluntaria</h2><p>Tu apoyo permite dedicar tiempo a investigar, preparar ejercicios y mantener esta biblioteca abierta. La aportación se realiza en la plataforma de PayPal, donde puedes revisar los datos antes de confirmar.</p>
<a class="btn" href="https://paypal.me/jennerfeijoo">{icon('heart')} Apoyar con PayPal</a>
<h2>Comparte la guía</h2><p>Si conoces a alguien que acaba de adoptar o tiene dudas sobre su perro, puedes enviarle esta biblioteca.</p><button class="btn outline" id="share">{icon('copy')}Copiar enlace</button><p id="copied" role="status"></p>""",'familia')
simple('servicios','Cómo elegir ayuda profesional','Servicios caninos','Qué preguntar antes de contratar una consulta de conducta, un paseo educativo o una guardería.',"""
<h2>Consulta de comportamiento</h2><p>Si hay dolor, miedo intenso, lesiones o riesgo de mordida, empieza por una revisión veterinaria. Solicita orientación en medicina del comportamiento. Describe episodios, frecuencia, cambios en casa y medidas de seguridad. No provoques una reacción para grabarla.</p>
<p>Pregunta qué formación tiene el profesional, qué hará si el perro se asusta y cómo coordinará el trabajo con tu clínica. Busca un plan escrito con metas observables y seguimiento. Desconfía de resultados garantizados y métodos que empleen intimidación, dolor o exposición forzada.</p>
<h2>Paseos educativos</h2><p>Comprueba el equipo, el número de perros por persona, los criterios de compatibilidad y las medidas ante un escape. Pide una primera salida conjunta para observar cómo gestiona cruces y pausas.</p>
<h2>Guardería de día</h2><p>Visita las instalaciones. Comprueba que existen descansos reales, espacios para separarse, supervisión y un protocolo veterinario. Si la convivencia en grupo le resulta abrumadora, considera cuidados individuales.</p>
<p><a href="https://avsab.org/resources/position-statements/">Recomendaciones de la AVSAB sobre métodos de educación</a></p>""",'familia')
simple('fuentes','Bibliografía y créditos','Documentación','Bibliografía de consulta y criterios de la guía.',f"""<h2>Cómo se preparan las lecturas</h2><p>La guía reúne explicaciones propias, contenidos revisados del proyecto y ejercicios educativos. Las referencias de cada página permiten ampliar la lectura. Los resultados de estudios concretos se describen con su contexto. Las decisiones clínicas corresponden al equipo veterinario de cada animal.</p>
{bibliography()}
<h2>Recursos visuales</h2><p>Imagen de Jenner y Punku del archivo del proyecto. Ilustraciones fotográficas creadas con IA para esta web. Son imágenes de acompañamiento, sin valor diagnóstico. Iconos de <a href="assets/Lucide-LICENSE.txt">Lucide</a> y tipografía <a href="assets/DM-Sans-LICENSE.txt">DM Sans</a>.</p>
<h2>Preferencias locales</h2><p>Las lecturas guardadas, la ronda en curso y la última puntuación del test se almacenan en este navegador. Puedes retirarlas desde cada lectura y desde el test, o borrar los datos del sitio. El buscador funciona en tu dispositivo.</p>""")
glossary=[
 ('Antecedente','Lo que sucede justo antes de una conducta. Ejemplo: se oye el timbre.'),
 ('Captura','Marcar y reforzar una acción que el perro ofrece espontáneamente.'),
 ('Condicionamiento clásico','Aprendizaje de relaciones entre acontecimientos. El tintineo del arnés puede anticipar el paseo.'),
 ('Condicionamiento operante','Cambio en la probabilidad futura de una conducta en función de sus consecuencias.'),
 ('Contracondicionamiento','Asociar un estímulo con nuevas experiencias para cambiar la respuesta emocional que provoca.'),
 ('Desensibilización','Exposición de intensidad inicialmente muy baja que aumenta de forma gradual según la respuesta del individuo.'),
 ('Enriquecimiento','Cambios que permiten satisfacer necesidades físicas, sociales, sensoriales o cognitivas.'),
 ('Etograma','Catálogo de conductas definidas de forma que diferentes observadores puedan identificarlas.'),
 ('Etología','Disciplina que estudia el comportamiento animal, sus mecanismos, desarrollo, función y evolución.'),
 ('Generalización','Responder a una señal aprendida aunque cambien elementos como lugar, superficie o persona.'),
 ('Habituación','Disminución de la respuesta ante un estímulo repetido sin consecuencias relevantes.'),
 ('Latencia','Tiempo entre una señal y el inicio de la respuesta.'),
 ('Marcador','Sonido, palabra o gesto que indica el instante preciso de una acción que será reforzada.'),
 ('Moldeado o shaping','Refuerzo de aproximaciones sucesivas a una acción final.'),
 ('Piloerección','Elevación involuntaria del pelo. Se interpreta junto al resto de la postura y el entorno.'),
 ('Reactividad','Respuesta intensa a un estímulo. Describe lo que ocurre sin identificar por sí sola el motivo.'),
 ('Refuerzo positivo','Una consecuencia añadida hace más probable que una conducta vuelva a ocurrir en circunstancias similares.'),
 ('Sensibilización','Aumento de la respuesta a un estímulo tras una o más exposiciones.'),
 ('Umbral','Intensidad a partir de la cual aparece una respuesta definida. Puede variar de un momento a otro.'),
 ('Umwelt','Mundo perceptivo propio de un organismo según sus sentidos, necesidades y posibilidades de acción.')]
simple('glosario','Glosario canino','Diccionario','Veinte términos para entender la ciencia del comportamiento.',''.join(f'<h2 id="g{i}">{q}</h2><p>{a}</p>' for i,(q,a) in enumerate(glossary)))
page('test','Test canino','Pon a prueba lo que sabes sobre perros.',intro('Aprende jugando','Test canino','Cinco preguntas por ronda, con la respuesta después de cada elección.')+"""
<section class="wrap solo"><div class="quiz" id="quiz" aria-live="polite"></div><noscript>Activa JavaScript para hacer el test.</noscript></section>""",scripts='<script defer src="quiz-questions.js"></script><script defer src="assets/test.js"></script>')
for i,(q,ans,slug) in enumerate(DUDAS):index.append([q,'dudas.html#d'+str(i),'Dudas',ans])
for i,(q,ans,slug) in enumerate(DATOS):index.append([q,'curiosidades.html#dato'+str(i),'Curiosidad',ans])
for i,(q,ans) in enumerate(glossary):index.append([q,'glosario.html#g'+str(i),'Glosario',ans])
for s,n in [('guardados','Mis lecturas guardadas'),('guia','Guía canina'),('test','Test canino'),('razas','Directorio de razas'),('servicios','Servicios y ayuda profesional'),('apoyame','Apoyar el proyecto'),('fuentes','Bibliografía y fuentes'),('sobre-mi','Sobre mí'),('dudas','Preguntas frecuentes'),('curiosidades','Curiosidades'),('blog','Blog científico'),('glosario','Glosario')]:
    index.append([n,href(s),'Página',''])
save('assets/indice.js','const indice = '+json.dumps(index,ensure_ascii=False,indent=None)+';')
save('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+URL+folder+(href(s) if s!='index' else '')+'</loc></url>\n' for folder in ("","en/","da/") for s in PAGES if s!='guardados')+'</urlset>')
print(len(PAGES),'páginas,',len(book),'lecturas,',len(index),'entradas')

# La primera opción es la clave. El navegador baraja cada ronda y sus opciones.
levels=json.loads(read('_src/preguntas.json'))
for i,(term,definition) in enumerate(glossary):
    levels[1].append([f'¿Qué término corresponde a esta definición? {definition}',term,*[glossary[(i+j)%len(glossary)][0] for j in (3,7,9)]])
selected=[297,166,15,342,39,143,183,235,61,147,86,148,270,257,97,255,161,84,290,119,111,122,336,101,172,218,253,140,285,88,293,38,83,44,53,211,269,228,312,263]
levels.append([[f'¿En qué grupo de la FCI se clasifica la raza {name}?',GRUPOS[g],*[GRUPOS[(g-1+j)%10+1] for j in (2,5,7)]] for name,num,g,*_ in breeds if num in selected])
assert all(len(q)==len(set(q))==5 for level in levels for q in level)
save('quiz-questions.js','const preguntas = '+json.dumps(levels,ensure_ascii=False)+';')
print([len(level) for level in levels])

from idiomas import translate_site
translate_site(PAGES, index, breeds, levels, selected, URL)
