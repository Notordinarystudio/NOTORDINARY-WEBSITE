#!/usr/bin/env python3
"""Genera il sito statico di Not Ordinary Studio in dist/.
Uso: python3 build.py
I componenti (testata, piede, modulo, scheda servizio/progetto/persona, segnaposto) sono funzioni
riutilizzabili: ognuna corrisponde a un blocco o template part del tema WordPress (vedi CONSEGNA.md)."""
import json, os, re, shutil, html
from content import STUDIO as S, SERVIZI, PERSONE, PROGETTI, REEL, OPZIONI_MODULO, B

QUI = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(QUI, "dist")
SV = {s["slug"]: s for s in SERVIZI}
PR = {p["slug"]: p for p in PROGETTI if p["slug"]}

SCRIBBLE = ('<svg viewBox="0 0 200 80" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" '
            'd="M18,44 C14,18 70,6 118,8 C164,10 192,24 188,44 C184,66 128,76 86,74 C40,72 10,62 14,40 '
            'C18,20 80,10 130,13 C160,15 184,26 182,40"/></svg>')

def cerchi(t):
    return re.sub(r'<span class="cerchio">(.*?)</span>', lambda m: '<span class="cerchio">%s%s</span>' % (m.group(1), SCRIBBLE), t)

def e(t):
    return html.escape(t, quote=True)

def url_servizio(slug): return "servizi-%s.html" % slug
def url_progetto(slug): return "progetti-%s.html" % slug
def img(nome, alt, cls="", lazy=True, w=None, h=None):
    dim = (' width="%s" height="%s"' % (w, h)) if w else ""
    return '<img src="assets/img/%s" alt="%s"%s%s%s decoding="async">' % (
        nome, e(alt), ' class="%s"' % cls if cls else "", ' loading="lazy"' if lazy else "", dim)

def slot(titolo, cosa):
    """Segnaposto dichiarato per un materiale che lo studio deve fornire."""
    return '<div class="slot" role="img" aria-label="Materiale da fornire: %s"><strong>%s</strong><span>%s</span></div>' % (e(titolo), titolo, cosa)

# ---------- Componenti di pagina ----------
NAV = [("servizi.html", "Servizi"), ("progetti.html", "Progetti"), ("studio.html", "Studio"), ("contatti.html", "Contatti")]

def testata(corrente):
    voci = "".join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == corrente else "", n) for u, n in NAV)
    return f'''<a class="salta" href="#contenuto">Vai al contenuto</a>
<header class="testata"><div class="wrap testata__in">
  <a class="marchio" href="index.html" aria-label="Not Ordinary Studio, home">{img("logo-nos-black.webp", "", lazy=False, w=44, h=44)}<span>Not Ordinary Studio<small>Comunicazione e marketing · Mirandola</small></span></a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav class="nav" id="nav" aria-label="Principale">{voci}<a class="btn btn--primario" href="contatti.html">Parlaci del tuo progetto</a></nav>
</div></header>'''

def piede():
    servizi = "".join('<li><a href="%s">%s</a></li>' % (url_servizio(s["slug"]), s["nome"]) for s in SERVIZI)
    return f'''<footer class="pie"><div class="wrap">
  <div class="pie__griglia">
    <div>{img("logo-nos-white.webp", "Not Ordinary Studio", "pie__logo", w=120, h=120)}
      <p class="mano">In ogni famiglia c'è una pecora nera</p>
      <p class="tenue" style="margin-top:10px;max-width:24em">Studio di comunicazione e marketing a {S["citta"]}. Lavoriamo con aziende di Modena e provincia, e fuori zona.</p></div>
    <div><h2>Servizi</h2><ul>{servizi}</ul></div>
    <div><h2>Studio</h2><ul><li><a href="progetti.html">Progetti</a></li><li><a href="studio.html">Studio e team</a></li><li><a href="contatti.html">Contatti</a></li>
      <li><a href="{S["instagram"]}" rel="noopener">Instagram</a></li><li><a href="{S["facebook"]}" rel="noopener">Facebook</a></li><li><a href="{S["youtube"]}" rel="noopener">YouTube</a></li></ul></div>
    <div><h2>Contatti</h2><ul>
      <li><a href="tel:{S["telefono_link"]}" data-posizione="piede">{S["telefono_mostrato"]}</a></li>
      <li><a href="mailto:{S["email"]}">{S["email"]}</a></li>
      <li>{S["orari"]}</li>
      <li>{S["citta"]} {B("indirizzo della sede")}</li></ul></div>
  </div>
  <div class="pie__legale"><p>{S["ragione_sociale"]} · P.IVA {S["piva"]} · REA {S["rea"]} · Capitale sociale {S["capitale"]}</p>
    <p><a href="{S["privacy"]}" rel="noopener">Privacy Policy</a> · <a href="{S["cookie"]}" rel="noopener">Cookie Policy</a></p></div>
</div></footer>
<div class="nota-anteprima"><span>Anteprima · in rosa i dati da confermare</span><button type="button" data-note-bozza>Nascondi note</button></div>'''

def modulo(provenienza, preselezione=None, pid="m", titolo_legend="Parlaci del tuo progetto"):
    """Modulo di contatto riutilizzabile. `provenienza` viene inviata con la richiesta."""
    opz = '<option value="">Scegli…</option>' + "".join(
        '<option%s>%s</option>' % (" selected" if o == preselezione else "", o) for o in OPZIONI_MODULO)
    def campo(nome, etichetta, tipo="text", req=True, auto="", extra=""):
        fac = "" if req else ' <span class="facolt">(facoltativo)</span>'
        r = ' required aria-describedby="%s-%s-err"' % (pid, nome) if req else ""
        err = '<span class="errore" id="%s-%s-err" data-errore="%s" aria-live="polite"></span>' % (pid, nome, nome) if req else ""
        return f'<div class="campo"><label for="{pid}-{nome}">{etichetta}{fac}</label><input id="{pid}-{nome}" name="{nome}" type="{tipo}" autocomplete="{auto}"{r}{extra}>{err}</div>'
    return f'''<form class="modulo" data-modulo="{pid}" novalidate aria-label="{e(titolo_legend)}">
  <div class="modulo__riga">{campo("nome", "Nome e cognome", auto="name")}{campo("azienda", "Azienda", auto="organization")}</div>
  <div class="modulo__riga">{campo("email", "Email", "email", auto="email")}{campo("telefono", "Telefono", "tel", req=False, auto="tel")}</div>
  <div class="campo"><label for="{pid}-servizio">Servizio di interesse</label>
    <select id="{pid}-servizio" name="servizio" required aria-describedby="{pid}-servizio-err">{opz}</select>
    <span class="errore" id="{pid}-servizio-err" data-errore="servizio" aria-live="polite"></span></div>
  <div class="campo"><label for="{pid}-messaggio">Il tuo progetto</label>
    <textarea id="{pid}-messaggio" name="messaggio" required aria-describedby="{pid}-messaggio-err" placeholder="Cosa fa la tua azienda, di cosa hai bisogno, entro quando."></textarea>
    <span class="errore" id="{pid}-messaggio-err" data-errore="messaggio" aria-live="polite"></span></div>
  <div class="trappola" aria-hidden="true"><label for="{pid}-sito">Lascia vuoto questo campo</label><input id="{pid}-sito" name="sito_web" type="text" tabindex="-1" autocomplete="off"></div>
  <input type="hidden" name="pagina_provenienza" value="{e(provenienza)}">
  <div><label class="consenso" for="{pid}-privacy"><input id="{pid}-privacy" name="privacy" type="checkbox" value="si" required aria-describedby="{pid}-privacy-err">
    <span>Ho letto l'<a class="link" href="{S["privacy"]}" rel="noopener">informativa privacy</a> e acconsento al trattamento dei dati per ricevere una risposta alla mia richiesta.</span></label>
    <span class="errore" id="{pid}-privacy-err" data-errore="privacy" aria-live="polite"></span></div>
  <div class="azioni"><button class="btn btn--primario" type="submit">Invia la richiesta</button><span class="tenue" style="font-size:.9rem">Ti risponde una persona del team.</span></div>
  <div data-stato tabindex="-1" role="status" hidden></div>
</form>'''

def telefono_blocco(posizione):
    return f'''<div class="contatto-diretto">
  <p class="occhiello">Preferisci parlarne a voce?</p>
  <a class="grande" href="tel:{S["telefono_link"]}" data-posizione="{posizione}">{S["telefono_mostrato"]}</a>
  <p>{S["orari"]}. Anche su WhatsApp.</p>
  <p><a class="link" href="mailto:{S["email"]}">{S["email"]}</a></p>
  <p class="dida">{B("numero di telefono: sul sito attuale ne compaiono tre diversi")}</p>
</div>'''

def invito(titolo, testo, fascia="fascia--fucsia"):
    return f'''<section class="fascia {fascia}"><div class="wrap invito">
  <h2 class="t-l">{cerchi(titolo)}</h2><p class="sommario">{testo}</p>
  <div class="azioni"><a class="btn btn--primario" href="contatti.html">Parlaci del tuo progetto</a><a class="btn" href="tel:{S["telefono_link"]}" data-posizione="invito">Chiama {S["telefono_mostrato"]}</a></div>
</div></section>'''

def riga_servizio(s):
    return f'''<li><a class="servizio-riga" href="{url_servizio(s["slug"])}">{img(s["img"], "", w=92, h=92)}<h3 class="t-m">{s["nome"]}</h3><p>{s["breve"]}</p><span class="vai freccia">Scopri </span></a></li>'''

def scheda_progetto(p):
    media = img(p["img"], p.get("img_alt", "")) if p["img"] else slot("Immagine di copertina", "Foto o frame del progetto, orizzontale, almeno 1600 px")
    tags = '<span class="tag tag--pieno">%s</span>' % p["tipo"] + "".join('<span class="tag">%s</span>' % SV[x]["nome"] for x in p["servizi"])
    corpo = f'''<div class="progetto__img">{media}</div><div class="progetto__meta">{tags}</div>
  <h3 class="t-m">{p["titolo"]}</h3><p>{p["breve"]}</p>'''
    ds = " ".join(p["servizi"])
    if p["slug"] and p["pubblicabile"]:
        return f'<a class="progetto" href="{url_progetto(p["slug"])}" data-servizi="{ds}">{corpo}<span class="link freccia">Leggi il caso </span></a>'
    return f'<div class="progetto" data-servizi="{ds}">{corpo}</div>'

def scheda_persona(p, mini=False):
    return f'''<li class="persona"><div class="persona__foto">{img(p["foto"], "Ritratto di " + p["nome"], w=240, h=240)}</div>
  <h3 class="t-s">{p["nome"]}</h3><p><strong>{p["ruolo"]}</strong></p><p>{p["contributo"]}</p></li>'''

def galleria_reel(elementi=REEL):
    return '<div class="scorri" tabindex="0" role="group" aria-label="Frame dallo showreel, scorri in orizzontale">' + "".join(
        f'<figure>{img(f, alt)}<figcaption>{tipo} · frame dallo showreel</figcaption></figure>' for f, tipo, alt in elementi) + "</div>"

# ---------- Guscio ----------
def pagina(file, titolo, descrizione, corpo, jsonld=None, og_img="team-gruppo.webp"):
    canon = S["dominio"] + "/" + ("" if file == "index.html" else file)
    ld = ('<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False)) if jsonld else ""
    testa = f'''<meta name="claude:viewport-fit-sides" content="cover">
<title>{e(titolo)}</title>
<meta name="description" content="{e(descrizione)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:locale" content="it_IT"><meta property="og:site_name" content="Not Ordinary Studio">
<meta property="og:title" content="{e(titolo)}"><meta property="og:description" content="{e(descrizione)}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{S["dominio"]}/assets/img/{og_img}">
<link rel="icon" href="assets/img/favicon-48.png"><link rel="apple-touch-icon" href="assets/img/favicon-180.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@125,900&family=Space+Grotesk:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="assets/css/site.css">{ld}'''
    interno = f'''{testata(file)}
<main id="contenuto" data-pagina="{file}">
{corpo}
</main>
{piede()}
<script>window.NOS={{formEndpoint:"",email:"{S["email"]}"}};</script>
<script src="assets/js/site.js" defer></script>'''
    completo = f'''<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{testa}
</head>
<body>
{interno}
</body>
</html>
'''
    with open(os.path.join(DIST, file), "w", encoding="utf8") as f:
        f.write(completo)
    if file == "index.html":  # versione senza guscio per l'anteprima pubblicata come Artifact
        os.makedirs(os.path.join(QUI, "anteprima"), exist_ok=True)
        with open(os.path.join(QUI, "anteprima", "index.html"), "w", encoding="utf8") as f:
            f.write(testa.replace("<title>%s</title>" % e(titolo), "<title>Not Ordinary Studio</title>") + "\n" + interno)

ORG = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Not Ordinary Studio", "legalName": S["ragione_sociale"],
       "url": S["dominio"], "email": S["email"], "telephone": S["telefono_link"], "vatID": S["piva"],
       "areaServed": ["Mirandola", "Modena", "Provincia di Modena"], "sameAs": [S["instagram"], S["facebook"], S["youtube"]]}

def briciole(*voci):
    return '<nav class="briciole" aria-label="Percorso">' + " / ".join(
        ('<a href="%s">%s</a>' % (u, n)) if u else '<span aria-current="page">%s</span>' % n for u, n in voci) + "</nav>"

# ---------- Home ----------
def home():
    striscia = "".join(f'<figure>{img(f, alt, lazy=False)}<span class="etichetta">{tipo}</span></figure>' for f, tipo, alt in REEL[:4])
    persone = "".join(f'<li class="persona"><div class="persona__foto">{img(p["foto"], "Ritratto di " + p["nome"], w=240, h=240)}</div><h3 class="t-s">{p["nome"]}</h3></li>' for p in PERSONE)
    progetti = "".join(scheda_progetto(p) for p in PROGETTI[:2])
    corpo = f'''<section class="apertura"><div class="wrap">
  <div class="apertura__testo">
    <p class="mano">In ogni famiglia c'è una pecora nera</p>
    <h1 class="t-xl">{cerchi('Strategia, contenuti e campagne per aziende che vogliono farsi <span class="cerchio">notare</span>.')}</h1>
    <p class="sommario">Da Mirandola seguiamo la comunicazione delle aziende: dallo shooting alla gestione dei social, dal nuovo sito alle campagne pubblicitarie. Per un progetto solo, o per tutto l'anno.</p>
    <div class="azioni"><a class="btn btn--primario" href="contatti.html">Parlaci del tuo progetto</a><a class="btn freccia" href="progetti.html">Guarda i progetti </a></div>
  </div>
  <div class="reel" data-reel>
    <video muted loop playsinline preload="metadata" poster="assets/img/reel-02.webp" aria-label="Showreel di Not Ordinary Studio: riprese food, moda, allestimenti e prodotto"><source src="assets/video/showreel.mp4" type="video/mp4"></video>
    <div class="reel__barra"><p>Dal nostro showreel: riprese e montaggi realizzati per i clienti dello studio.</p><button class="reel__btn" type="button">Riproduci il reel</button></div>
  </div>
  <div class="striscia">{striscia}</div>
</div></section>

<section class="fascia" aria-labelledby="h-cosa"><div class="wrap">
  <div class="intest"><p class="occhiello">Cosa possiamo fare per la tua azienda</p><h2 class="t-l" id="h-cosa">Puoi affidarci un lavoro preciso, oppure la comunicazione di tutto l'anno.</h2></div>
  <div class="tre">
    <div class="porta"><h3 class="t-m">Un progetto</h3><p>Hai un'esigenza con un inizio e una fine. La realizziamo e te la consegniamo.</p>
      <ul><li>Il lancio di un nuovo sito</li><li>Uno shooting foto o video</li><li>Una campagna pubblicitaria</li><li>Un'identità visiva o un rebranding</li></ul></div>
    <div class="porta"><h3 class="t-m">Tutto l'anno</h3><p>Ti serve continuità. Lavoriamo con te mese dopo mese, con un piano e incontri regolari.</p>
      <ul><li>La gestione di Instagram e Facebook</li><li>Campagne Meta e Google sempre attive</li><li>Blog, newsletter e aggiornamenti del sito</li><li>Foto e video programmati nel piano</li></ul></div>
    <div class="porta"><h3 class="t-m">Non sai da dove partire?</h3><p>Succede spesso. Ci racconti l'azienda e cosa vorresti ottenere, e ti diciamo noi quale primo passo ha senso.</p>
      <div class="azioni"><a class="btn" href="contatti.html">Vorrei capire da dove partire</a></div></div>
  </div>
</div></section>

<section class="fascia fascia--nera" aria-labelledby="h-progetti"><div class="wrap">
  <div class="intest"><p class="occhiello">Progetti</p><h2 class="t-l" id="h-progetti">{cerchi('Il lavoro, prima delle <span class="cerchio">parole</span>.')}</h2>
    <p class="sommario">Food, moda, allestimenti, ospitalità. Qui sotto alcuni frame dalle nostre produzioni e i primi due casi raccontati per intero.</p></div>
  {galleria_reel()}
  <div class="progetti-griglia" style="margin-top:clamp(28px,4vw,52px)">{progetti}</div>
  <div class="azioni" style="margin-top:32px"><a class="btn freccia" href="progetti.html">Guarda i progetti </a></div>
</div></section>

<section class="fascia" aria-labelledby="h-servizi"><div class="wrap">
  <div class="intest"><p class="occhiello">Servizi</p><h2 class="t-l" id="h-servizi">Otto servizi. Funzionano da soli, e meglio insieme.</h2>
    <p class="sommario">Ogni servizio ha la sua pagina: cosa facciamo, come si lavora insieme, cosa ti consegniamo.</p></div>
  <ul class="servizi-lista">{"".join(riga_servizio(s) for s in SERVIZI)}</ul>
  <div class="azioni" style="margin-top:32px"><a class="btn freccia" href="servizi.html">Come scegliere il servizio giusto </a></div>
</div></section>

<section class="fascia fascia--rosa" aria-labelledby="h-studio"><div class="wrap">
  <div class="due">
    <div class="intest" style="margin:0"><p class="occhiello">Studio e team</p><h2 class="t-l" id="h-studio">Parli con le persone che lavorano al tuo progetto.</h2>
      <div class="testo"><p>Siamo uno studio di comunicazione e marketing. Strategia, design, foto, video, social, campagne e siti vengono seguiti dallo stesso gruppo, che lavora insieme ogni giorno.</p>
      <p>Chi ti segue sa cosa stanno facendo gli altri, e tu hai sempre qualcuno a cui chiedere.</p></div>
      <div class="azioni"><a class="btn freccia" href="studio.html">Conosci il team </a></div></div>
    <div class="foto-larga">{img("team-gruppo.webp", "Il team di Not Ordinary Studio in studio, su fondo rosa, con le t-shirt del manifesto", w=1665, h=945)}</div>
  </div>
  <ul class="persone persone--mini" style="margin-top:28px">{persone}</ul>
</div></section>

<section class="fascia fascia--nera" aria-labelledby="h-contatto"><div class="wrap">
  <div class="due">
    <div class="intest" style="margin:0"><p class="mano" style="color:var(--fucsia)">Beeeeh? Come possiamo aiutarti?</p><h2 class="t-l" id="h-contatto">Parlaci del tuo progetto.</h2>
      <p class="sommario">Bastano due righe: chi sei, cosa ti serve, entro quando. Se l'esigenza non è ancora chiara, scegli «Vorrei capire da dove partire».</p>
      {telefono_blocco("home")}</div>
    {modulo("Home", pid="home")}
  </div>
</div></section>'''
    pagina("index.html", "Not Ordinary Studio · Comunicazione e marketing a Mirandola, Modena",
           "Studio di comunicazione e marketing a Mirandola (Modena). Strategia, branding, social media, foto e video, campagne Meta e Google, siti web ed e-commerce.", corpo, ORG)

# ---------- Servizi ----------
def servizi_indice():
    orienta = [
        ("Non so cosa stia funzionando e cosa no", "strategia-consulenza"),
        ("La mia immagine non è coerente, o è da rifare", "branding-grafica"),
        ("Voglio profili social seguiti con costanza", "social-media-management"),
        ("Mi servono foto o video dell'azienda, dei prodotti, di un evento", "foto-video"),
        ("Voglio più richieste o più vendite, in tempi misurabili", "meta-google-ads"),
        ("Devo fare o rifare il sito, o aprire uno shop online", "siti-web-ecommerce"),
        ("Voglio farmi trovare su Google e scrivere ai miei contatti", "seo-contenuti-email"),
               ("Voglio un podcast aziendale fatto bene", "podcast"),
    ]
    righe = "".join(f'<li><h3 class="t-s">«{q}»</h3><p><a class="link freccia" href="{url_servizio(s)}">Parti da {SV[s]["nome"]} </a></p></li>' for q, s in orienta)
    combo = [
        ("Apri un'attività o lanci un marchio", ["branding-grafica", "siti-web-ecommerce", "foto-video", "social-media-management"],
         "L'identità viene prima. Poi diventa sito, foto e video, e contenuti per i social. All'inaugurazione tutto parla la stessa lingua."),
        ("Vuoi più richieste dal sito", ["meta-google-ads", "siti-web-ecommerce", "foto-video"],
         "La campagna porta le persone, la landing page spiega l'offerta, foto e video la rendono credibile. Misuriamo ogni passaggio."),
        ("Vuoi una presenza costante tutto l'anno", ["strategia-consulenza", "social-media-management", "seo-contenuti-email"],
         "Un piano all'inizio, poi social, blog e newsletter che seguono lo stesso calendario e gli stessi temi."),
    ]
    combo_h = "".join(f'<div class="porta"><h3 class="t-m">{t}</h3><p>{d}</p><div class="progetto__meta">' + "".join(
        f'<a class="tag" href="{url_servizio(x)}" style="text-decoration:none">{SV[x]["nome"]}</a>' for x in ss) + "</div></div>" for t, ss, d in combo)
    corpo = f'''<section class="capo"><div class="wrap"><div class="intest" style="margin:0">{briciole(("index.html", "Home"), (None, "Servizi"))}
  <h1 class="t-xl">{cerchi('Da quale esigenza <span class="cerchio">parti</span>?')}</h1>
  <p class="sommario">Seguiamo la comunicazione delle aziende dalla strategia alla produzione, fino alla gestione continuativa. Qui trovi gli otto servizi e un modo rapido per capire quale risponde alla tua esigenza.</p></div></div></section>
<section class="fascia fascia--carta fascia--stretta" aria-labelledby="h-orienta"><div class="wrap">
  <div class="intest"><h2 class="t-l" id="h-orienta">Se ti riconosci in una di queste frasi</h2></div>
  <ul class="elenco-attivita">{righe}<li><h3 class="t-s">«Non mi ritrovo in nessuna»</h3><p><a class="link freccia" href="contatti.html">Scrivici: capiamo insieme da dove partire </a></p></li></ul>
</div></section>
<section class="fascia" aria-labelledby="h-tutti"><div class="wrap">
  <div class="intest"><h2 class="t-l" id="h-tutti">I servizi</h2></div>
  <ul class="servizi-lista">{"".join(riga_servizio(s) for s in SERVIZI)}</ul>
</div></section>
<section class="fascia fascia--nera" aria-labelledby="h-insieme"><div class="wrap">
  <div class="intest"><p class="occhiello">Come lavorano insieme</p><h2 class="t-l" id="h-insieme">Quasi nessun progetto usa un servizio solo.</h2>
    <p class="sommario">Tre situazioni frequenti, e i servizi che mettiamo in fila per risolverle. Avere un unico studio significa non dover coordinare fornitori diversi.</p></div>
  <div class="tre">{combo_h}</div>
</div></section>
{invito('Non devi scegliere <span class="cerchio">da solo</span>.', "Raccontaci l'azienda e l'obiettivo. Ti proponiamo noi i servizi che servono, e quelli di cui puoi fare a meno.")}'''
    pagina("servizi.html", "Servizi di comunicazione e marketing · Not Ordinary Studio",
           "Strategia, branding, social media management, foto e video, Meta Ads e Google Ads, siti web ed e-commerce, SEO ed email marketing per aziende a Modena e provincia.", corpo)

def servizio(s):
    file = url_servizio(s["slug"])
    att = "".join(f'<li><h3 class="t-s">{t}</h3><p>{d}</p></li>' for t, d in s["attivita"])
    passi = "".join(f'<li><h3 class="t-s">{t}</h3><p>{d}</p></li>' for t, d in s["passi"])
    cons = "".join(f"<li>{c}</li>" for c in s["consegne"])
    segn = "".join(f"<li>{c}</li>" for c in s["segnali"])
    extra = "".join(f'<div class="riquadro"><h3 class="t-s">{t}</h3><p>{d}</p></div>' for t, d in s["extra"])
    if s["progetti"]:
        prog = '<div class="progetti-griglia">' + "".join(scheda_progetto(PR[x]) for x in s["progetti"]) + "</div>"
    else:
        prog = f'''<div class="riquadro riquadro--nota"><p>{B("progetto pertinente a questo servizio: cliente, materiali pubblicabili e autorizzazione")}</p>
  <p>Nel frattempo puoi vedere <a class="link" href="progetti.html">tutti i progetti</a>.</p></div>'''
    gall = galleria_reel() if s.get("galleria") else ""
    cert = ""
    if s.get("certificazioni"):
        cert = f'''<section class="fascia fascia--carta fascia--stretta"><div class="wrap due">
  <div class="testo"><h2 class="t-m">Certificazioni Google</h2><p>Lo studio ha le certificazioni Google Ads Search e Google Analytics. Puoi verificarle sul sito di Google Skillshop.</p></div>
  <div class="certificazioni"><a href="https://skillshop.credential.net/b92335b0-7291-442c-97fb-e33cb314883f#acc.1diN2PVq" rel="noopener">{img("cert-google-ads.webp", "Certificazione Google Ads Search", w=84, h=84)}</a>
  <a href="https://skillshop.credential.net/0e6bffcb-871a-4223-b3bc-b63b810e1e1d#acc.vBwunUrS" rel="noopener">{img("cert-google-analytics.webp", "Certificazione Google Analytics", w=84, h=84)}</a></div></div></section>'''
    collegati = "".join(riga_servizio(SV[x]) for x in s["collegati"])
    in_pagina = s.get("modulo_in_pagina")
    if in_pagina:
        chiusura = f'''<section class="fascia fascia--nera" id="contatto" aria-labelledby="h-contatto"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="mano" style="color:var(--fucsia)">Come partire</p><h2 class="t-l" id="h-contatto">Parlaci dei tuoi social.</h2>
    <p class="sommario">{s["invito"]}</p>{telefono_blocco("servizio-" + s["slug"])}</div>
  {modulo("Servizio: " + s["nome"], s["nome"], pid="srv")}
</div></section>'''
        azione_capo = '<a class="btn btn--primario" href="#contatto">Parlaci del tuo progetto</a>'
    else:
        chiusura = f'''<section class="fascia fascia--fucsia" id="contatto" aria-labelledby="h-contatto"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">Come partire</p><h2 class="t-l" id="h-contatto">Parliamo di {s["nome"].lower() if not s["nome"].startswith(("Meta", "SEO")) else s["nome"]}.</h2>
    <p class="sommario">{s["invito"]}</p>
    <p><a class="grande" style="font-family:var(--f-titoli);font-stretch:125%;font-weight:900;font-size:1.4rem" href="tel:{S["telefono_link"]}" data-posizione="servizio-{s["slug"]}">{S["telefono_mostrato"]}</a></p></div>
  {modulo("Servizio: " + s["nome"], s["nome"], pid="srv")}
</div></section>'''
        azione_capo = '<a class="btn btn--primario" href="#contatto">Parlaci del tuo progetto</a>'
    corpo = f'''<section class="capo"><div class="wrap capo__griglia">
  <div>{briciole(("index.html", "Home"), ("servizi.html", "Servizi"), (None, s["nome"]))}
    <p class="occhiello">{s["nome"]}</p><h1 class="t-xl">{cerchi(s["titolo"])}</h1><p class="sommario">{s["sommario"]}</p>
    <div class="azioni">{azione_capo}<a class="btn freccia" href="#progetti">Guarda un progetto </a></div></div>
  <div class="capo__img{" capo__img--largo" if s.get("img_largo") else ""}">{img(s["img"], s["img_alt"], lazy=False)}</div>
</div></section>
<nav class="indice" aria-label="In questa pagina"><div class="wrap"><ul>
  <li><a href="#esigenza">L'esigenza</a></li><li><a href="#attivita">Cosa facciamo</a></li><li><a href="#come">Come si lavora</a></li><li><a href="#consegne">Cosa consegniamo</a></li><li><a href="#progetti">Progetti</a></li><li><a class="in-evidenza" href="#contatto">Come partire</a></li></ul></div></nav>
<section class="fascia" id="esigenza" aria-labelledby="h-esigenza"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">L'esigenza tipica</p><h2 class="t-l" id="h-esigenza">{s["esigenza_titolo"]}</h2></div>
  <div class="testo">{"".join("<p>%s</p>" % p for p in s["esigenza"])}
    <div class="porta"><h3 class="t-s">Questo servizio fa per te se</h3><ul>{segn}</ul></div></div>
</div></section>
<section class="fascia fascia--nera" id="attivita" aria-labelledby="h-attivita"><div class="wrap">
  <div class="intest"><p class="occhiello">Le attività</p><h2 class="t-l" id="h-attivita">Cosa facciamo</h2></div>
  <ul class="elenco-attivita">{att}</ul>{('<div style="margin-top:40px">' + gall + '</div>') if gall else ""}
</div></section>
<section class="fascia" id="come" aria-labelledby="h-come"><div class="wrap">
  <div class="intest"><p class="occhiello">Come si lavora insieme</p><h2 class="t-l" id="h-come">Dal primo incontro in poi</h2></div>
  <ol class="passi">{passi}</ol>
</div></section>
<section class="fascia fascia--rosa" id="consegne" aria-labelledby="h-consegne"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">Cosa viene consegnato</p><h2 class="t-l" id="h-consegne">Alla fine, in mano hai questo</h2>
    <div class="riquadro riquadro--nota"><h3 class="t-s">Cosa dipende dal perimetro concordato</h3><p>{s["perimetro"]}</p></div></div>
  <ul class="consegne" style="grid-template-columns:minmax(0,1fr);font-size:1.1rem;font-weight:500">{cons}</ul>
</div></section>
<section class="fascia fascia--carta" aria-labelledby="h-extra"><div class="wrap">
  <div class="intest"><h2 class="t-l" id="h-extra">{s["extra_titolo"]}</h2></div>
  <div class="confronto">{extra}</div>
</div></section>
{cert}
<section class="fascia" id="progetti" aria-labelledby="h-prog"><div class="wrap">
  <div class="intest"><p class="occhiello">Progetti pertinenti</p><h2 class="t-l" id="h-prog">Un lavoro in cui l'abbiamo fatto</h2></div>
  {prog}
</div></section>
{chiusura}
<section class="fascia" aria-labelledby="h-coll"><div class="wrap">
  <div class="intest"><p class="occhiello">Lavora bene insieme a</p><h2 class="t-m" id="h-coll">Servizi collegati</h2></div>
  <ul class="servizi-lista">{collegati}</ul>
</div></section>'''
    ld = {"@context": "https://schema.org", "@type": "Service", "name": s["nome"], "description": s["meta"],
          "provider": {"@type": "ProfessionalService", "name": "Not Ordinary Studio", "url": S["dominio"]}, "areaServed": "Provincia di Modena"}
    pagina(file, "%s · Not Ordinary Studio" % s["nome"], s["meta"], corpo, ld, og_img=s["img"])

# ---------- Progetti ----------
def progetti_indice():
    usati = []
    for p in PROGETTI:
        for x in p["servizi"]:
            if x not in usati: usati.append(x)
    filtri = '<button type="button" data-filtro="tutti" aria-pressed="true">Tutti</button>' + "".join(
        f'<button type="button" data-filtro="{x}" aria-pressed="false">{SV[x]["nome"]}</button>' for x in usati)
    corpo = f'''<section class="capo"><div class="wrap"><div class="intest" style="margin:0">{briciole(("index.html", "Home"), (None, "Progetti"))}
  <h1 class="t-xl">{cerchi('Lavori veri, raccontati per <span class="cerchio">intero</span>.')}</h1>
  <p class="sommario">Per ogni progetto diciamo da quale esigenza siamo partiti, cosa abbiamo fatto noi e cosa abbiamo consegnato. Pubblichiamo numeri solo quando sono verificati e autorizzati dal cliente.</p></div></div></section>
<section class="fascia fascia--stretta" aria-labelledby="h-casi"><div class="wrap">
  <h2 class="vh" id="h-casi">Casi studio</h2>
  <div class="filtri" data-filtri role="group" aria-label="Filtra per servizio">{filtri}</div>
  <div class="progetti-griglia">{"".join(scheda_progetto(p) for p in PROGETTI)}</div>
</div></section>
<section class="fascia fascia--nera" aria-labelledby="h-reel"><div class="wrap">
  <div class="intest"><p class="occhiello">Dallo showreel</p><h2 class="t-l" id="h-reel">Produzioni foto e video</h2>
    <p class="sommario">Frame da riprese realizzate dallo studio. {B("cliente e anno di ogni ripresa, per collegarla a una scheda progetto")}</p></div>
  {galleria_reel()}
</div></section>
{invito('Hai un progetto <span class="cerchio">simile</span>?', "Raccontacelo. Ti diciamo come lo affronteremmo e chi di noi lo seguirebbe.")}'''
    pagina("progetti.html", "Progetti e casi studio · Not Ordinary Studio",
           "I progetti di Not Ordinary Studio: branding, siti web, social media, foto e video per aziende di Modena e provincia e fuori zona.", corpo)

def caso(p, corpo_caso, descrizione):
    servizi = "".join(riga_servizio(SV[x]) for x in p["servizi"])
    media = img(p["img"], p.get("img_alt", ""), lazy=False) if p["img"] else slot("Immagine di apertura", "Foto principale del progetto, orizzontale, almeno 2000 px")
    corpo = f'''<section class="capo"><div class="wrap">
  <div class="intest">{briciole(("index.html", "Home"), ("progetti.html", "Progetti"), (None, p["titolo"]))}
    <p class="occhiello">{p["tipo"]}</p><h1 class="t-xl">{p["titolo"]}</h1><p class="sommario">{p["sotto"]}.</p></div>
  <div class="foto-larga" style="aspect-ratio:16/9">{media.replace("<img ", '<img style="height:100%;object-fit:cover" ')}</div>
</div></section>
{corpo_caso}
<section class="fascia" aria-labelledby="h-serv"><div class="wrap">
  <div class="intest"><p class="occhiello">Servizi collegati</p><h2 class="t-m" id="h-serv">Cosa abbiamo messo in campo</h2></div>
  <ul class="servizi-lista">{servizi}</ul>
</div></section>
{invito('Hai un progetto <span class="cerchio">simile</span>?', "Raccontaci da dove parti. Ti diciamo come lo affronteremmo e quali di questi servizi ti servono davvero.")}'''
    pagina(url_progetto(p["slug"]), "%s · Caso studio · Not Ordinary Studio" % p["titolo"], descrizione, corpo, og_img=p["img"] or "team-gruppo.webp")

def caso_nos():
    quadri = [("quadro-monna.webp", "Distruggere la Gioconda", "Consulenza"), ("quadro-orecchino.webp", "L'orecchino sbagliato", "Graphic design"),
              ("quadro-urlo.webp", "Senti chi parla", "Social media management"), ("quadro-creazione.webp", "Ci vuole tatto", "Creazione contenuti"),
              ("quadro-venere.webp", "Nudi al digitale", "Progettazione sito web"), ("quadro-cena.webp", "A tavola", "Piano di comunicazione")]
    gal = '<div class="scorri" tabindex="0" role="group" aria-label="La galleria dei quadri, scorri in orizzontale">' + "".join(
        f'<figure>{img(f, t + ", quadro famoso reinterpretato con una pecora nera")}<figcaption><strong>{t}</strong> · {s}</figcaption></figure>' for f, t, s in quadri) + "</div>"
    c = f'''<section class="fascia fascia--stretta"><div class="wrap"><dl class="scheda-dati">
  <div><dt>Cliente</dt><dd>Not Ordinary Studio (progetto interno)</dd></div><div><dt>Periodo</dt><dd>Dal 2025, in corso</dd></div>
  <div><dt>Attività</dt><dd>Identità visiva, sito, contenuti social, materiali fisici</dd></div><div><dt>Dove vederlo</dt><dd><a class="link" href="{S["instagram"]}" rel="noopener">Instagram @notordinarystudio</a></dd></div></dl></div></section>
<section class="fascia" aria-labelledby="c1"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">Il cliente e l'esigenza</p><h2 class="t-l" id="c1">Uno studio nuovo, in un settore dove tutti dicono le stesse cose.</h2></div>
  <div class="testo"><p>Il primo cliente siamo stati noi. Dovevamo presentarci alle aziende del territorio e spiegare in una riga che tipo di studio siamo.</p>
    <p>Gli studi di comunicazione si descrivono quasi tutti allo stesso modo: creativi, strategici, su misura. Ci serviva un'idea che si ricordasse dopo averla vista una volta, e che reggesse su ogni materiale.</p></div>
</div></section>
<section class="fascia fascia--nera" aria-labelledby="c2"><div class="wrap">
  <div class="due"><div class="intest" style="margin:0"><p class="occhiello">Le scelte</p><h2 class="t-l" id="c2">{cerchi('Un\'idea sola: la pecora <span class="cerchio">nera</span>.')}</h2></div>
  <div class="testo"><p>«In ogni famiglia c'è una pecora nera» è diventato il nostro manifesto. Il marchio è una pecora nera con un segno fucsia a pennarello: nero, bianco e un solo colore.</p>
    <p>Per presentare i servizi abbiamo riscritto sei quadri famosi mettendoci dentro la pecora. Ogni quadro ha un titolo e corrisponde a un servizio: la Gioconda rotta è la consulenza, l'Urlo con il megafono sono i social.</p>
    <p>Abbiamo scelto un tono diretto e ironico, lo stesso che usiamo di persona. Il saluto è «Il piacere è tutto NOS».</p></div></div>
  <div style="margin-top:40px">{gal}</div>
</div></section>
<section class="fascia" aria-labelledby="c3"><div class="wrap">
  <div class="intest"><p class="occhiello">Cosa abbiamo realizzato</p><h2 class="t-l" id="c3">La stessa identità su marchio, sito, social e t-shirt.</h2></div>
  <div class="mosaico">
    <figure style="background:var(--carta);display:grid;place-items:center">{img("logo-nos-black.webp", "Il marchio Not Ordinary Studio: pecora nera con segno fucsia")}</figure>
    <figure>{img("p-cut-4.webp", "Una persona del team con la t-shirt del manifesto dentro una cornice")}</figure>
    <figure>{img("gregge-2.webp", "Una pecora nera che salta sopra un gregge bianco")}</figure>
    <figure>{img("calendario-avvento.webp", "Il team con cappelli di Natale per il calendario dell'avvento digitale")}</figure>
  </div>
  <ul class="elenco-attivita" style="margin-top:36px">
    <li><h3 class="t-s">Marchio e sistema grafico</h3><p>Logo in versione nera e bianca, palette a tre colori, un carattere per i titoli e uno scritto a mano per le note.</p></li>
    <li><h3 class="t-s">Sito</h3><p>Il sito notordinarystudio.it su WordPress, con la galleria dei quadri e la pagina «1000 motivi».</p></li>
    <li><h3 class="t-s">Contenuti social</h3><p>Reel, caroselli e foto del team per Instagram e Facebook, realizzati da noi.</p></li>
    <li><h3 class="t-s">Materiali fisici</h3><p>Le t-shirt con il manifesto, che indossiamo nelle foto del team e agli eventi.</p></li>
    <li><h3 class="t-s">Calendario dell'avvento digitale</h3><p>A dicembre 2025 abbiamo pubblicato sul sito un calendario dell'avvento: per aprire le caselle bisognava rispondere a un quiz.</p></li>
    <li><h3 class="t-s">Not Ordinary Day</h3><p>La prima edizione del Not Ordinary Day, raccontata con un reel sui nostri profili.</p></li>
  </ul>
</div></section>
<section class="fascia fascia--carta fascia--stretta" aria-labelledby="c4"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">Risultati</p><h2 class="t-m" id="c4">Cosa possiamo documentare</h2></div>
  <div class="testo"><p>Su questo progetto non pubblichiamo numeri. Quello che si può vedere è il lavoro: sito, profili e materiali sono online.</p>
    <p>{B("eventuali dati su follower, visite o richieste ricevute, con periodo di riferimento")}</p></div>
</div></section>'''
    caso(PR["identita-nos"], c, "Come abbiamo costruito l'identità di Not Ordinary Studio: la pecora nera applicata a marchio, sito, social, t-shirt e calendario dell'avvento.")

def caso_pico():
    c = f'''<section class="fascia fascia--stretta"><div class="wrap">
  <div class="riquadro riquadro--nota" style="margin-bottom:28px"><h2 class="t-s">Scheda in bozza</h2><p>La struttura è definitiva. Testi evidenziati e riquadri tratteggiati indicano i dati e i materiali che servono dallo studio, con l'autorizzazione del cliente, prima di pubblicare.</p></div>
  <dl class="scheda-dati">
  <div><dt>Cliente</dt><dd>Pico Hotel e Il Fianchetto, Mirandola</dd></div><div><dt>Periodo</dt><dd>{B("mese e anno di inizio e di inaugurazione")}</dd></div>
  <div><dt>Attività</dt><dd>Identità, sito, contenuti, inaugurazione</dd></div><div><dt>Team</dt><dd>{B("chi ha seguito il cliente, il design, il sito e le riprese")}</dd></div></dl></div></section>
<section class="fascia" aria-labelledby="p1"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">Il cliente e l'esigenza</p><h2 class="t-l" id="p1">Due insegne, un solo progetto di comunicazione.</h2></div>
  <div class="testo"><p>Pico Hotel è un albergo di Mirandola. Il Fianchetto è {B("descrizione dell'attività e del suo legame con l'hotel")}.</p>
    <p>{B("da quale esigenza è partito il cliente: nuova apertura, cambio di gestione, rinnovo. Due o tre frasi")}</p>
    <p>Il cliente ci ha affidato insieme quattro lavori che spesso vanno a fornitori diversi: identità, sito, contenuti e inaugurazione.</p></div>
</div></section>
<section class="fascia fascia--nera" aria-labelledby="p2"><div class="wrap">
  <div class="intest"><p class="occhiello">Attività e scelte</p><h2 class="t-l" id="p2">Cosa abbiamo seguito</h2></div>
  <ul class="elenco-attivita">
    <li><h3 class="t-s">Identità</h3><p>{B("cosa è stato progettato: logo, palette, caratteri, rapporto fra i due marchi. Quale scelta creativa lo distingue")}</p></li>
    <li><h3 class="t-s">Sito</h3><p>{B("struttura del sito, piattaforma, funzioni come prenotazioni o menu, indirizzo web")}</p></li>
    <li><h3 class="t-s">Contenuti</h3><p>{B("shooting foto e video realizzati, formati prodotti, canali su cui sono usciti")}</p></li>
    <li><h3 class="t-s">Inaugurazione</h3><p>{B("cosa ha fatto lo studio per l'evento: inviti, allestimento grafico, riprese, contenuti in diretta")}</p></li>
  </ul>
</div></section>
<section class="fascia" aria-labelledby="p3"><div class="wrap">
  <div class="intest"><p class="occhiello">Cosa abbiamo consegnato</p><h2 class="t-l" id="p3">I materiali</h2><p class="sommario">La sequenza segue il progetto: dal marchio alla serata di apertura. Ogni riquadro indica il materiale che serve.</p></div>
  <div class="mosaico">
    {"".join("<figure style='aspect-ratio:auto;background:none'>%s</figure>" % slot(t, d) for t, d in [
      ("Marchi", "I due loghi su fondo neutro, in vettoriale"),
      ("Identità applicata", "Insegna, menu, biglietti o segnaletica fotografati sul posto"),
      ("Sito", "Schermate di home e di una pagina interna, desktop e telefono"),
      ("Foto", "Sei-otto scatti: ambienti, camere, piatti, persone"),
      ("Video", "Reel o video di presentazione, in MP4, con frame di copertina"),
      ("Social", "Tre-quattro contenuti pubblicati, come schermate o file originali"),
      ("Inaugurazione", "Foto e video della serata, con liberatorie per i volti riconoscibili"),
      ("Dietro le quinte", "Due-tre foto del team al lavoro durante le riprese")])}
  </div>
</div></section>
<section class="fascia fascia--carta fascia--stretta" aria-labelledby="p4"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">Risultati</p><h2 class="t-m" id="p4">Cosa possiamo documentare</h2></div>
  <div class="testo"><p>{B("dati approvati dal cliente, con periodo e contesto: per esempio presenze all'inaugurazione, richieste o prenotazioni dal sito, andamento dei profili")}</p>
    <p>Se non ci sono dati autorizzati, questa sezione racconta il lavoro consegnato e resta senza numeri.</p>
    <p>{B("una frase del cliente, con nome e ruolo, se autorizzata")}</p></div>
</div></section>'''
    caso(PR["pico-hotel-il-fianchetto"], c, "Pico Hotel e Il Fianchetto a Mirandola: identità, sito, contenuti e inaugurazione seguiti da Not Ordinary Studio nello stesso incarico.")

# ---------- Studio ----------
def studio():
    ruoli = [("Chi segue il cliente", "È la persona che senti durante il progetto: raccoglie le richieste, organizza incontri e approvazioni, tiene i tempi."),
             ("Chi imposta la strategia", "Analizza la situazione di partenza, fissa obiettivi e canali, legge i dati e propone come proseguire."),
             ("Chi cura il design", "Progetta identità, grafiche, pagine del sito e tutto ciò che si vede."),
             ("Chi produce e monta i contenuti", "Gira foto e video, monta i reel, scrive i testi e prepara le uscite.")]
    ruoli_h = "".join(f'<li><h3 class="t-s">{t}</h3><p>{d}</p><p>{B("nome o nomi")}</p></li>' for t, d in ruoli)
    corpo = f'''<section class="capo fascia--rosa"><div class="wrap">
  <div class="intest">{briciole(("index.html", "Home"), (None, "Studio e team"))}
    <h1 class="t-xl">{cerchi('Le pecore nere con cui <span class="cerchio">lavorerai</span>.')}</h1>
    <p class="sommario">Siamo uno studio di comunicazione e marketing a {S["citta"]}. Qui trovi chi siamo, chi fa cosa e come lavoriamo con i clienti.</p></div>
  <div class="foto-larga">{img("team-gruppo.webp", "Il team di Not Ordinary Studio in posa su fondo rosa, con le t-shirt «In ogni famiglia c'è una pecora nera»", lazy=False, w=1665, h=945)}</div>
</div></section>
<section class="fascia" aria-labelledby="s1"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">Lo studio</p><h2 class="t-l" id="s1">Come siamo nati, come lavoriamo oggi.</h2></div>
  <div class="testo"><p>{B("come è nato lo studio: anno, soci fondatori, da quale esperienza. Tre o quattro frasi")}</p>
    <p>Oggi seguiamo la comunicazione delle aziende dalla strategia alla produzione, fino alla gestione continuativa. Strategia, design, foto, video, social, campagne e siti stanno nello stesso gruppo di lavoro.</p>
    <p>Lavoriamo soprattutto con imprenditori e responsabili marketing di Modena e provincia, che vogliono un partner con cui confrontarsi di persona. Seguiamo anche progetti fuori zona.</p>
    <p class="mano">Fuori posto per scelta. Fuori rotta per natura.</p></div>
</div></section>
<section class="fascia fascia--nera" aria-labelledby="s2"><div class="wrap">
  <div class="intest"><p class="occhiello">Chi fa cosa</p><h2 class="t-l" id="s2">Quattro competenze, un solo tavolo.</h2>
    <p class="sommario">Su ogni progetto sai dall'inizio chi ti segue e chi lavora ai tuoi materiali.</p></div>
  <ul class="elenco-attivita">{ruoli_h}</ul>
</div></section>
<section class="fascia" aria-labelledby="s3"><div class="wrap">
  <div class="intest"><p class="occhiello">Le persone</p><h2 class="t-l" id="s3">Il team</h2>
    <p>{B("per ogni persona: nome e cognome, ruolo, due righe sul suo contributo, progetti a cui ha lavorato. Mancano nome e ritratto di quattro persone presenti nella foto di gruppo")}</p></div>
  <ul class="persone">{"".join(scheda_persona(p) for p in PERSONE)}</ul>
</div></section>
<section class="fascia fascia--rosa fascia--stretta" aria-label="Il team al lavoro"><div class="wrap">
  <div class="mosaico">
    <figure>{img("p-cut-5.webp", "Una persona del team passa attraverso una cornice sorretta da altre mani")}</figure>
    <figure>{img("p-cut-1.webp", "Una persona del team incorniciata da molte mani")}</figure>
    <figure>{img("p-cut-3.webp", "Una persona del team sospesa in posizione di meditazione")}</figure>
    <figure>{img("p-cut-scala.webp", "Una persona del team in equilibrio su una scala fucsia")}</figure>
  </div>
  <p class="dida" style="margin-top:12px;color:var(--nero)">Dalle nostre sessioni in studio. {B("foto di set, revisioni e lavoro in studio con i clienti, da alternare ai ritratti")}</p>
</div></section>
<section class="fascia" aria-labelledby="s4"><div class="wrap due">
  <div class="intest" style="margin:0"><p class="occhiello">Come lavoriamo con i clienti</p><h2 class="t-l" id="s4">Poche regole, sempre le stesse.</h2><p>''' + B("queste quattro regole sono una proposta di testo: lo studio conferma quali valgono davvero per tutti i clienti") + '''</p></div>
  <ul class="elenco-attivita" style="grid-template-columns:minmax(0,1fr)">
    <li><h3 class="t-s">Un perimetro scritto</h3><p>Prima di partire mettiamo per iscritto cosa facciamo, cosa consegniamo e in che tempi.</p></li>
    <li><h3 class="t-s">Approvi tu</h3><p>Piani, contenuti, design e campagne passano da te prima di uscire.</p></li>
    <li><h3 class="t-s">I dati si leggono insieme</h3><p>Ti presentiamo i risultati spiegati, e decidiamo con te come proseguire.</p></li>
    <li><h3 class="t-s">Quello che paghi è tuo</h3><p>Account pubblicitari, sito, file e materiali restano di tua proprietà.</p></li>
  </ul>
</div></section>
<section class="fascia fascia--carta fascia--stretta"><div class="wrap due">
  <div class="testo"><h2 class="t-m">Certificazioni</h2><p>Lo studio ha le certificazioni Google Ads Search e Google Analytics, verificabili su Google Skillshop.</p></div>
  <div class="certificazioni">{img("cert-google-ads.webp", "Certificazione Google Ads Search", w=84, h=84)}{img("cert-google-analytics.webp", "Certificazione Google Analytics", w=84, h=84)}</div>
</div></section>
{invito('Vieni a <span class="cerchio">conoscerci</span>.', "Ci trovi a Mirandola. Oppure scrivici: fissiamo un incontro in studio, da te o in videochiamata.")}'''
    pagina("studio.html", "Studio e team · Not Ordinary Studio", "Chi siamo e come lavoriamo: il team di Not Ordinary Studio, studio di comunicazione e marketing a Mirandola, Modena.", corpo, ORG)

# ---------- Contatti ----------
def contatti():
    corpo = f'''<section class="capo"><div class="wrap">
  <div class="intest">{briciole(("index.html", "Home"), (None, "Contatti"))}
    <p class="mano">Beeeeh? Come possiamo aiutarti?</p>
    <h1 class="t-xl">{cerchi('Parlaci del tuo <span class="cerchio">progetto</span>.')}</h1>
    <p class="sommario">Compila il modulo o chiamaci. Se l'esigenza non è ancora chiara, scegli «Vorrei capire da dove partire» e raccontaci la situazione.</p></div>
  <div class="due due--largo">
    <div class="contatto-diretto">
      {telefono_blocco("contatti")}
      <div class="porta"><h2 class="t-s">Dove siamo</h2><p>{S["citta"]}. {B("indirizzo completo e mappa. Il sito attuale riporta Via Statale 12, n. 110, Medolla")}</p></div>
      <div class="porta"><h2 class="t-s">Cosa succede dopo</h2><ul><li>Leggiamo la richiesta e ti rispondiamo per email o per telefono.</li><li>Fissiamo un primo incontro, in studio, da te o in videochiamata.</li><li>Ti mandiamo una proposta con attività, tempi e costi.</li></ul></div>
    </div>
    {modulo("Contatti", pid="cont")}
  </div>
</div></section>
<section class="fascia fascia--rosa fascia--stretta"><div class="wrap due">
  <div class="foto-larga">{img("team-sei.webp", "Sei persone del team di Not Ordinary Studio e un cane, su fondo rosa", w=1067, h=1600)}</div>
  <div class="intest" style="margin:0;align-self:center"><p class="mano">Il piacere è tutto NOS</p><h2 class="t-l">Risponde una persona del team.</h2>
    <div class="testo"><p>La tua richiesta la legge una persona dello studio, che ti ricontatta per capire meglio di cosa hai bisogno.</p></div>
    <div class="azioni"><a class="btn freccia" href="studio.html">Conosci il team </a></div></div>
</div></section>'''
    ld = dict(ORG); ld["@type"] = "ProfessionalService"
    pagina("contatti.html", "Contatti · Not Ordinary Studio, Mirandola (Modena)", "Parlaci del tuo progetto: modulo di contatto, telefono ed email di Not Ordinary Studio, studio di comunicazione e marketing a Mirandola.", corpo, ld)

# ---------- Esecuzione ----------
def main():
    if os.path.exists(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree(os.path.join(QUI, "src", "assets"), os.path.join(DIST, "assets"))
    home(); servizi_indice()
    for s in SERVIZI: servizio(s)
    progetti_indice(); caso_nos(); caso_pico(); studio(); contatti()
    # Contenuti strutturati per l'importazione su WordPress
    os.makedirs(os.path.join(DIST, "dati"))
    pulisci = lambda o: json.loads(re.sub(r'<span class=\\"bozza\\">(.*?)</span>', r'[DA CONFERMARE: \1]', json.dumps(o, ensure_ascii=False)))
    for nome, dati in (("servizi", SERVIZI), ("progetti", PROGETTI), ("persone", PERSONE), ("studio", S)):
        with open(os.path.join(DIST, "dati", nome + ".json"), "w", encoding="utf8") as f:
            json.dump(pulisci(dati), f, ensure_ascii=False, indent=2)
    urls = "".join("<url><loc>%s/%s</loc></url>" % (S["dominio"], "" if f == "index.html" else f) for f in sorted(os.listdir(DIST)) if f.endswith(".html"))
    open(os.path.join(DIST, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls)
    print("Pagine:", sorted(f for f in os.listdir(DIST) if f.endswith(".html")))

if __name__ == "__main__":
    main()
