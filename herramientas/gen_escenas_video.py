"""
Escenas del video de simulación de las obras de teatro de Lumi (El Fénix sobre el Lago e Inoka).
Genera obra-<obra>-escenas-es.html y obra-<obra>-escenas-en.html: un carrusel que lleva a cada
escena del video de YouTube (?t=segundos) y una hoja imprimible con todas las escenas.

Uso:  python3 herramientas/gen_escenas_video.py RUTA_SRT_FENIX_ES RUTA_SRT_FENIX_EN RUTA_SRT_INOKA_EN
La narración en inglés y la del Fénix en español salen de los subtítulos (.srt) de los videos;
la de Inoka en español está escrita aquí.
"""
import html, re, sys, os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

# ---------------------------------------------------------------- subtítulos
def leer_srt(ruta):
    s = open(ruta, encoding="utf-8-sig").read().strip()
    out = []
    for blk in re.split(r"\n\s*\n", s):
        L = blk.strip().splitlines()
        if len(L) < 2 or "-->" not in L[1]:
            continue
        def t2s(t):
            h, m, r = t.strip().split(":"); sec, ms = r.split(",")
            return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
        a, b = [t2s(x) for x in L[1].split("-->")]
        txt = " ".join(L[2:]).strip()
        out.append([a, b, txt])
    return out

def limpiar(t):
    t = t.replace(" 's", "'s").replace("n 't", "n't").replace(" 'll", "'ll").replace("n 'tt", "n't")
    t = t.replace("Let 's", "Let's").replace("It 's", "It's").replace("it 's", "it's").replace("do n't", "don't")
    t = t.replace("ca n't", "can't").replace("can not", "cannot").replace("was n't", "wasn't").replace("had n't", "hadn't")
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r"\s{2,}", " ", t)
    return t.strip()

def narracion(cues, ini, fin, quitar=()):
    trozos = [c[2] for c in cues if ini - 0.05 <= c[0] < fin - 0.05 and not any(q in c[2] for q in quitar)]
    t = limpiar(" ".join(trozos))
    t = t.replace("Mrs. O'Leary", "Mrs. O'Leary")
    t = re.sub(r"«\s*", "«", t); t = re.sub(r"\s*»", "»", t)
    t = t.replace("!\n»", "!»").replace("! ».", "!»")
    if t and t[-1] not in ".!?»…\"”":
        t += "."
    return t

# Correcciones de errores de la traducción automática, solo para el texto de la hoja
CORR_EN = [
    ("knocks over the flashlight", "knocks over the lantern"),
    ("The flashlight is a prop", "The lantern is a prop"),
    ("raises his flashlight", "raises his lantern"),
    ('"All lost, except wife, children, and energy."', '"All gone but wife, children and energy."'),
    (': "All lost, except wife, children, and energy."', ': "All gone but wife, children and energy."'),
    ("the weaver sounds root against root and sings the first and second chorus",
     'the weaver starts the song "Root to Root" and everyone sings the first and second chorus'),
    ("The sign says : ", "The sign says: "),
    ("prepared!\".", "prepared!\""),
]
def corregir_en(t):
    for a, b in CORR_EN:
        t = t.replace(a, b)
    return t

# ---------------------------------------------------------------- datos
YT = {
    "fenix-lago": {"es": "dFCsfrRAxNY", "en": "QxPhj829mBE"},
    "inoka": {"es": "hiPgxCnPeyM", "en": "mEsUkHF8EXw"},
}

# Fénix: el video en inglés se cortó en YouTube (frase del documental, 1:08.6–1:14.2)
FENIX_EN_CORTE = (68.6, 74.2)
# Video en español: si se corta la frase «Comenta FENIX» (1:18.7–1:25.6), poner aquí (78.7, 85.6)
FENIX_ES_CORTE = (78.7, 85.6)

def ajustar(t, corte):
    if corte and t >= corte[1]:
        return t - (corte[1] - corte[0])
    return t

FENIX = [  # (t_es sin corte, t_en sin corte, título es, título en, quién es, quién en)
 (124.8, 108.6, "El teatro antes de empezar", "The theater before the show", "El público; el telón está cerrado.", "The audience; the curtain is closed."),
 (146.8, 129.3, "Acto I · Se abre el telón", "Act I · The curtain rises", "Narradores (6.º), animalitos y la vaca Daisy (prekínder), vecinos (4.º y 5.º).", "Narrators (6th), barn animals and Daisy the cow (Pre-K), neighbors (4th and 5th)."),
 (182.2, 160.6, "Acto I · El viento del sudoeste", "Act I · The southwest wind", "Vientos (2.º y 3.º).", "Winds (2nd and 3rd)."),
 (199.0, 177.7, "Acto I · La señora O'Leary en el establo", "Act I · Mrs. O'Leary in the barn", "Señora O'Leary, la vaca Daisy y los animalitos (prekínder).", "Mrs. O'Leary, Daisy the cow and the barn animals (Pre-K)."),
 (219.3, 196.8, "Acto I · «¡Alto!»: el Bombero Jefe congela la escena", "Act I · “Stop!” The Fire Chief freezes the scene", "Bombero Jefe; todos los demás, quietos.", "Fire Chief; everyone else frozen."),
 (241.8, 220.3, "Acto I · Daisy y la linterna", "Act I · Daisy and the lantern", "La vaca Daisy, la señora O'Leary y los animalitos.", "Daisy the cow, Mrs. O'Leary and the barn animals."),
 (262.0, 241.1, "Acto I · Entran las llamitas", "Act I · The little flames enter", "Llamitas (kínder), señora O'Leary.", "Little flames (kindergarten), Mrs. O'Leary."),
 (277.8, 256.2, "Acto II · El viento, el río y la orilla del lago", "Act II · The wind, the river and the lakeshore", "Vientos y chispas (2.º y 3.º), el río (1.º), prekínder con sus guías de 5.º.", "Winds and sparks (2nd and 3rd), the river (1st), Pre-K with their 5th-grade guides."),
 (306.1, 286.3, "Acto II · Las llamitas «cruzan» el río", "Act II · The little flames “cross” the river", "Llamitas (kínder) con sus maestras, el río (1.º).", "Little flames (kindergarten) with their teachers, the river (1st)."),
 (325.7, 306.1, "Acto II · La evacuación", "Act II · The evacuation", "Vecinos (4.º y 5.º).", "Neighbors (4th and 5th)."),
 (351.2, 330.5, "Acto II · La Torre de Agua y los guías", "Act II · The Water Tower and the guides", "Un alumno de 6.º con la Torre de Agua, Bombero Jefe, guías de 5.º y prekínder.", "A 6th grader with the Water Tower, the Fire Chief, 5th-grade guides and Pre-K."),
 (376.4, 352.1, "Acto II · Llega la lluvia", "Act II · The rain comes", "Todos los del acto II; narradores.", "Everyone in Act II; narrators."),
 (400.9, 374.6, "Cambio de escenario: giran los paneles", "Set change: the panels turn", "Equipo técnico, vestido de negro.", "Technical crew, dressed in black."),
 (428.1, 401.4, "Acto III · Entran los constructores", "Act III · The builders enter", "Arquitecto y constructores (4.º y 5.º).", "The Architect and the builders (4th and 5th)."),
 (451.1, 424.2, "Acto III · «Todo perdido, menos…»", "Act III · “All gone but…”", "Agente de bienes raíces, Vecino 1.", "Real estate agent, Neighbor 1."),
 (478.1, 447.6, "Acto III · La bandera de Chicago", "Act III · The Chicago flag", "Dos alumnos de 6.º con la bandera, narradores.", "Two 6th graders with the flag, narrators."),
 (500.8, 467.5, "Acto IV · Todos los grados se reúnen", "Act IV · All the grades gather", "Todo el elenco; al centro, la señora O'Leary.", "The whole cast; in the center, Mrs. O'Leary."),
 (533.8, 500.6, "Acto IV · «¡Siempre alerta!» y el Canto del Fénix", "Act IV · “Always alert!” and the Phoenix Song", "Todo el elenco.", "The whole cast."),
 (572.6, 538.3, "Reverencia por grados", "Bow by grade", "Todo el elenco, de prekínder a 6.º.", "The whole cast, from Pre-K to 6th."),
]

INOKA = [  # (t_es, t_en, título es, título en, quién es, quién en, narración es)
 (104, 95.6, "Antes de la función", "Before the show", "El público; el telón está cerrado.", "The audience; the curtain is closed.",
  "Lo que van a ver no es la obra completa: es una simulación de «Inoka: El aliento de la pradera y la gente de Illinois», para que directores y alumnos vean cómo se monta cada escena. Es una obra sobre un pueblo que sigue vivo, la tribu Peoria de Oklahoma. Por eso, como verán, ningún niño va disfrazado: cada personaje se reconoce por lo que hace y por lo que lleva en las manos. Miramos el escenario como lo verá el público: cuando digamos «izquierda» o «derecha», es la izquierda y la derecha de ustedes."),
 (141, 133.3, "Acto I · Entra la naturaleza", "Act I · Nature enters", "La naturaleza (prekínder y kínder): viento, flores, pájaros y bisontes; músicos (1.º y 2.º); guías (5.º).", "Nature (Pre-K and kindergarten): wind, flowers, birds and bison; musicians (1st and 2nd); guides (5th).",
  "Acto primero: el latido de la pradera. Se abre el telón con poca luz. Se oye un tambor de mano lento y parejo, como un latido, no el tam-tam de las películas. A los dos lados del frente, los músicos de primero y segundo tocan palos de lluvia y sonajas de semillas. Con el tambor entran despacio los niños de prekínder y kínder. Son la naturaleza de Illinois: el viento con sus cintas, las flores de la pradera, los pájaros con alas de fieltro y los bisontes con dos cuernitos en una diadema. No dicen nada: se expresan con el cuerpo. Mientras entran, la luz sube poco a poco, como un amanecer. Conviene que entren en grupos pequeños, con sus guías de quinto entre bastidores."),
 (193, 182.2, "Acto I · Hablan los narradores", "Act I · The narrators speak", "Narradores (6.º); la naturaleza, quieta en semicírculo.", "Narrators (6th); nature, frozen in a semicircle.",
  "Los pequeños se quedan quietos en semicírculo y el tambor baja hasta callar. Ya es de día. Los narradores de sexto dan un paso al frente y cuentan que, mucho antes de las autopistas, en estas praderas y ríos vivía en muchas aldeas un pueblo que se llamaba a sí mismo Inoka. Pueden leer en su carpeta negra: no hace falta memorizar."),
 (220, 206.4, "Acto II · La casa larga", "Act II · The longhouse", "Niños de 1.º y 2.º con canastos y tallos.", "1st and 2nd graders with baskets and plant stalks.",
  "Acto segundo: las tres hermanas y el hogar de esteras. Entran los de primero y segundo con canastos y tallos. Al fondo está la casa larga: larga y baja como un túnel, hecha de varas en arco y cubierta de esteras de junco, con la puerta en un extremo. En verano vivían juntas varias familias en una casa así. En invierno usaban casas redondas más pequeñas, los wigwams. No es un tipi: conviene explicárselo a los niños."),
 (254, 237.6, "Acto II · Las tres hermanas", "Act II · The Three Sisters", "Maíz, Frijol y Calabaza (1.º y 2.º).", "Corn, Bean and Squash (1st and 2nd).",
  "Este es el corazón del acto: las tres hermanas. El niño Maíz se pone de pie, alto y firme con su tallo. La niña Frijol se pone a su lado y enrolla la guía de papel en el tallo, como si trepara hacia la luz. La niña Calabaza se agacha a sus pies y extiende sus hojas grandes sobre el suelo. Cada uno dice su frase en ese orden. Es una imagen que los niños entienden enseguida: tres plantas que se ayudan a crecer."),
 (287, 267.5, "Acto II · La Agricultora y la Tejedora", "Act II · The Farmer and the Weaver", "Agricultora y Tejedora; las tres hermanas.", "The Farmer and the Weaver; the Three Sisters.",
  "Entre los Inoka, las mujeres cultivaban los huertos. La Agricultora se acerca con su canasto y recuerda que la tierra da abundancia gracias a la unión. Después, la Tejedora, sentada delante de la casa, levanta su estera a medio tejer: un junco solo se rompe, pero trenzados todos juntos protegen a las familias. Las dos ideas son la misma, y es bueno que los niños se den cuenta."),
 (317, 292.3, "Acto II · La canción «Raíz con raíz»", "Act II · The song “Root to Root”", "Todo el acto II; la Tejedora empieza la canción.", "Everyone in Act II; the Weaver starts the song.",
  "Al terminar, la Tejedora empieza la canción «Raíz con raíz» y todos cantan el primer y el segundo estribillo. Cada verso se canta dos veces, para que los pequeños puedan repetirlo. Los niños se mecen de un lado a otro, tomados de la mano o con los tallos en alto. La canción completa, con su letra, está en Lumi."),
 (338, 311.8, "Cambio de escenario", "Set change", "Equipo técnico, vestido de negro; salen 1.º y 2.º y entran 3.º y 4.º.", "Technical crew, dressed in black; 1st and 2nd exit and 3rd and 4th enter.",
  "Entre el segundo y el tercer acto hay un cambio breve. El equipo técnico, vestido de negro, lleva la casa larga a un lado, porque en el tercer acto el escenario es el río. Los de primero y segundo salen en silencio y entran los de tercero y cuarto con las telas. Hay que ensayarlo: debe durar menos de un minuto."),
 (349, 335.5, "Acto III · El río", "Act III · The river", "El río (3.º y 4.º), narrador.", "The river (3rd and 4th), narrator.",
  "Acto tercero: las rutas del río. Cuatro alumnos de tercero y cuarto mueven las telas azules, una azul rey y otra turquesa, como las aguas del río Illinois. Las sonajas suenan suaves, como el agua. El narrador explica que los ríos no eran fronteras, sino caminos que unían las aldeas de la confederación: kaskaskia, peoria, tamaroa, cahokia y michigamea."),
 (386, 361.7, "Acto III · Las canoas", "Act III · The canoes", "Navegante Peoria y los niños de las canoas; el río.", "The Peoria Navigator and the canoe children; the river.",
  "Por el fondo izquierdo entran dos canoas. Son siluetas de cartón pintadas como madera, que los niños llevan a la cintura con unas correas. Caminan despacio, remando en el aire, como si flotaran detrás del río. En la primera viene el Navegante Peoria, que saluda a la aldea vecina y trae carne de bisonte y pieles de castor. Las canoas de verdad se tallaban en un solo tronco."),
 (412, 388.0, "Acto III · El trueque", "Act III · The trade", "Navegante Peoria y Comerciante Kaskaskia.", "The Peoria Navigator and the Kaskaskia Trader.",
  "La canoa llega a la orilla kaskaskia, al frente derecho. La Comerciante lo recibe y cambian lo que traen: él ofrece las pieles de fieltro; ella, un cuenco de barro y conchas de río. Después, el narrador recuerda que cerca de estos ríos había florecido siglos antes Cahokia, la ciudad de los montículos, que ya estaba vacía cuando los Inoka navegaban por aquí."),
 (444, 411.2, "Acto III · El Mensajero", "Act III · The Messenger", "Mensajero de la aldea; el río recoge sus telas.", "The village Messenger; the river folds its fabrics.",
  "Por el fondo derecho entra el Mensajero de la aldea, el tercero en la fila, con paso firme y su bastón de juncos trenzados. Anuncia que los jefes y los ancianos convocan la asamblea de la estación. Con esa noticia termina el acto: los ríos doblan sus telas y todos se preparan para el consejo."),
 (464, 430.2, "Acto IV · El círculo del consejo", "Act IV · The council circle", "El consejo (5.º y 6.º); detrás, de 1.º a 4.º; a los lados, los más pequeños.", "The council (5th and 6th); behind them, 1st to 4th; on the sides, the youngest.",
  "Acto cuarto: la asamblea. Los alumnos de quinto y sexto forman el círculo del consejo alrededor de un fogón simbólico de papel o de tela naranja, nunca de fuego real. Detrás se sientan en un gran semicírculo los de primero a cuarto, y a los lados, al frente, los más pequeños. Toda la escuela es la comunidad que escucha. El silencio de este momento es importante: hay que ensayarlo."),
 (495, 459.1, "Acto IV · Hablan los líderes", "Act IV · The leaders speak", "Guardiana de la Memoria, Líder Kaskaskia y Líder Peoria.", "The Keeper of Memory, the Kaskaskia Leader and the Peoria Leader.",
  "En el consejo, quien habla se pone de pie y pasa delante del círculo, de cara al público; los demás escuchan, y cuando termina vuelve a su sitio. Primero, la Guardiana de la Memoria explica que no había rey: cada aldea tenía sus jefes y las grandes decisiones se tomaban por consenso. Después, la Líder Kaskaskia habla de la verdadera fuerza de una comunidad, y el Líder Peoria cuenta lo que significaba ofrecer el calumet. El calumet se menciona, pero no sale a escena: es un objeto sagrado."),
 (530, 491.9, "Acto IV · Llegan los franceses", "Act IV · The French arrive", "Narrador y Guardiana de la Memoria; los franceses solo se mencionan.", "The narrator and the Keeper of Memory; the French are only mentioned.",
  "El narrador cuenta que en 1673 llegaron por el río Jacques Marquette y Louis Joliet, y que el nombre «Illinois» viene de una palabra parecida a «Illiniwek». Los franceses no salen a escena: solo se mencionan. Entonces la Guardiana de la Memoria se pone de pie por última vez y recuerda que el nombre con que ellos se llamaban era otro: Inoka."),
 (554, 515.7, "Acto V · Todo el elenco", "Act V · The whole cast", "Todo el elenco, en filas, con los pequeños delante; narradores.", "The whole cast, in rows, with the little ones in front; narrators.",
  "Acto quinto: el legado vivo. Todo el elenco se va uniendo poco a poco, en filas, con los pequeños delante, y da un paso al frente a la vez. Los narradores cuentan que los Inoka tuvieron que dejar Illinois: primero hacia Missouri, después a Kansas y, en 1867, a lo que hoy es Oklahoma. Y allí siguieron. Este acto se dice en presente: la historia no terminó."),
 (585, 545.8, "Acto V · Hablan los alumnos de hoy", "Act V · Today's students speak", "Cinco alumnos de distintos grados (1.º, 3.º, 4.º, 5.º y 6.º).", "Five students from different grades (1st, 3rd, 4th, 5th and 6th).",
  "Ahora hablan los alumnos de hoy. En este orden, cada uno da un paso al frente, dice su frase y vuelve a su fila. El de quinto presenta a la tribu Peoria de Oklahoma. La de tercero cuenta que los niños vuelven a aprender su lengua, el miami-illinois. Los de primero, cuarto y sexto dicen lo que ellos nos enseñan. Es bonito que los cinco sean de grados distintos: así se ve que toda la escuela lleva la historia."),
 (613, 574.5, "Acto V · Coro final y «Legado de la pradera»", "Act V · Final chorus and “Legacy of the Prairie”", "Todo el elenco.", "The whole cast.",
  "Y entonces, todos a la vez: «¡Somos la memoria de la pradera, somos el aliento del gran río, somos el presente y el legado de la gente de Illinois!». Conviene ensayar este coro aparte, para que lo digan juntos, fuerte y claro, sin gritar. Suenan los tambores de mano y empieza «Legado de la pradera». Todo el elenco canta tomado de la mano, con pasos sencillos —un paso a un lado y luego al otro—, sin imitar danzas indígenas. La luz se vuelve dorada. La canción completa, con su letra, también está en Lumi."),
 (655, 615.0, "Saludo final", "Curtain call", "Todo el elenco, tomado de la mano.", "The whole cast, holding hands.",
  "Al terminar la canción, todo el elenco hace una reverencia tomado de la mano mientras se cierra el telón. Mucha suerte con su función."),
]

INOKA_FOTOS_EN = {}  # mismas imágenes en los dos idiomas

TXT = {
 "es": dict(lang="es", otro="en", idioma_lbl="Idioma", otro_nombre="English", este="Español",
   menu=[("index-es.html", "Inicio"), ("grados-es.html", "Por grado"), ("materias-es.html", "Por materia"), ("teatro-es.html", "Teatro"), ("cuentos-es.html", "Cuentos")],
   menu_lbl="Menú principal", saltar="Saltar al contenido", logo="Lumi — página de inicio", home="index-es.html",
   h1="{t} · Escenas del video", volver="← La obra", produccion="🎬 Guía de producción",
   intro="Todas las escenas de la simulación en video, una por una. Cada imagen lleva al momento justo del video. Para los ensayos, imprima la hoja de escenas o guárdela en PDF.",
   imprimir="🖨️ Imprimir o guardar en PDF", ver_todo="▶️ Ver el video completo", sr_yt=" (YouTube, se abre en una pestaña nueva)",
   anclas_lbl="Partes de la página", a1="Recorrer las escenas", a2="Hoja de escenas para los ensayos",
   car_h="Recorrer las escenas", car_ayuda="Use los botones o las flechas ← → del teclado.",
   ant="◀ Anterior", sig="Siguiente ▶", ant_sr="Escena anterior", sig_sr="Escena siguiente",
   de="Escena {n} de {t}", ver_esc="▶️ Ver esta escena en el video ({m})", quien="En escena:", lista_h="Hoja de escenas para los ensayos",
   lista_intro="Cada escena con su imagen, quién está en escena y lo que explica la narración del video.",
   narr="Narración:", miniaturas="Todas las escenas", ir="Ir a la escena {n}: {t}",
   nota="Las imágenes son de la simulación hecha con inteligencia artificial: muestran la idea del montaje, no cómo debe verse exactamente en su escuela.",
   arriba="↑ Volver arriba", pie_obra="Obra de José M. Fernández"),
 "en": dict(lang="en", otro="es", idioma_lbl="Language", otro_nombre="Español", este="English",
   menu=[("index.html", "Home"), ("grados.html", "By grade"), ("materias.html", "By subject"), ("teatro.html", "Theater"), ("cuentos.html", "Stories")],
   menu_lbl="Main menu", saltar="Skip to content", logo="Lumi — home page", home="index.html",
   h1="{t} · Scenes from the video", volver="← The play", produccion="🎬 Production guide",
   intro="Every scene of the video simulation, one by one. Each picture takes you to the exact moment in the video. For rehearsals, print the scene sheet or save it as a PDF.",
   imprimir="🖨️ Print or save as PDF", ver_todo="▶️ Watch the full video", sr_yt=" (YouTube; opens in a new tab)",
   anclas_lbl="Parts of this page", a1="Browse the scenes", a2="Scene sheet for rehearsals",
   car_h="Browse the scenes", car_ayuda="Use the buttons or the ← → arrow keys.",
   ant="◀ Previous", sig="Next ▶", ant_sr="Previous scene", sig_sr="Next scene",
   de="Scene {n} of {t}", ver_esc="▶️ Watch this scene in the video ({m})", quien="On stage:", lista_h="Scene sheet for rehearsals",
   lista_intro="Each scene with its picture, who is on stage, and what the video narration explains.",
   narr="Narration:", miniaturas="All scenes", ir="Go to scene {n}: {t}",
   nota="The pictures come from the AI-made simulation: they show the idea of the staging, not exactly how it must look at your school.",
   arriba="↑ Back to top", pie_obra="A play by José M. Fernández"),
}

OBRAS = {
 "fenix-lago": dict(titulo={"es": "El Fénix sobre el Lago", "en": "The Phoenix on the Lake"}, img="fenix-escena-{:02d}.jpg"),
 "inoka": dict(titulo={"es": "Inoka", "en": "Inoka"}, img="inoka-escena-{:02d}.jpg",
               completo={"es": "«Inoka: El aliento de la pradera y la gente de Illinois»", "en": "“Inoka: The Breath of the Prairie and the People of Illinois”"}),
}

def mmss(s):
    s = int(s); return f"{s // 60}:{s % 60:02d}"

CSS = """
.obra-cab{background:var(--cie);padding:1.4rem 0}
.obra-cab h1{font-size:clamp(1.8rem,4.5vw,2.5rem)}
.obra-cab .autor{margin:.3rem 0 0;font-weight:700;font-size:1.15rem}
.herr{display:flex;gap:.5rem;flex-wrap:wrap;margin:1rem 0 0}
.herr button,.herr a{display:inline-flex;align-items:center;min-height:44px;padding:0 1rem;border-radius:999px;border:2px solid var(--pet);background:#fff;color:var(--pet);font:inherit;font-weight:700;text-decoration:none;cursor:pointer}
.herr a.destacado{background:var(--pet);color:#fff;font-size:1.1rem;padding:0 1.4rem;box-shadow:0 3px 10px rgba(25,79,90,.3)}
.herr a.destacado:hover{filter:brightness(1.15)}
.herr button:hover,.herr a:not(.destacado):hover{background:var(--cie)}
main .seccion{scroll-margin-top:120px}
.carrusel{border:2px solid var(--borde);border-radius:18px;padding:1rem;background:#fff}
.carrusel:focus-within{box-shadow:0 0 0 3px var(--ama)}
.car-foto{display:block;position:relative;border-radius:14px;overflow:hidden;background:#000}
.car-foto img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}
.car-foto .play{position:absolute;right:.8rem;bottom:.8rem;background:rgba(0,0,0,.7);color:#fff;border-radius:999px;padding:.35rem .9rem;font-weight:700;font-size:.95rem}
.car-info{margin:.8rem 0 .2rem}
.car-cont{display:inline-block;font-size:.9rem;font-weight:700;background:var(--cie);border-radius:999px;padding:.1rem .7rem}
.car-info h3{font-size:1.35rem;margin:.4rem 0 .2rem}
.car-info p{margin:.2rem 0}
.car-botones{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin:.8rem 0 0}
.car-botones button,.car-botones a{display:inline-flex;align-items:center;min-height:48px;padding:0 1.1rem;border-radius:999px;border:2px solid var(--pet);background:#fff;color:var(--pet);font:inherit;font-weight:700;text-decoration:none;cursor:pointer}
.car-botones a.ver{background:var(--pet);color:#fff}
.car-botones button:hover{background:var(--cie)}
.car-botones button:disabled{opacity:.4;cursor:default}
.car-ayuda{font-size:.92rem;margin:.5rem 0 0;color:#2d5f69}
.minis{display:flex;gap:.5rem;overflow-x:auto;list-style:none;padding:.3rem .1rem .6rem;margin:.9rem 0 0}
.minis li{flex:0 0 auto}
.minis button{display:block;padding:0;border:3px solid transparent;border-radius:10px;background:none;cursor:pointer;width:118px}
.minis button img{display:block;width:100%;height:auto;border-radius:7px}
.minis button span{display:block;font-size:.8rem;font-weight:700;color:var(--pet)}
.minis button[aria-current="true"]{border-color:var(--ama)}
.escenas{list-style:none;padding:0;margin:0;counter-reset:none}
.escena{display:grid;grid-template-columns:minmax(0,340px) minmax(0,1fr);gap:1rem 1.2rem;border:2px solid var(--borde);border-radius:16px;padding:1rem;margin:0 0 1rem;background:#fff;scroll-margin-top:120px}
.escena img{display:block;width:100%;height:auto;border-radius:10px}
.escena h3{font-size:1.2rem;margin:0 0 .3rem}
.escena p{margin:.3rem 0}
.escena .t{font-size:.9rem}
.escena .narr{line-height:1.55}
.nota{background:#FFF6DF;border-left:6px solid var(--ama);border-radius:10px;padding:.7rem 1rem;margin:1rem 0}
@media (max-width:700px){.escena{grid-template-columns:1fr}}
@media print{.cabecera,.anclas,.herr,.solo-pantalla,.arriba,.saltar{display:none!important}
 body{font-size:11.5pt}.escena{break-inside:avoid;grid-template-columns:7cm minmax(0,1fr);padding:.5rem;border-width:1px;margin:0 0 .5rem}
 .escena .t a{color:inherit;text-decoration:none}.obra-cab{padding:.3rem 0;background:none}}
"""

JS = """
(function(){
  var datos = %s, i = 0, raiz = document.getElementById("carrusel-caja");
  if(!raiz) return;
  var img = raiz.querySelector(".car-foto img"), enl = raiz.querySelector(".car-foto"), cont = raiz.querySelector(".car-cont"),
      tit = raiz.querySelector(".car-info h3"), quien = raiz.querySelector(".car-quien"), ver = raiz.querySelector("a.ver"),
      ant = raiz.querySelector("button.ant"), sig = raiz.querySelector("button.sig"), minis = raiz.querySelectorAll(".minis button"),
      vivo = document.getElementById("car-vivo");
  function mostrar(n, anunciar){
    i = Math.max(0, Math.min(datos.length - 1, n)); var d = datos[i];
    img.src = d.img; img.alt = d.alt; enl.href = d.url; ver.href = d.url;
    cont.textContent = d.cont; tit.textContent = d.tit; quien.textContent = d.quien; ver.textContent = d.ver;
    enl.querySelector(".play").textContent = "▶ " + d.m;
    ant.disabled = i === 0; sig.disabled = i === datos.length - 1;
    minis.forEach(function(b, k){ if(k === i) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
    if(minis[i]) { var li = minis[i].parentNode, ul = li.parentNode; ul.scrollLeft = li.offsetLeft - ul.clientWidth / 2 + li.clientWidth / 2; }
    if(anunciar && vivo) vivo.textContent = d.cont + ": " + d.tit;
  }
  ant.addEventListener("click", function(){ mostrar(i - 1, true); });
  sig.addEventListener("click", function(){ mostrar(i + 1, true); });
  minis.forEach(function(b, k){ b.addEventListener("click", function(){ mostrar(k, true); }); });
  raiz.addEventListener("keydown", function(ev){
    if(ev.target.tagName === "INPUT") return;
    if(ev.key === "ArrowLeft"){ mostrar(i - 1, true); ev.preventDefault(); }
    else if(ev.key === "ArrowRight"){ mostrar(i + 1, true); ev.preventDefault(); }
  });
  datos.forEach(function(d){ var p = new Image(); p.src = d.img; });
  mostrar(0, false);
})();
"""

def pagina(obra, lang, escenas):
    T = TXT[lang]; O = OBRAS[obra]; yt = YT[obra][lang]
    titulo = O["titulo"][lang]; n = len(escenas)
    archivo = f"obra-{obra}-escenas-{lang}.html"; otro = f"obra-{obra}-escenas-{T['otro']}.html"
    obra_url = f"obra-{obra}-{lang}.html"; prod = f"obra-{obra}-produccion-{lang}.html"
    url = lambda s: f"https://youtu.be/{yt}?t={max(0, int(s))}"
    datos = []
    for k, e in enumerate(escenas, 1):
        datos.append(dict(img=O["img"].format(k), alt=f"{e['tit']}. {e['quien']}", url=url(e["t"]), m=mmss(e["t"]),
                          cont=T["de"].format(n=k, t=n), tit=e["tit"], quien=T["quien"] + " " + e["quien"],
                          ver=T["ver_esc"].format(m=mmss(e["t"]))))
    import json
    menu = "\n".join(f'   <a href="{h}"' + (' aria-current="page"' if "teatro" in h else "") + f">{E(t)}</a>" for h, t in T["menu"])
    idioma = (f'<span aria-current="true">{T["este"]}</span><a href="{otro}" lang="{T["otro"]}" hreflang="{T["otro"]}">{T["otro_nombre"]}</a>' if lang == "en"
              else f'<a href="{otro}" lang="{T["otro"]}" hreflang="{T["otro"]}">{T["otro_nombre"]}</a><span aria-current="true">{T["este"]}</span>')
    minis = "\n".join(
        f'    <li><button type="button" aria-label="{E(T["ir"].format(n=k, t=d["tit"]))}"><img src="{d["img"]}" alt="" width="960" height="540" loading="lazy"><span>{k}</span></button></li>'
        for k, d in enumerate(datos, 1))
    lista = []
    for k, (e, d) in enumerate(zip(escenas, datos), 1):
        lista.append(f"""  <li class="escena" id="escena-{k}">
   <a href="{d['url']}" target="_blank" rel="noopener"><img src="{d['img']}" alt="{E(d['alt'])}" width="960" height="540" loading="lazy"><span class="sr">{E(T['sr_yt'])}</span></a>
   <div>
    <h3>{k}. {E(e['tit'])}</h3>
    <p class="t"><a href="{d['url']}" target="_blank" rel="noopener">▶️ {mmss(e['t'])}<span class="sr">{E(T['sr_yt'])}</span></a></p>
    <p><strong>{T['quien']}</strong> {E(e['quien'])}</p>
    <p class="narr"><strong>{T['narr']}</strong> {E(e['narr'])}</p>
   </div>
  </li>""")
    completo = O.get("completo", {}).get(lang, "«" + titulo + "»" if lang == "es" else "“" + titulo + "”")
    d0 = datos[0]
    return f"""<!doctype html>
<!-- {E(completo)} · {T['pie_obra']} · Lumi · CC BY-NC-SA 4.0 · generado con herramientas/gen_escenas_video.py -->
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(T['h1'].format(t=titulo))} · Lumi</title>
<meta name="description" content="{E(T['intro'])}">
<meta name="author" content="José M. Fernández">
<link rel="license" href="https://creativecommons.org/licenses/by-nc-sa/4.0/">
<link rel="alternate" hreflang="{T['otro']}" href="{otro}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="lumi.css?v=17">
<style>{CSS}</style>
</head>
<body>
<a class="saltar" href="#contenido">{T['saltar']}</a>
<header class="cabecera">
 <div class="envoltura">
  <a class="marca" href="{T['home']}"><img src="lumi-logo-horizontal.svg" alt="{T['logo']}" width="560" height="240"></a>
  <nav aria-label="{T['menu_lbl']}" class="menu">
{menu}
  </nav>
  <div class="idioma" role="group" aria-label="{T['idioma_lbl']}">{idioma}</div>
 </div>
</header>

<section class="obra-cab" aria-labelledby="titulo">
 <div class="envoltura">
  <p style="margin:0" class="solo-pantalla"><a href="{obra_url}">{T['volver']}</a></p>
  <h1 id="titulo">{E(T['h1'].format(t=titulo))}</h1>
  <p class="autor">{T['pie_obra']}</p>
  <p style="margin:.3rem 0 0">{E(T['intro'])}</p>
  <div class="herr solo-pantalla"><a class="destacado" href="https://youtu.be/{yt}" target="_blank" rel="noopener">{T['ver_todo']}<span class="sr">{E(T['sr_yt'])}</span></a><button type="button" onclick="window.print()">{T['imprimir']}</button><a href="{prod}">{T['produccion']}</a></div>
 </div>
</section>

<main id="contenido" tabindex="-1"><div class="envoltura">
 <nav aria-label="{T['anclas_lbl']}" class="solo-pantalla"><ul class="anclas">
  <li><a href="#carrusel">{T['a1']}</a></li>
  <li><a href="#escenas">{T['a2']}</a></li>
 </ul></nav>

 <section class="seccion solo-pantalla" id="carrusel" aria-labelledby="t-car">
  <h2 id="t-car">{T['car_h']}</h2>
  <div class="carrusel" id="carrusel-caja" role="region" aria-roledescription="{'carrusel' if lang == 'es' else 'carousel'}" aria-labelledby="t-car">
   <a class="car-foto" href="{d0['url']}" target="_blank" rel="noopener"><img src="{d0['img']}" alt="{E(d0['alt'])}" width="960" height="540"><span class="play" aria-hidden="true">▶ {d0['m']}</span><span class="sr">{E(T['sr_yt'])}</span></a>
   <div class="car-info"><span class="car-cont">{E(d0['cont'])}</span><h3>{E(d0['tit'])}</h3><p class="car-quien">{E(d0['quien'])}</p></div>
   <div class="car-botones">
    <button type="button" class="ant" aria-label="{T['ant_sr']}">{T['ant']}</button>
    <button type="button" class="sig" aria-label="{T['sig_sr']}">{T['sig']}</button>
    <a class="ver" href="{d0['url']}" target="_blank" rel="noopener">{E(d0['ver'])}</a>
   </div>
   <p class="car-ayuda">{T['car_ayuda']}</p>
   <p class="sr" aria-live="polite" id="car-vivo"></p>
   <ul class="minis" aria-label="{T['miniaturas']}">
{minis}
   </ul>
  </div>
  <p class="nota">{E(T['nota'])}</p>
  <p class="arriba"><a href="#contenido">{T['arriba']}</a></p>
 </section>

 <section class="seccion" id="escenas" aria-labelledby="t-esc">
  <h2 id="t-esc">{T['lista_h']}</h2>
  <p>{E(T['lista_intro'])}</p>
  <ol class="escenas">
{chr(10).join(lista)}
  </ol>
  <p class="arriba"><a href="#contenido">{T['arriba']}</a></p>
 </section>
</div></main>
<footer class="pie"><div class="envoltura"><p>{E(completo)} · {T['pie_obra']} · Lumi · <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="license">CC BY-NC-SA 4.0</a></p></div></footer>
<script>{JS % json.dumps(datos, ensure_ascii=False)}</script>
</body>
</html>
"""

def main():
    fen_es, fen_en, ink_en = (leer_srt(p) for p in sys.argv[1:4])
    # ---- Fénix
    for lang, cues, col, corte in (("es", fen_es, 0, FENIX_ES_CORTE), ("en", fen_en, 1, FENIX_EN_CORTE)):
        quitar = ("Comenta FENIX", "Comment Phoenix", "The night was dark", "Together we lift", "With faith and courage",
                  "Always alert and constantly", "Because when we stand", "overcome.", "Lumi, small lights", "Lumi · Pequeñas",
                  "The complete script", "the families is on Lumi", "El guion completo", "vestuario, la escenografía y la carta", "Así suena", "This is how.")
        esc = []
        for k, f in enumerate(FENIX):
            ini = f[col]; fin = FENIX[k + 1][col] if k + 1 < len(FENIX) else 10_000
            t = narracion(cues, ini, fin, quitar)
            if lang == "en": t = corregir_en(t)
            t = t.replace("! ».", "!»").replace("!».", "!»").replace("! »", "!»")
            esc.append(dict(t=ajustar(ini, corte) - 1, tit=f[2 if lang == "es" else 3], quien=f[4 if lang == "es" else 5], narr=t))
        open(os.path.join(RAIZ, f"obra-fenix-lago-escenas-{lang}.html"), "w", encoding="utf-8").write(pagina("fenix-lago", lang, esc))
    # ---- Inoka
    quitar_en = ("The complete script", "the families are on Lumi", "Lumi, small lights", "The encouragement continues")
    for lang in ("es", "en"):
        esc = []
        for k, f in enumerate(INOKA):
            if lang == "es":
                esc.append(dict(t=f[0] - 1, tit=f[2], quien=f[4], narr=f[6]))
            else:
                fin = INOKA[k + 1][1] if k + 1 < len(INOKA) else 10_000
                t = corregir_en(narracion(ink_en, f[1], fin, quitar_en))
                esc.append(dict(t=f[1] - 1, tit=f[3], quien=f[5], narr=t))
        open(os.path.join(RAIZ, f"obra-inoka-escenas-{lang}.html"), "w", encoding="utf-8").write(pagina("inoka", lang, esc))
    print("ok")

if __name__ == "__main__":
    main()
