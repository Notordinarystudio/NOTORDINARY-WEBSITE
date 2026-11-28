#!/usr/bin/env python3
"""Pubblica il sito Not Ordinary Studio su WordPress come pagine Elementor (widget nativi).

Uso:  python3 elementor/build_elementor.py [media] [css] [pagine] [modelli] [tutto] [solo:<chiave>]
Richiede l'accesso REST all'installazione (vedi wp.py). Lo stato (ID di media, pagine e modelli)
è salvato in elementor/stato.json, così ogni esecuzione aggiorna gli stessi contenuti.
I testi arrivano da content.py; gli stili da elementor/nos.css (CSS personalizzato del kit)."""
import base64, json, os, re, secrets, sys
QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
sys.path.insert(0, RADICE); sys.path.insert(0, QUI)
from content import STUDIO as S, SERVIZI, PERSONE, PROGETTI, REEL, OPZIONI_MODULO, B
from wp import call

STATO_F = os.path.join(QUI, "stato.json")
STATO = json.load(open(STATO_F)) if os.path.exists(STATO_F) else {"media": {}, "pagine": {}, "modelli": {}, "menu": None}
def salva(): json.dump(STATO, open(STATO_F, "w"), ensure_ascii=False, indent=1)

SV = {s["slug"]: s for s in SERVIZI}
PR = {p["slug"]: p for p in PROGETTI if p["slug"]}
def u_serv(slug): return "/servizi/%s/" % slug
def u_prog(slug): return "/progetti/%s/" % slug
TEL = "tel:" + S["telefono_link"]

# ---------------- Costruttori Elementor ----------------
def _id(): return secrets.token_hex(4)[:7]
def _link(url, attr=""): return {"url": url, "is_external": "", "nofollow": "", "custom_attributes": attr}
def W(tipo, cls="", **s):
    if cls: s["_css_classes"] = cls
    return {"id": _id(), "elType": "widget", "widgetType": tipo, "settings": s, "elements": []}
def _piatti(xs):
    for x in xs:
        if isinstance(x, (list, tuple)): yield from _piatti(x)
        elif x: yield x
def C(*figli, cls="", boxed=False, eid=None, **s):
    st = {"content_width": "boxed" if boxed else "full", **s}
    if boxed: st["boxed_width"] = {"unit": "px", "size": 1240, "sizes": []}
    if cls: st["css_classes"] = cls
    if eid: st["_element_id"] = eid
    return {"id": _id(), "elType": "container", "settings": st, "elements": list(_piatti(figli)), "isInner": True}
def SEZ(*figli, cls="fascia", eid=None, **s):
    c = C(*figli, cls="nos " + cls, boxed=True, eid=eid, **s); c["isInner"] = False; return c
def H(testo, tag="h2", cls="t-l", link=None):
    s = {"title": testo, "header_size": tag}
    if link: s["link"] = _link(link)
    return W("heading", cls, **s)
def T(html, cls=""): return W("text-editor", cls, editor=html)
def P(testo, cls=""): return T("<p>%s</p>" % testo, cls)
def UL(voci, cls="puntato"): return T("<ul>%s</ul>" % "".join("<li>%s</li>" % v for v in voci), cls)
def IMG(nome, alt="", cls="", link=None, dida=None):
    m = STATO["media"][nome]
    s = {"image": {"url": m["url"], "id": m["id"], "size": "", "alt": alt, "source": "library"}, "image_size": "full"}
    if link: s["link_to"] = "custom"; s["link"] = _link(link)
    if dida: s["caption_source"] = "custom"; s["caption"] = dida
    return W("image", cls, **s)
def BTN(testo, url, cls="btn", attr=""): return W("button", cls, text=testo, link=_link(url, attr))
def HTML(html, cls=""): return W("html", cls, html=html)
def SLOT(titolo, cosa): return T("<strong>%s</strong><p>%s</p>" % (titolo, cosa), "slot")

# ---------------- Componenti ----------------
def azioni(*b): return C(*b, cls="azioni")
def PRIMARIO(url="/contatti/", testo="Parlaci del tuo progetto"): return BTN(testo, url, "btn btn--primario")
def intest(*figli, cls=""): return C(*figli, cls=("intest " + cls).strip())
def briciole(*voci):
    return T("<p>%s</p>" % " / ".join('<a href="%s">%s</a>' % (u, n) if u else n for u, n in voci), "briciole")
def voci(lista, cls=""): return C(*[C(H(t, "h3", "t-s"), P(d), cls="voce") for t, d in lista], cls=("elenco-attivita " + cls).strip())
def riga_servizio(s):
    return C(IMG(s["img"], "", link=u_serv(s["slug"])), H(s["nome"], "h3", "t-m", u_serv(s["slug"])), P(s["breve"]),
             BTN("Scopri", u_serv(s["slug"]), "vai"), cls="servizio-riga")
def lista_servizi(elenco): return C(*[riga_servizio(s) for s in elenco], cls="servizi-lista")
def tags(p):
    return T("<p>" + '<span class="tag tag--pieno">%s</span>' % p["tipo"] + "".join('<span class="tag">%s</span>' % SV[x]["nome"] for x in p["servizi"]) + "</p>", "tags")
def scheda_progetto(p):
    url = u_prog(p["slug"]) if p["slug"] and p["pubblicabile"] else None
    media = IMG(p["img"], p.get("img_alt", ""), "progetto__img", url) if p["img"] else SLOT("Immagine di copertina", "Foto o frame del progetto, orizzontale, almeno 1600 px")
    return C(media, tags(p), H(p["titolo"], "h3", "t-m", url), P(p["breve"]), BTN("Leggi il caso", url, "vai vai--link") if url else None,
             cls="progetto " + " ".join("srv-" + x for x in p["servizi"]))
def galleria_reel():
    return C(*[IMG(f, alt, dida="%s · frame dallo showreel" % tipo) for f, tipo, alt in REEL], cls="scorri")
def telefono_blocco():
    return C(P("Preferisci parlarne a voce?", "occhiello"), BTN(S["telefono_mostrato"], TEL, "tel-grande"),
             P("%s. Anche su WhatsApp." % S["orari"]), P('<a href="mailto:%s">%s</a>' % (S["email"], S["email"])),
             P(B("numero di telefono: sul sito attuale ne compaiono tre diversi"), "dida"), cls="pila")
def invito(titolo, testo, cls="fascia fascia--fucsia"):
    return SEZ(C(H(titolo, "h2", "t-l"), P(testo, "sommario"), azioni(PRIMARIO(), BTN("Chiama " + S["telefono_mostrato"], TEL)), cls="pila"), cls=cls)
def modulo(provenienza, preselezione=""):
    def f(cid, tipo, etichetta, req=True, w="50", **k):
        d = {"_id": _id(), "custom_id": cid, "field_type": tipo, "field_label": etichetta, "placeholder": "", "required": "true" if req else "", "width": w}
        d.update(k); return d
    campi = [
        f("nome", "text", "Nome e cognome"), f("azienda", "text", "Azienda"),
        f("email", "email", "Email"), f("telefono", "tel", "Telefono (facoltativo)", req=False),
        f("servizio", "select", "Servizio di interesse", w="100", field_options="\n".join(OPZIONI_MODULO), field_value=preselezione),
        f("messaggio", "textarea", "Il tuo progetto", w="100", rows=5, placeholder="Cosa fa la tua azienda, di cosa hai bisogno, entro quando."),
        f("privacy", "acceptance", "Privacy", w="100", acceptance_text='Ho letto l\'<a href="%s" target="_blank" rel="noopener">informativa privacy</a> e acconsento al trattamento dei dati per ricevere una risposta alla mia richiesta.' % S["privacy"]),
        f("pagina_provenienza", "hidden", "Pagina di provenienza", req=False, w="100", field_value=provenienza),
        f("sito_web", "honeypot", "Sito web", req=False, w="100"),
    ]
    return W("form", "modulo", form_name="Richiesta dal sito · " + provenienza, form_fields=campi, show_labels="true", mark_required="",
             button_text="Invia la richiesta", button_width="100", button_align="start",
             submit_actions=["save-to-database", "email"], email_to=S["email"], email_subject='Nuova richiesta dal sito · [field id="servizio"]',
             email_content="[all-fields]", email_from_name="Sito Not Ordinary Studio", email_reply_to="email",
             custom_messages="yes", success_message="Richiesta inviata. Ti rispondiamo all'indirizzo email che ci hai lasciato.",
             error_message="La richiesta non è partita. Riprova, oppure scrivici a " + S["email"] + ".",
             required_field_message="Questo campo è obbligatorio.", invalid_message="Controlla i campi evidenziati e riprova.")

# ---------------- Pagine ----------------
def p_home():
    striscia = C(*[IMG(f, alt, dida=tipo) for f, tipo, alt in REEL[:4]], cls="striscia")
    v = STATO["media"]["showreel.mp4"]; poster = STATO["media"]["reel-02.webp"]
    video = W("video", "reel", video_type="hosted", hosted_url={"url": v["url"], "id": v["id"]}, autoplay="yes", mute="yes", loop="yes",
              play_on_mobile="yes", controls="yes", preload="metadata", poster={"url": poster["url"], "id": poster["id"]})
    porte = C(
        C(H("Un progetto", "h3", "t-m"), P("Hai un'esigenza con un inizio e una fine. La realizziamo e te la consegniamo."),
          UL(["Il lancio di un nuovo sito", "Uno shooting foto o video", "Una campagna pubblicitaria", "Un'identità visiva o un rebranding"]), cls="porta"),
        C(H("Tutto l'anno", "h3", "t-m"), P("Ti serve continuità. Lavoriamo con te mese dopo mese, con un piano e incontri regolari."),
          UL(["La gestione di Instagram e Facebook", "Campagne Meta e Google sempre attive", "Blog, newsletter e aggiornamenti del sito", "Foto e video programmati nel piano"]), cls="porta"),
        C(H("Non sai da dove partire?", "h3", "t-m"), P("Succede spesso. Ci racconti l'azienda e cosa vorresti ottenere, e ti diciamo noi quale primo passo ha senso."),
          azioni(BTN("Vorrei capire da dove partire", "/contatti/")), cls="porta"), cls="tre")
    persone = C(*[C(IMG(p["foto"], "Ritratto di " + p["nome"]), H(p["nome"], "h3", "t-s"), cls="persona") for p in PERSONE], cls="persone persone--mini")
    return [
        SEZ(intest(P("In ogni famiglia c'è una pecora nera", "mano"),
                   H('Strategia, contenuti e campagne per aziende che vogliono farsi <span class="cerchio">notare</span>.', "h1", "t-xl"),
                   P("Da Mirandola seguiamo la comunicazione delle aziende: dallo shooting alla gestione dei social, dal nuovo sito alle campagne pubblicitarie. Per un progetto solo, o per tutto l'anno.", "sommario"),
                   azioni(PRIMARIO(), BTN("Guarda i progetti", "/progetti/", "btn btn--freccia")), cls="intest--larga"),
            video, striscia, P("Dal nostro showreel: riprese e montaggi realizzati per i clienti dello studio.", "dida"), cls="apertura"),
        SEZ(intest(P("Cosa possiamo fare per la tua azienda", "occhiello"), H("Puoi affidarci un lavoro preciso, oppure la comunicazione di tutto l'anno.")), porte),
        SEZ(intest(P("Progetti", "occhiello"), H('Il lavoro, prima delle <span class="cerchio">parole</span>.'),
                   P("Food, moda, allestimenti, ospitalità. Qui sotto alcuni frame dalle nostre produzioni e i primi due casi raccontati per intero.", "sommario")),
            galleria_reel(), C(*[scheda_progetto(p) for p in PROGETTI[:2]], cls="progetti-griglia"),
            azioni(BTN("Guarda i progetti", "/progetti/", "btn btn--freccia")), cls="fascia fascia--nera"),
        SEZ(intest(P("Servizi", "occhiello"), H("Otto servizi. Funzionano da soli, e meglio insieme."),
                   P("Ogni servizio ha la sua pagina: cosa facciamo, come si lavora insieme, cosa ti consegniamo.", "sommario")),
            lista_servizi(SERVIZI), azioni(BTN("Come scegliere il servizio giusto", "/servizi/", "btn btn--freccia"))),
        SEZ(C(C(P("Studio e team", "occhiello"), H("Parli con le persone che lavorano al tuo progetto."),
                T("<p>Siamo uno studio di comunicazione e marketing. Strategia, design, foto, video, social, campagne e siti vengono seguiti dallo stesso gruppo, che lavora insieme ogni giorno.</p><p>Chi ti segue sa cosa stanno facendo gli altri, e tu hai sempre qualcuno a cui chiedere.</p>", "testo"),
                azioni(BTN("Conosci il team", "/studio/", "btn btn--freccia")), cls="pila"),
              IMG("team-gruppo.webp", "Il team di Not Ordinary Studio in studio, su fondo rosa, con le t-shirt del manifesto", "foto-larga"), cls="due"),
            persone, cls="fascia fascia--rosa"),
        SEZ(C(C(P("Beeeeh? Come possiamo aiutarti?", "mano mano--fucsia"), H("Parlaci del tuo progetto."),
                P("Bastano due righe: chi sei, cosa ti serve, entro quando. Se l'esigenza non è ancora chiara, scegli «Vorrei capire da dove partire».", "sommario"),
                telefono_blocco(), cls="pila"), modulo("Home"), cls="due"), cls="fascia fascia--nera"),
    ]

def p_servizi():
    orienta = [("Non so cosa stia funzionando e cosa no", "strategia-consulenza"), ("La mia immagine non è coerente, o è da rifare", "branding-grafica"),
               ("Voglio profili social seguiti con costanza", "social-media-management"), ("Mi servono foto o video dell'azienda, dei prodotti, di un evento", "foto-video"),
               ("Voglio più richieste o più vendite, in tempi misurabili", "meta-google-ads"), ("Devo fare o rifare il sito, o aprire uno shop online", "siti-web-ecommerce"),
               ("Voglio farmi trovare su Google e scrivere ai miei contatti", "seo-contenuti-email"),
               ("Voglio un podcast aziendale fatto bene", "podcast")]
    righe = [C(H("«%s»" % q, "h3", "t-s"), BTN("Parti da " + SV[s]["nome"], u_serv(s), "vai vai--link"), cls="voce") for q, s in orienta]
    righe.append(C(H("«Non mi ritrovo in nessuna»", "h3", "t-s"), BTN("Scrivici: capiamo insieme da dove partire", "/contatti/", "vai vai--link"), cls="voce"))
    combo = [("Apri un'attività o lanci un marchio", ["branding-grafica", "siti-web-ecommerce", "foto-video", "social-media-management"],
              "L'identità viene prima. Poi diventa sito, foto e video, e contenuti per i social. All'inaugurazione tutto parla la stessa lingua."),
             ("Vuoi più richieste dal sito", ["meta-google-ads", "siti-web-ecommerce", "foto-video"],
              "La campagna porta le persone, la landing page spiega l'offerta, foto e video la rendono credibile. Misuriamo ogni passaggio."),
             ("Vuoi una presenza costante tutto l'anno", ["strategia-consulenza", "social-media-management", "seo-contenuti-email"],
              "Un piano all'inizio, poi social, blog e newsletter che seguono lo stesso calendario e gli stessi temi.")]
    combo_c = C(*[C(H(t, "h3", "t-m"), P(d), T("<p>" + "".join('<a class="tag" href="%s">%s</a>' % (u_serv(x), SV[x]["nome"]) for x in ss) + "</p>", "tags"), cls="porta") for t, ss, d in combo], cls="tre")
    return [
        SEZ(intest(briciole(("/", "Home"), (None, "Servizi")), H('Da quale esigenza <span class="cerchio">parti</span>?', "h1", "t-xl"),
                   P("Seguiamo la comunicazione delle aziende dalla strategia alla produzione, fino alla gestione continuativa. Qui trovi gli otto servizi e un modo rapido per capire quale risponde alla tua esigenza.", "sommario")), cls="capo"),
        SEZ(intest(H("Se ti riconosci in una di queste frasi")), C(*righe, cls="elenco-attivita"), cls="fascia fascia--stretta fascia--carta"),
        SEZ(intest(H("I servizi")), lista_servizi(SERVIZI)),
        SEZ(intest(P("Come lavorano insieme", "occhiello"), H("Quasi nessun progetto usa un servizio solo."),
                   P("Tre situazioni frequenti, e i servizi che mettiamo in fila per risolverle. Avere un unico studio significa non dover coordinare fornitori diversi.", "sommario")), combo_c, cls="fascia fascia--nera"),
        invito('Non devi scegliere <span class="cerchio">da solo</span>.', "Raccontaci l'azienda e l'obiettivo. Ti proponiamo noi i servizi che servono, e quelli di cui puoi fare a meno."),
    ]

def p_servizio(s):
    passi = C(*[C(H(t, "h3", "t-s"), P(d), cls="passo") for t, d in s["passi"]], cls="passi")
    extra = C(*[C(H(t, "h3", "t-s"), P(d), cls="riquadro") for t, d in s["extra"]], cls="confronto")
    if s["progetti"]:
        prog = C(*[scheda_progetto(PR[x]) for x in s["progetti"]], cls="progetti-griglia")
    else:
        prog = C(P(B("progetto pertinente a questo servizio: cliente, materiali pubblicabili e autorizzazione")),
                 P('Nel frattempo puoi vedere <a href="/progetti/">tutti i progetti</a>.'), cls="riquadro riquadro--nota")
    cert = None
    if s.get("certificazioni"):
        cert = SEZ(C(C(H("Certificazioni Google", "h2", "t-m"), P("Lo studio ha le certificazioni Google Ads Search e Google Analytics. Puoi verificarle sul sito di Google Skillshop."), cls="pila"),
                     C(IMG("cert-google-ads.webp", "Certificazione Google Ads Search", link="https://skillshop.credential.net/b92335b0-7291-442c-97fb-e33cb314883f#acc.1diN2PVq"),
                       IMG("cert-google-analytics.webp", "Certificazione Google Analytics", link="https://skillshop.credential.net/0e6bffcb-871a-4223-b3bc-b63b810e1e1d#acc.vBwunUrS"), cls="certificazioni"), cls="due"),
                   cls="fascia fascia--stretta fascia--carta")
    nome_frase = s["nome"] if s["nome"].startswith(("Meta", "SEO")) else s["nome"].lower()
    if s.get("modulo_in_pagina"):
        chiusura = SEZ(C(C(P("Come partire", "mano mano--fucsia"), H("Parlaci dei tuoi social."), P(s["invito"], "sommario"), telefono_blocco(), cls="pila"),
                         modulo("Servizio: " + s["nome"], s["nome"]), cls="due"), cls="fascia fascia--nera", eid="contatto")
    else:
        chiusura = SEZ(C(C(P("Come partire", "occhiello"), H("Parliamo di %s." % nome_frase), P(s["invito"], "sommario"), BTN(S["telefono_mostrato"], TEL, "tel-grande"), cls="pila"),
                         modulo("Servizio: " + s["nome"], s["nome"]), cls="due"), cls="fascia fascia--fucsia", eid="contatto")
    indice = SEZ(T('<ul><li><a href="#esigenza">L\'esigenza</a></li><li><a href="#attivita">Cosa facciamo</a></li><li><a href="#come">Come si lavora</a></li><li><a href="#consegne">Cosa consegniamo</a></li><li><a href="#progetti">Progetti</a></li><li><a class="in-evidenza" href="#contatto">Come partire</a></li></ul>'), cls="indice")
    return [
        SEZ(C(C(briciole(("/", "Home"), ("/servizi/", "Servizi"), (None, s["nome"])), P(s["nome"], "occhiello"), H(s["titolo"], "h1", "t-xl"), P(s["sommario"], "sommario"),
                azioni(BTN("Chiama " + S["telefono_mostrato"], TEL), BTN("Guarda un progetto", "#progetti", "btn btn--freccia")), cls="pila"),
              C(H("Parlaci del tuo progetto", "h2", "t-s"), P("Ti risponde una persona del team."), modulo("Servizio: " + s["nome"] + " (modulo in alto)", s["nome"]), cls="modulo-capo"), cls="capo__griglia"), cls="capo"),
        indice,
        SEZ(C(C(P("L'esigenza tipica", "occhiello"), H(s["esigenza_titolo"]),
                IMG(s["img"], s["img_alt"], "capo__img" + (" capo__img--largo" if s.get("img_largo") else "")), cls="pila"),
              C(T("".join("<p>%s</p>" % p for p in s["esigenza"]), "testo"),
                C(H("Questo servizio fa per te se", "h3", "t-s"), UL(s["segnali"]), cls="porta"), cls="pila"), cls="due"), eid="esigenza"),
        SEZ(intest(P("Le attività", "occhiello"), H("Cosa facciamo")), voci(s["attivita"]), galleria_reel() if s.get("galleria") else None, cls="fascia fascia--nera", eid="attivita"),
        SEZ(intest(P("Come si lavora insieme", "occhiello"), H("Dal primo incontro in poi")), passi, eid="come"),
        SEZ(C(C(P("Cosa viene consegnato", "occhiello"), H("Alla fine, in mano hai questo"),
                C(H("Cosa dipende dal perimetro concordato", "h3", "t-s"), P(s["perimetro"]), cls="riquadro riquadro--nota"), cls="pila"),
              UL(s["consegne"], "consegne"), cls="due"), cls="fascia fascia--rosa", eid="consegne"),
        SEZ(intest(H(s["extra_titolo"])), extra, cls="fascia fascia--carta"),
        cert,
        SEZ(intest(P("Progetti pertinenti", "occhiello"), H("Un lavoro in cui l'abbiamo fatto")), prog, eid="progetti"),
        chiusura,
        SEZ(intest(P("Lavora bene insieme a", "occhiello"), H("Servizi collegati", "h2", "t-m")), lista_servizi([SV[x] for x in s["collegati"]])),
    ]

def p_progetti():
    usati = []
    for p in PROGETTI:
        for x in p["servizi"]:
            if x not in usati: usati.append(x)
    filtri = HTML('<div class="filtri" role="group" aria-label="Filtra per servizio"><button type="button" data-filtro="tutti" aria-pressed="true">Tutti</button>' +
                  "".join('<button type="button" data-filtro="srv-%s" aria-pressed="false">%s</button>' % (x, SV[x]["nome"]) for x in usati) + "</div>")
    return [
        SEZ(intest(briciole(("/", "Home"), (None, "Progetti")), H('Lavori veri, raccontati per <span class="cerchio">intero</span>.', "h1", "t-xl"),
                   P("Per ogni progetto diciamo da quale esigenza siamo partiti, cosa abbiamo fatto noi e cosa abbiamo consegnato. Pubblichiamo numeri solo quando sono verificati e autorizzati dal cliente.", "sommario")), cls="capo"),
        SEZ(filtri, C(*[scheda_progetto(p) for p in PROGETTI], cls="progetti-griglia"), cls="fascia fascia--stretta"),
        SEZ(intest(P("Dallo showreel", "occhiello"), H("Produzioni foto e video"),
                   P("Frame da riprese realizzate dallo studio. " + B("cliente e anno di ogni ripresa, per collegarla a una scheda progetto"), "sommario")), galleria_reel(), cls="fascia fascia--nera"),
        invito('Hai un progetto <span class="cerchio">simile</span>?', "Raccontacelo. Ti diciamo come lo affronteremmo e chi di noi lo seguirebbe."),
    ]

def _caso(p, corpo):
    media = IMG(p["img"], p.get("img_alt", ""), "foto-larga foto-larga--169") if p["img"] else SLOT("Immagine di apertura", "Foto principale del progetto, orizzontale, almeno 2000 px")
    return [SEZ(intest(briciole(("/", "Home"), ("/progetti/", "Progetti"), (None, p["titolo"])), P(p["tipo"], "occhiello"), H(p["titolo"], "h1", "t-xl"), P(p["sotto"] + ".", "sommario")), media, cls="capo")] + corpo + [
        SEZ(intest(P("Servizi collegati", "occhiello"), H("Cosa abbiamo messo in campo", "h2", "t-m")), lista_servizi([SV[x] for x in p["servizi"]])),
        invito('Hai un progetto <span class="cerchio">simile</span>?', "Raccontaci da dove parti. Ti diciamo come lo affronteremmo e quali di questi servizi ti servono davvero.")]

def _dati(coppie): return T("<dl>%s</dl>" % "".join("<div><dt>%s</dt><dd>%s</dd></div>" % c for c in coppie), "scheda-dati")

def p_caso_nos():
    quadri = [("quadro-monna.webp", "Distruggere la Gioconda", "Consulenza"), ("quadro-orecchino.webp", "L'orecchino sbagliato", "Graphic design"),
              ("quadro-urlo.webp", "Senti chi parla", "Social media management"), ("quadro-creazione.webp", "Ci vuole tatto", "Creazione contenuti"),
              ("quadro-venere.webp", "Nudi al digitale", "Progettazione sito web"), ("quadro-cena.webp", "A tavola", "Piano di comunicazione")]
    gal = C(*[IMG(f, t + ", quadro famoso reinterpretato con una pecora nera", dida="%s · %s" % (t, s)) for f, t, s in quadri], cls="scorri")
    corpo = [
        SEZ(_dati([("Cliente", "Not Ordinary Studio (progetto interno)"), ("Periodo", "Dal 2025, in corso"), ("Attività", "Identità visiva, sito, contenuti social, materiali fisici"),
                   ("Dove vederlo", '<a href="%s" rel="noopener">Instagram @notordinarystudio</a>' % S["instagram"])]), cls="fascia fascia--stretta"),
        SEZ(C(C(P("Il cliente e l'esigenza", "occhiello"), H("Uno studio nuovo, in un settore dove tutti dicono le stesse cose."), cls="pila"),
              T("<p>Il primo cliente siamo stati noi. Dovevamo presentarci alle aziende del territorio e spiegare in una riga che tipo di studio siamo.</p><p>Gli studi di comunicazione si descrivono quasi tutti allo stesso modo: creativi, strategici, su misura. Ci serviva un'idea che si ricordasse dopo averla vista una volta, e che reggesse su ogni materiale.</p>", "testo"), cls="due")),
        SEZ(C(C(P("Le scelte", "occhiello"), H('Un\'idea sola: la pecora <span class="cerchio">nera</span>.'), cls="pila"),
              T("<p>«In ogni famiglia c'è una pecora nera» è diventato il nostro manifesto. Il marchio è una pecora nera con un segno fucsia a pennarello: nero, bianco e un solo colore.</p><p>Per presentare i servizi abbiamo riscritto sei quadri famosi mettendoci dentro la pecora. Ogni quadro ha un titolo e corrisponde a un servizio: la Gioconda rotta è la consulenza, l'Urlo con il megafono sono i social.</p><p>Abbiamo scelto un tono diretto e ironico, lo stesso che usiamo di persona. Il saluto è «Il piacere è tutto NOS».</p>", "testo"), cls="due"),
            gal, cls="fascia fascia--nera"),
        SEZ(intest(P("Cosa abbiamo realizzato", "occhiello"), H("La stessa identità su marchio, sito, social e t-shirt.")),
            C(IMG("logo-nos-black.webp", "Il marchio Not Ordinary Studio: pecora nera con segno fucsia", "chiaro"),
              IMG("p-cut-4.webp", "Una persona del team con la t-shirt del manifesto dentro una cornice"),
              IMG("gregge-2.webp", "Una pecora nera che salta sopra un gregge bianco"),
              IMG("calendario-avvento.webp", "Il team con cappelli di Natale per il calendario dell'avvento digitale"), cls="mosaico"),
            voci([("Marchio e sistema grafico", "Logo in versione nera e bianca, palette a tre colori, un carattere per i titoli e uno scritto a mano per le note."),
                  ("Sito", "Il sito notordinarystudio.it su WordPress, con la galleria dei quadri e la pagina «1000 motivi»."),
                  ("Contenuti social", "Reel, caroselli e foto del team per Instagram e Facebook, realizzati da noi."),
                  ("Materiali fisici", "Le t-shirt con il manifesto, che indossiamo nelle foto del team e agli eventi."),
                  ("Calendario dell'avvento digitale", "A dicembre 2025 abbiamo pubblicato sul sito un calendario dell'avvento: per aprire le caselle bisognava rispondere a un quiz."),
                  ("Not Ordinary Day", "La prima edizione del Not Ordinary Day, raccontata con un reel sui nostri profili.")])),
        SEZ(C(C(P("Risultati", "occhiello"), H("Cosa possiamo documentare", "h2", "t-m"), cls="pila"),
              T("<p>Su questo progetto non pubblichiamo numeri. Quello che si può vedere è il lavoro: sito, profili e materiali sono online.</p><p>%s</p>" % B("eventuali dati su follower, visite o richieste ricevute, con periodo di riferimento"), "testo"), cls="due"), cls="fascia fascia--stretta fascia--carta"),
    ]
    return _caso(PR["identita-nos"], corpo)

def p_caso_pico():
    slots = [("Marchi", "I due loghi su fondo neutro, in vettoriale"), ("Identità applicata", "Insegna, menu, biglietti o segnaletica fotografati sul posto"),
             ("Sito", "Schermate di home e di una pagina interna, desktop e telefono"), ("Foto", "Sei-otto scatti: ambienti, camere, piatti, persone"),
             ("Video", "Reel o video di presentazione, in MP4, con frame di copertina"), ("Social", "Tre-quattro contenuti pubblicati, come schermate o file originali"),
             ("Inaugurazione", "Foto e video della serata, con liberatorie per i volti riconoscibili"), ("Dietro le quinte", "Due-tre foto del team al lavoro durante le riprese")]
    corpo = [
        SEZ(C(H("Scheda in bozza", "h2", "t-s"), P("La struttura è definitiva. Testi evidenziati e riquadri tratteggiati indicano i dati e i materiali che servono dallo studio, con l'autorizzazione del cliente, prima di pubblicare."), cls="riquadro riquadro--nota"),
            _dati([("Cliente", "Pico Hotel e Il Fianchetto, Mirandola"), ("Periodo", B("mese e anno di inizio e di inaugurazione")), ("Attività", "Identità, sito, contenuti, inaugurazione"),
                   ("Team", B("chi ha seguito il cliente, il design, il sito e le riprese"))]), cls="fascia fascia--stretta"),
        SEZ(C(C(P("Il cliente e l'esigenza", "occhiello"), H("Due insegne, un solo progetto di comunicazione."), cls="pila"),
              T("<p>Pico Hotel è un albergo di Mirandola. Il Fianchetto è %s.</p><p>%s</p><p>Il cliente ci ha affidato insieme quattro lavori che spesso vanno a fornitori diversi: identità, sito, contenuti e inaugurazione.</p>" % (
                  B("descrizione dell'attività e del suo legame con l'hotel"), B("da quale esigenza è partito il cliente: nuova apertura, cambio di gestione, rinnovo. Due o tre frasi")), "testo"), cls="due")),
        SEZ(intest(P("Attività e scelte", "occhiello"), H("Cosa abbiamo seguito")),
            voci([("Identità", B("cosa è stato progettato: logo, palette, caratteri, rapporto fra i due marchi. Quale scelta creativa lo distingue")),
                  ("Sito", B("struttura del sito, piattaforma, funzioni come prenotazioni o menu, indirizzo web")),
                  ("Contenuti", B("shooting foto e video realizzati, formati prodotti, canali su cui sono usciti")),
                  ("Inaugurazione", B("cosa ha fatto lo studio per l'evento: inviti, allestimento grafico, riprese, contenuti in diretta"))]), cls="fascia fascia--nera"),
        SEZ(intest(P("Cosa abbiamo consegnato", "occhiello"), H("I materiali"), P("La sequenza segue il progetto: dal marchio alla serata di apertura. Ogni riquadro indica il materiale che serve.", "sommario")),
            C(*[SLOT(t, d) for t, d in slots], cls="confronto")),
        SEZ(C(C(P("Risultati", "occhiello"), H("Cosa possiamo documentare", "h2", "t-m"), cls="pila"),
              T("<p>%s</p><p>Se non ci sono dati autorizzati, questa sezione racconta il lavoro consegnato e resta senza numeri.</p><p>%s</p>" % (
                  B("dati approvati dal cliente, con periodo e contesto: per esempio presenze all'inaugurazione, richieste o prenotazioni dal sito, andamento dei profili"),
                  B("una frase del cliente, con nome e ruolo, se autorizzata")), "testo"), cls="due"), cls="fascia fascia--stretta fascia--carta"),
    ]
    return _caso(PR["pico-hotel-il-fianchetto"], corpo)

def p_studio():
    ruoli = [("Chi segue il cliente", "È la persona che senti durante il progetto: raccoglie le richieste, organizza incontri e approvazioni, tiene i tempi."),
             ("Chi imposta la strategia", "Analizza la situazione di partenza, fissa obiettivi e canali, legge i dati e propone come proseguire."),
             ("Chi cura il design", "Progetta identità, grafiche, pagine del sito e tutto ciò che si vede."),
             ("Chi produce e monta i contenuti", "Gira foto e video, monta i reel, scrive i testi e prepara le uscite.")]
    persone = C(*[C(IMG(p["foto"], "Ritratto di " + p["nome"]), H(p["nome"], "h3", "t-s"), P("<strong>%s</strong>" % p["ruolo"]), P(p["contributo"]), cls="persona") for p in PERSONE], cls="persone")
    return [
        SEZ(intest(briciole(("/", "Home"), (None, "Studio e team")), H('Le pecore nere con cui <span class="cerchio">lavorerai</span>.', "h1", "t-xl"),
                   P("Siamo uno studio di comunicazione e marketing a %s. Qui trovi chi siamo, chi fa cosa e come lavoriamo con i clienti." % S["citta"], "sommario")),
            IMG("team-gruppo.webp", "Il team di Not Ordinary Studio in posa su fondo rosa, con le t-shirt «In ogni famiglia c'è una pecora nera»", "foto-larga"), cls="capo fascia--rosa"),
        SEZ(C(C(P("Lo studio", "occhiello"), H("Come siamo nati, come lavoriamo oggi."), cls="pila"),
              C(T("<p>%s</p><p>Oggi seguiamo la comunicazione delle aziende dalla strategia alla produzione, fino alla gestione continuativa. Strategia, design, foto, video, social, campagne e siti stanno nello stesso gruppo di lavoro.</p><p>Lavoriamo soprattutto con imprenditori e responsabili marketing di Modena e provincia, che vogliono un partner con cui confrontarsi di persona. Seguiamo anche progetti fuori zona.</p>" % B("come è nato lo studio: anno, soci fondatori, da quale esperienza. Tre o quattro frasi"), "testo"),
                P("Fuori posto per scelta. Fuori rotta per natura.", "mano"), cls="pila"), cls="due")),
        SEZ(intest(P("Chi fa cosa", "occhiello"), H("Quattro competenze, un solo tavolo."), P("Su ogni progetto sai dall'inizio chi ti segue e chi lavora ai tuoi materiali.", "sommario")),
            C(*[C(H(t, "h3", "t-s"), P(d), P(B("nome o nomi")), cls="voce") for t, d in ruoli], cls="elenco-attivita"), cls="fascia fascia--nera"),
        SEZ(intest(P("Le persone", "occhiello"), H("Il team"),
                   P(B("per ogni persona: nome e cognome, ruolo, due righe sul suo contributo, progetti a cui ha lavorato. Mancano nome e ritratto di quattro persone presenti nella foto di gruppo"))), persone),
        SEZ(C(IMG("p-cut-5.webp", "Una persona del team passa attraverso una cornice sorretta da altre mani"), IMG("p-cut-1.webp", "Una persona del team incorniciata da molte mani"),
              IMG("p-cut-3.webp", "Una persona del team sospesa in posizione di meditazione"), IMG("p-cut-scala.webp", "Una persona del team in equilibrio su una scala fucsia"), cls="mosaico"),
            P("Dalle nostre sessioni in studio. " + B("foto di set, revisioni e lavoro in studio con i clienti, da alternare ai ritratti")), cls="fascia fascia--stretta fascia--rosa"),
        SEZ(C(C(P("Come lavoriamo con i clienti", "occhiello"), H("Poche regole, sempre le stesse."),
                P(B("queste quattro regole sono una proposta di testo: lo studio conferma quali valgono davvero per tutti i clienti")), cls="pila"),
              voci([("Un perimetro scritto", "Prima di partire mettiamo per iscritto cosa facciamo, cosa consegniamo e in che tempi."), ("Approvi tu", "Piani, contenuti, design e campagne passano da te prima di uscire."),
                    ("I dati si leggono insieme", "Ti presentiamo i risultati spiegati, e decidiamo con te come proseguire."), ("Quello che paghi è tuo", "Account pubblicitari, sito, file e materiali restano di tua proprietà.")], "elenco-attivita--una"), cls="due")),
        SEZ(C(C(H("Certificazioni", "h2", "t-m"), P("Lo studio ha le certificazioni Google Ads Search e Google Analytics, verificabili su Google Skillshop."), cls="pila"),
              C(IMG("cert-google-ads.webp", "Certificazione Google Ads Search"), IMG("cert-google-analytics.webp", "Certificazione Google Analytics"), cls="certificazioni"), cls="due"), cls="fascia fascia--stretta fascia--carta"),
        invito('Vieni a <span class="cerchio">conoscerci</span>.', "Ci trovi a Mirandola. Oppure scrivici: fissiamo un incontro in studio, da te o in videochiamata."),
    ]

def p_contatti():
    return [
        SEZ(intest(briciole(("/", "Home"), (None, "Contatti")), P("Beeeeh? Come possiamo aiutarti?", "mano"), H('Parlaci del tuo <span class="cerchio">progetto</span>.', "h1", "t-xl"),
                   P("Compila il modulo o chiamaci. Se l'esigenza non è ancora chiara, scegli «Vorrei capire da dove partire» e raccontaci la situazione.", "sommario")),
            C(C(telefono_blocco(),
                C(H("Dove siamo", "h2", "t-s"), P("%s. %s" % (S["citta"], B("indirizzo completo e mappa. Il sito attuale riporta Via Statale 12, n. 110, Medolla"))), cls="porta"),
                C(H("Cosa succede dopo", "h2", "t-s"), UL(["Leggiamo la richiesta e ti rispondiamo per email o per telefono.", "Fissiamo un primo incontro, in studio, da te o in videochiamata.", "Ti mandiamo una proposta con attività, tempi e costi."]), cls="porta"), cls="pila"),
              C(modulo("Contatti"), cls="prima-mobile"), cls="due due--largo"), cls="capo"),
        SEZ(C(IMG("team-sei.webp", "Sei persone del team di Not Ordinary Studio e un cane, su fondo rosa", "foto-larga"),
              C(P("Il piacere è tutto NOS", "mano"), H("Risponde una persona del team."),
                P("La tua richiesta la legge una persona dello studio, che ti ricontatta per capire meglio di cosa hai bisogno.", "testo"),
                azioni(BTN("Conosci il team", "/studio/", "btn btn--freccia")), cls="pila centro"), cls="due"), cls="fascia fascia--stretta fascia--rosa"),
    ]

# ---------------- Modelli Theme Builder ----------------
def m_testata():
    c = SEZ(C(IMG("logo-nos-black.webp", "Not Ordinary Studio", link="/"),
              T('<a href="/">Not Ordinary Studio<small>Comunicazione e marketing · Mirandola</small></a>', "marchio__nome"), cls="marchio"),
            C(W("nav-menu", "", menu=STATO["menu"]["slug"], layout="horizontal", align_items="end", pointer="underline", dropdown="tablet", toggle="burger", full_width="stretch"),
              PRIMARIO(), cls="testata__nav"), cls="testata", sticky="top", sticky_on=["desktop", "tablet", "mobile"], z_index=50)
    return [c]

SCRIPT = """<div class="nota-anteprima"><span>Anteprima · in rosa i dati da confermare</span><button type="button" data-note-bozza>Nascondi note</button></div>
<script>
(function(){
  window.dataLayer=window.dataLayer||[];
  document.addEventListener('click',function(e){
    if(!e.target.closest)return;
    var a=e.target.closest('a[href^="tel:"]');
    if(a)window.dataLayer.push({event:'clic_telefono',pagina_provenienza:location.pathname});
    var n=e.target.closest('[data-note-bozza]');
    if(n){var off=document.body.classList.toggle('senza-note');n.textContent=off?'Mostra note':'Nascondi note';}
    var f=e.target.closest('[data-filtro]');
    if(f){var v=f.getAttribute('data-filtro');
      f.parentNode.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===f?'true':'false');});
      document.querySelectorAll('.nos .progetto').forEach(function(el){el.hidden=!(v==='tutti'||el.classList.contains(v));});}
  });
  window.addEventListener('load',function(){
    if(window.jQuery)jQuery(document).on('submit_success','.elementor-form',function(){
      var m=this;function v(k){var el=m.querySelector('[name="form_fields['+k+']"]');return el?el.value:'';}
      window.dataLayer.push({event:'invio_modulo_riuscito',servizio:v('servizio'),pagina_provenienza:v('pagina_provenienza')});
    });
    if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)
      document.querySelectorAll('.nos .reel video').forEach(function(x){x.removeAttribute('autoplay');x.pause();});
  });
})();
</script>"""

def m_piede():
    servizi = UL(['<a href="%s">%s</a>' % (u_serv(s["slug"]), s["nome"]) for s in SERVIZI], "")
    studio = UL(['<a href="/progetti/">Progetti</a>', '<a href="/studio/">Studio e team</a>', '<a href="/contatti/">Contatti</a>',
                 '<a href="%s" rel="noopener">Instagram</a>' % S["instagram"], '<a href="%s" rel="noopener">Facebook</a>' % S["facebook"], '<a href="%s" rel="noopener">YouTube</a>' % S["youtube"]], "")
    contatti = UL(['<a href="%s">%s</a>' % (TEL, S["telefono_mostrato"]), '<a href="mailto:%s">%s</a>' % (S["email"], S["email"]), S["orari"], "%s %s" % (S["citta"], B("indirizzo della sede"))], "")
    return [SEZ(C(C(IMG("logo-nos-white.webp", "Not Ordinary Studio", "pie__logo"), P("In ogni famiglia c'è una pecora nera", "mano"),
                    P("Studio di comunicazione e marketing a %s. Lavoriamo con aziende di Modena e provincia, e fuori zona." % S["citta"], "tenue"), cls="pila"),
                  C(P("Servizi", "pie__titolo"), servizi, cls="pila"), C(P("Studio", "pie__titolo"), studio, cls="pila"), C(P("Contatti", "pie__titolo"), contatti, cls="pila"), cls="pie__griglia"),
                T('<p>%s · P.IVA %s · REA %s · Capitale sociale %s</p><p><a href="%s" rel="noopener">Privacy Policy</a> · <a href="%s" rel="noopener">Cookie Policy</a></p>' % (
                    S["ragione_sociale"], S["piva"], S["rea"], S["capitale"], S["privacy"], S["cookie"]), "pie__legale"),
                HTML(SCRIPT), cls="pie")]

# ---------------- Pubblicazione ----------------
# chiave: (titolo, slug, chiave genitore, funzione, titolo SEO, descrizione SEO)
PAGINE = {
    "home": ("Home", "home-nos", None, p_home, "Not Ordinary Studio · Comunicazione e marketing a Mirandola, Modena",
             "Studio di comunicazione e marketing a Mirandola (Modena). Strategia, branding, social media, foto e video, campagne Meta e Google, siti web ed e-commerce."),
    "servizi": ("Servizi", "servizi", None, p_servizi, "Servizi di comunicazione e marketing · Not Ordinary Studio",
                "Strategia, branding, social media management, foto e video, Meta Ads e Google Ads, siti web ed e-commerce, SEO ed email marketing per aziende a Modena e provincia."),
    "progetti": ("Progetti", "progetti", None, p_progetti, "Progetti e casi studio · Not Ordinary Studio",
                 "I progetti di Not Ordinary Studio: branding, siti web, social media, foto e video per aziende di Modena e provincia e fuori zona."),
    "progetti/identita-nos": ("Not Ordinary Studio", "identita-nos", "progetti", p_caso_nos, "Not Ordinary Studio · Caso studio",
                              "Come abbiamo costruito l'identità di Not Ordinary Studio: la pecora nera applicata a marchio, sito, social, t-shirt e calendario dell'avvento."),
    "progetti/pico-hotel-il-fianchetto": ("Pico Hotel e Il Fianchetto", "pico-hotel-il-fianchetto", "progetti", p_caso_pico, "Pico Hotel e Il Fianchetto · Caso studio · Not Ordinary Studio",
                                          "Pico Hotel e Il Fianchetto a Mirandola: identità, sito, contenuti e inaugurazione seguiti da Not Ordinary Studio nello stesso incarico."),
    "studio": ("Studio e team", "studio", None, p_studio, "Studio e team · Not Ordinary Studio",
               "Chi siamo e come lavoriamo: il team di Not Ordinary Studio, studio di comunicazione e marketing a Mirandola, Modena."),
    "contatti": ("Contatti", "contatti", None, p_contatti, "Contatti · Not Ordinary Studio, Mirandola (Modena)",
                 "Parlaci del tuo progetto: modulo di contatto, telefono ed email di Not Ordinary Studio, studio di comunicazione e marketing a Mirandola."),
}
for _s in SERVIZI:
    PAGINE["servizi/" + _s["slug"]] = (_s["nome"], _s["slug"], "servizi", (lambda s=_s: p_servizio(s)), "%s · Not Ordinary Studio" % _s["nome"], _s["meta"])

def carica_media():
    cart = os.path.join(RADICE, "src", "assets")
    elenco = [("img/" + f, f) for f in sorted(os.listdir(os.path.join(cart, "img"))) if f.endswith(".webp")] + [("video/showreel.mp4", "showreel.mp4")]
    for rel, nome in elenco:
        if nome in STATO["media"]: continue
        r = call("POST", "/wp/v2/media", file=os.path.join(cart, rel), ctype="video/mp4" if nome.endswith(".mp4") else "image/webp", fname="nos-" + nome)
        if r.get("id"):
            STATO["media"][nome] = {"id": r["id"], "url": r["source_url"]}; salva(); print("media", nome, r["id"])

def carica_css():
    css = open(os.path.join(QUI, "nos.css"), encoding="utf8").read()
    font = os.path.join(QUI, "archivo-nos-black.woff2")
    b64 = base64.b64encode(open(font, "rb").read()).decode()
    css = '@font-face{font-family:"Archivo NOS";font-weight:900;font-style:normal;font-display:swap;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % b64 + css
    k = call("GET", "/wp/v2/elementor_library/90?context=edit&_fields=meta")
    ps = dict(k["meta"]["_elementor_page_settings"]); ps["custom_css"] = css
    r = call("POST", "/wp/v2/elementor_library/90", {"meta": {"_elementor_page_settings": ps}})
    print("css kit:", len(css), "caratteri,", "ok" if r.get("id") else r)

def pubblica_pagina(chiave):
    titolo, slug, gen, fn, st, sd = PAGINE[chiave]
    corpo = {"title": titolo, "slug": slug, "status": "publish", "template": "elementor_header_footer",
             "meta": {"_elementor_edit_mode": "builder", "_elementor_template_type": "wp-page", "_elementor_data": json.dumps([x for x in fn() if x], ensure_ascii=False)}}
    if gen: corpo["parent"] = STATO["pagine"][gen]
    pid = STATO["pagine"].get(chiave)
    r = call("POST", "/wp/v2/pages/%s" % pid if pid else "/wp/v2/pages", corpo)
    if not r.get("id"): print("ERRORE", chiave, r); return
    STATO["pagine"][chiave] = r["id"]; salva()
    call("POST", "/rankmath/v1/updateMeta", {"objectID": r["id"], "objectType": "post", "meta": {"rank_math_title": st, "rank_math_description": sd}})
    print("pagina", chiave, r["id"], r["link"])

def pubblica_modello(nome, tipo, fn):
    corpo = {"title": "NOS 2026 · " + nome, "status": "publish",
             "meta": {"_elementor_edit_mode": "builder", "_elementor_template_type": tipo, "_elementor_data": json.dumps(fn(), ensure_ascii=False), "_elementor_conditions": ["include/general"]}}
    mid = STATO["modelli"].get(tipo)
    r = call("POST", "/wp/v2/elementor_library/%s" % mid if mid else "/wp/v2/elementor_library", corpo)
    if not r.get("id"): print("ERRORE modello", tipo, r); return
    STATO["modelli"][tipo] = r["id"]; salva(); print("modello", tipo, r["id"])

def main(args):
    tutto = "tutto" in args
    if tutto or "media" in args: carica_media()
    if tutto or "css" in args: carica_css()
    if tutto or "modelli" in args:
        pubblica_modello("Testata", "header", m_testata); pubblica_modello("Piede", "footer", m_piede)
    if tutto or "pagine" in args:
        for k in sorted(PAGINE, key=lambda k: k.count("/")): pubblica_pagina(k)
    for a in args:
        if a.startswith("solo:"): pubblica_pagina(a[5:])
    call("DELETE", "/elementor/v1/cache")

if __name__ == "__main__":
    main(sys.argv[1:])
