# Not Ordinary Studio · nuovo sito, prima versione

## Formato consegnato

Sito statico navigabile (HTML, CSS, JavaScript senza dipendenze), generato da `build.py` a partire da `content.py`.
Non è ancora un tema WordPress: questo ambiente non ha accesso all'installazione dello studio.

| Cartella / file | Contenuto |
|---|---|
| `dist/` | Il sito pronto da aprire o caricare su un hosting di prova (14 pagine + `sitemap.xml`) |
| `dist/dati/*.json` | Servizi, progetti, persone e dati dello studio in formato strutturato, per l'importazione su WordPress |
| `content.py` | Tutti i testi. Le voci `B("…")` sono i dati da confermare |
| `build.py` | I componenti riutilizzabili: testata, piede, modulo, riga servizio, scheda progetto, scheda persona, segnaposto, invito |
| `src/assets/` | CSS, JS, immagini ottimizzate, video del reel, font |

Per rigenerare: `python3 build.py`.

## Pagine

Complete: Home, Servizi, 7 pagine servizio (stesso modello; Social Media Management ha il modulo in pagina con telefono), Progetti, caso studio «Not Ordinary Studio» (materiale reale), Studio e team, Contatti.
In bozza: caso studio «Pico Hotel e Il Fianchetto» (struttura definitiva, testi e immagini da fornire).

## Cosa è reale e cosa no

Reale, preso dal sito attuale e dai profili dello studio: logo, palette (nero, bianco, fucsia `#E62483`), font (Space Grotesk, DK Lemon Yellow Sun), manifesto e payoff, galleria dei quadri, foto del team, nomi e ritratti di cinque persone, showreel (frame e video), certificazioni Google, dati societari, email, orari.

Scritto da me come proposta, da far approvare allo studio: tutti i testi delle pagine servizio (attività, fasi di lavoro, consegne, perimetro), le quattro «regole» nella pagina Studio, la sezione «Cosa succede dopo» nei Contatti. Non contengono prezzi, pacchetti, frequenze, numeri o testimonianze.

## Materiali e dati che servono

Nell'anteprima sono evidenziati in rosa («Da confermare») o con riquadri tratteggiati.

**Dati dello studio**
- Indirizzo della sede. Il brief dice Mirandola, il sito attuale riporta Via Statale 12, n. 110, Medolla.
- Numero di telefono. Sul sito attuale ce ne sono tre: 348 120 5219 (home), 347 059 4022 (contatti), 353 447 1874 (piede). Ho usato il primo.
- Storia dello studio: anno, soci fondatori, tre o quattro frasi.

**Team**
- Per ogni persona: nome e cognome, ruolo, due righe sul contributo, progetti seguiti.
- I ritratti disponibili sono 240×240 px: servono gli originali (almeno 1200 px).
- Nome e ritratto delle quattro persone presenti nella foto di gruppo ma senza ritratto singolo.
- Chi segue i clienti, chi la strategia, chi il design, chi la produzione.
- Foto di set, revisioni e lavoro in studio.

**Progetti**
- Pico Hotel e Il Fianchetto: descrizione dell'attività, esigenza di partenza, periodo, cosa è stato fatto per identità, sito, contenuti e inaugurazione, crediti. Materiali: i due loghi, identità applicata, schermate del sito, 6-8 foto, un video, 3-4 contenuti social, foto dell'inaugurazione con liberatorie, 2-3 foto di backstage. Dati e testimonianza solo se autorizzati.
- IRCA Group, Cantina Ventiventi, Sommet et Neige: stesso elenco, più l'autorizzazione del cliente a comparire.
- Showreel: cliente e anno di ogni ripresa, per collegare i frame alle schede.
- Un progetto pertinente per Strategia, Meta/Google Ads e SEO/email (oggi senza caso collegato).
- Un lavoro corporate e un evento pubblicabili per la pagina Foto e video.

## Da configurare su WordPress

Il sito attuale usa già WordPress con Elementor, WPForms, Rank Math, LiteSpeed Cache e iubenda.

| Elemento | Nell'anteprima | Su WordPress |
|---|---|---|
| Servizi, progetti, persone | `dist/dati/*.json` | Tre tipi di contenuto (`servizio`, `progetto`, `persona`) con campi personalizzati uguali alle chiavi dei JSON; relazione progetto↔servizi e progetto↔persone |
| Componenti | funzioni di `build.py` | Template part o blocchi del tema; in alternativa modelli Elementor |
| Modulo | Validazione, stati e campo nascosto `pagina_provenienza` funzionanti; senza indirizzo di ricezione mostra un avviso di anteprima e non invia nulla | Collegare a WPForms o a un endpoint REST impostando `window.NOS.formEndpoint`; configurare email di notifica e protezione anti-spam |
| Tracciamento | `dataLayer.push` con eventi `invio_modulo_riuscito`, `invio_modulo_errore`, `clic_telefono` (con servizio e pagina di provenienza) | Google Tag Manager + GA4: creare i due eventi come conversioni; collegare a Meta e Google Ads |
| Privacy e cookie | Link all'informativa iubenda esistente | Banner cookie iubenda; aggiornare l'informativa per il nuovo modulo |
| SEO | Titolo, descrizione, canonical, Open Graph, dati strutturati, `sitemap.xml` | Riportare in Rank Math; reindirizzamenti 301 dalle vecchie URL (`/social-media-management/`, `/website-e-commerce/`, `/branding-graphic-design/`, `/produzione-contenuti/`, `/il-team/`, `/not-ordinary-studio/`) |
| URL | File piatti (`servizi-social-media-management.html`) | `/servizi/social-media-management/`, `/progetti/…/`, `/studio/`, `/contatti/` |
| Video | MP4 540p senza audio, 2,3 MB | Caricare anche una versione WebM e un poster dedicato |
| Font DK Lemon Yellow Sun | File preso dal sito attuale | Verificare che la licenza copra l'uso web |
| Nota di anteprima | Pulsante in basso a sinistra | Rimuovere `.nota-anteprima` e tutte le voci `B("…")` prima della pubblicazione |

Non verificato: comportamento su Safari iOS reale e punteggi Lighthouse. Le verifiche fatte sono su Chromium a 1360 px e 390 px: nessuno scorrimento orizzontale, nessun errore in console, invio del modulo e tracciamento provati sulla pagina Social Media Management.

## Versione WordPress sullo staging (Elementor Pro + Hello Elementor)

Il sito è pubblicato su `staging.notordinarystudio.it` come pagine Elementor con widget nativi (titoli, testi, immagini, pulsanti, video, modulo).

- `elementor/build_elementor.py` genera e aggiorna pagine e modelli tramite le API di WordPress, partendo da `content.py`. `elementor/stato.json` tiene gli ID.
- `elementor/nos.css` è il CSS personalizzato del kit (Impostazioni sito → CSS personalizzato). Vale solo per gli elementi con classe `nos`.
- `elementor/backup/` contiene la copia delle pagine e dei modelli esistenti prima delle modifiche.

Modifiche fatte allo staging:
- Nuova home (pagina «Home», impostata come pagina iniziale). La vecchia resta pubblicata su `/home/`.
- Riutilizzate e rinominate le pagine vuote: Servizi, Social media management, Branding, Website & e-commerce, Produzione contenuti, Not ordinary studio (ora `/studio/`).
- Vecchia pagina Contatti spostata in bozza come `contatti-vecchia`. Vecchi modelli di testata e piede messi in bozza.
- Nuovi modelli Theme Builder «NOS 2026 · Testata» e «NOS 2026 · Piede», nuovo menu «NOS 2026».
- Non toccate: `/il-team/`, `/podcast/`, `/si/`.

Da fare a mano in WordPress:
- Provare l'invio del modulo: le richieste vanno a info@notordinarystudio.it e nelle «Submissions» di Elementor. Non ho inviato prove.
- Servizi, progetti e persone sono pagine, non tipi di contenuto personalizzati.
- Il font dei titoli (Archivo) è incorporato nel CSS perché WordPress rifiuta il caricamento dei file font.
- Togliere la nota «Anteprima» (widget HTML in fondo al piede) e le voci «Da confermare» prima di andare online.
