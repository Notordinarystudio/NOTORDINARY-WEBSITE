/* Not Ordinary Studio — comportamento del sito (nessuna dipendenza).
   Configurazione: window.NOS = { formEndpoint: "https://…/wp-json/nos/v1/richiesta" }
   Senza endpoint il modulo lavora in modalità anteprima e non invia nulla. */
(function () {
  "use strict";
  var cfg = window.NOS || {};
  window.dataLayer = window.dataLayer || [];
  function traccia(evento, dati) {
    var p = { event: evento };
    for (var k in dati) p[k] = dati[k];
    window.dataLayer.push(p);
  }
  var mp = document.querySelector("[data-pagina]");
  var pagina = mp ? mp.getAttribute("data-pagina") : location.pathname;

  /* Menu mobile */
  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("nav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var aperto = nav.classList.toggle("aperto");
      btn.setAttribute("aria-expanded", aperto ? "true" : "false");
      btn.textContent = aperto ? "Chiudi" : "Menu";
    });
  }

  /* Clic sul telefono */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="tel:"]');
    if (a) traccia("clic_telefono", { pagina_provenienza: pagina, posizione: a.getAttribute("data-posizione") || "" });
  });

  /* Reel: parte solo se l'utente non ha chiesto animazioni ridotte */
  var reel = document.querySelector("[data-reel]");
  if (reel) {
    var video = reel.querySelector("video"), rb = reel.querySelector(".reel__btn");
    var ridotto = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var aggiorna = function () { rb.textContent = video.paused ? "Riproduci il reel" : "Metti in pausa"; };
    if (!ridotto) { var pr = video.play(); if (pr && pr.catch) pr.catch(function () {}); }
    video.addEventListener("play", aggiorna); video.addEventListener("pause", aggiorna);
    rb.addEventListener("click", function () { if (video.paused) video.play(); else video.pause(); });
    aggiorna();
  }

  /* Filtri archivio progetti */
  var filtri = document.querySelector("[data-filtri]");
  if (filtri) {
    filtri.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      var f = b.getAttribute("data-filtro");
      filtri.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      document.querySelectorAll("[data-servizi]").forEach(function (el) {
        el.hidden = !(f === "tutti" || el.getAttribute("data-servizi").split(" ").indexOf(f) > -1);
      });
    });
  }

  /* Note di bozza */
  var nb = document.querySelector("[data-note-bozza]");
  if (nb) {
    nb.addEventListener("click", function () {
      var spente = document.body.classList.toggle("senza-note");
      nb.textContent = spente ? "Mostra note" : "Nascondi note";
    });
  }

  /* Modulo di contatto */
  var messaggi = {
    nome: "Scrivi il tuo nome.",
    azienda: "Scrivi il nome dell'azienda.",
    email: "Scrivi un indirizzo email valido, ad esempio nome@azienda.it.",
    servizio: "Scegli un servizio, oppure «Vorrei capire da dove partire».",
    messaggio: "Raccontaci in due righe di cosa hai bisogno.",
    privacy: "Per inviare la richiesta serve il consenso all'informativa privacy."
  };
  function valido(c) {
    if (c.type === "checkbox") return c.checked;
    var v = c.value.trim();
    if (c.name === "email") return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
    return v.length > 0;
  }
  document.querySelectorAll("form[data-modulo]").forEach(function (form) {
    var stato = form.querySelector("[data-stato]"), invia = form.querySelector('button[type="submit"]');
    var etichetta = invia.textContent;
    function segna(c, ok) {
      var err = form.querySelector('[data-errore="' + c.name + '"]');
      c.setAttribute("aria-invalid", ok ? "false" : "true");
      if (err) err.textContent = ok ? "" : messaggi[c.name];
    }
    form.querySelectorAll("[required]").forEach(function (c) {
      c.addEventListener("blur", function () { if (c.value || c.type === "checkbox") segna(c, valido(c)); });
      c.addEventListener("input", function () { if (c.getAttribute("aria-invalid") === "true") segna(c, valido(c)); });
    });
    function mostra(tipo, testo) {
      stato.hidden = false;
      stato.className = "modulo__stato modulo__stato--" + tipo;
      stato.textContent = testo;
      stato.focus();
    }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var primo = null;
      form.querySelectorAll("[required]").forEach(function (c) {
        var ok = valido(c); segna(c, ok); if (!ok && !primo) primo = c;
      });
      if (primo) { primo.focus(); return; }
      if (form.elements.sito_web && form.elements.sito_web.value) return; /* trappola anti-spam */
      var dati = {};
      new FormData(form).forEach(function (v, k) { dati[k] = v; });
      var evento = { servizio: dati.servizio, pagina_provenienza: dati.pagina_provenienza, modulo: form.getAttribute("data-modulo") };
      invia.disabled = true; invia.textContent = "Invio in corso…";
      function fine() { invia.disabled = false; invia.textContent = etichetta; }
      function riuscito(anteprima) {
        fine(); form.reset();
        mostra("ok", anteprima
          ? "Anteprima: il modulo funziona, ma la richiesta non è stata inviata perché l'indirizzo di ricezione va configurato su WordPress."
          : "Richiesta inviata. Ti rispondiamo all'indirizzo email che ci hai lasciato.");
        if (!anteprima) traccia("invio_modulo_riuscito", evento);
        else traccia("invio_modulo_anteprima", evento);
      }
      if (!cfg.formEndpoint) { setTimeout(function () { riuscito(true); }, 500); return; }
      fetch(cfg.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(dati) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); riuscito(false); })
        .catch(function () {
          fine();
          mostra("ko", "La richiesta non è partita. Controlla la connessione e riprova, oppure scrivici a " + (cfg.email || "info@notordinarystudio.it") + ".");
          traccia("invio_modulo_errore", evento);
        });
    });
  });
})();
