/* Blattwächter: the sidebar panel. The page itself runs in a frame of its own so that its styles and
   Home Assistant's never touch. Both come from this Home Assistant; nothing is loaded from outside. */
/* family:start - the look and the bar that Blattwächter, Wasserwächter, Luftwächter, Spawächter and Stromwächter share.
   This block is the same in all of these apps, so that each one works alone. */
const FAM = (() => {
  const APPS = [["blattwaechter", "Blattwächter"], ["wasserwaechter", "Wasserwächter"], ["luftwaechter", "Luftwächter"], ["spawaechter", "Spawächter"], ["stromwaechter", "Stromwächter"]];
  const TX = {
    bar: ["The guardians", "Die Wächter"], help: ["Help", "Hilfe"], menu: ["Menu", "Menü"], lang: ["Language", "Sprache"],
    good: ["All is well", "Alles gut"], fair: ["Keep an eye on it", "Im Auge behalten"], poor: ["Needs you now", "Braucht dich jetzt"], unknown: ["No reading", "Kein Messwert"], neutral: ["Nothing to judge yet", "Noch nichts zu beurteilen"],
    own: ["Open in its own window", "In eigenem Fenster öffnen"], src: ["Source code", "Quellcode"], coffee: ["Buy me a coffee", "Spendier mir einen Kaffee"], paypal: ["Support via PayPal", "Mit PayPal unterstützen"],
    using: ["You are using {a}.", "Du nutzt {a}."], ai: ["Written by AI. It only advises and can be wrong.", "Von KI geschrieben. Sie rät nur und kann sich irren."],
    swapQ: ["Replace old dashboard cards with ours", "Alte Dashboard-Karten durch unsere ersetzen"],
    swap: [["Go through the page card by card and ask: do I read a value here, press a button, or change a setting? A card nobody uses can go.", "See who knows it already: plants belong to Blattwächter, watering to Wasserwächter, air to Luftwächter, the hot tub to Spawächter, solar system, battery and use at night to Stromwächter. Cameras or heating stay as they are.", "Give each card one of four marks. Replace: ours shows the same and does the same. Move in: a single sensor that can join a zone or a planting under more sensors. Remove: it is dead or stands on another page too. Keep: everything else.", "One panel for each thing you look after. A plant gets the card of Blattwächter with the tabs Plant, Water and Air. A garden with several zones gets the panel of Wasserwächter, a room the card of Luftwächter, a hot tub the card of Spawächter.", "Check the buttons before you replace anything. If the old card can do something that ours cannot, keep it.", "Look behind the buttons. Open the automation and see which sensor it reads. Now and then one measures one bed and waters another.", "Make a copy: open the dashboard, tap the pencil, then the three dots and the raw configuration editor, and save the text.", "Put our card next to the old one and use both for a few days. Then hide the old card under Visibility in its settings, and delete it only when nobody misses it."], ["Geh die Seite Karte für Karte durch und frag dich: Lese ich hier einen Wert, drücke ich einen Knopf oder ändere ich eine Einstellung? Was niemand nutzt, kann weg.", "Schau, wer es schon kann: Pflanzen gehören zu Blattwächter, Gießen zu Wasserwächter, Luft zu Luftwächter, der Whirlpool zu Spawächter, Solaranlage, Batterie und Nachtverbrauch zu Stromwächter. Kameras oder Heizung bleiben, wie sie sind.", "Gib jeder Karte eine von vier Marken. Ersetzen: Unsere zeigt dasselbe und kann dasselbe. Einziehen: ein einzelner Sensor, der bei einer Zone oder Pflanzung unter weitere Sensoren passt. Entfernen: Er ist tot oder steht schon auf einer anderen Seite. Behalten: alles andere.", "Ein Panel für jedes Ding, um das du dich kümmerst. Eine Pflanze bekommt die Karte von Blattwächter mit den Reitern Pflanze, Wasser und Luft. Ein Garten mit mehreren Zonen bekommt das Panel von Wasserwächter, ein Raum die Karte von Luftwächter, ein Whirlpool die Karte von Spawächter.", "Prüfe die Knöpfe, bevor du etwas ersetzt. Kann die alte Karte etwas, das unsere nicht kann, dann behalte sie.", "Schau hinter die Knöpfe. Öffne die Automation und sieh nach, welchen Sensor sie liest. Manchmal misst eine in einem Beet und gießt ein anderes.", "Mach eine Kopie: Dashboard öffnen, auf den Stift tippen, dann auf die drei Punkte und den Raw-Konfigurationseditor, und den Text speichern.", "Leg unsere Karte neben die alte und nutze ein paar Tage beide. Blende die alte dann in ihren Einstellungen unter Sichtbarkeit aus, und lösche sie erst, wenn sie niemand vermisst."]],
    howQ: ["Switch between the guardians", "Zwischen den Wächtern wechseln"],
    how: [["The bar at the top shows every guardian that is installed. Tap one to open it.", "The small faces show how things stand there. An orange or red dot means: have a look.", "The language you pick in the bar counts for all guardians in this browser. Light and dark follow Home Assistant."], ["Die Leiste oben zeigt jeden Wächter, der installiert ist. Tippe auf einen, um ihn zu öffnen.", "Die kleinen Gesichter zeigen, wie es dort steht. Ein oranger oder roter Punkt heißt: Schau mal nach.", "Die Sprache, die du in der Leiste wählst, gilt für alle Wächter in diesem Browser. Hell und dunkel folgt Home Assistant."]],
  };
  const REPO = { blattwaechter: "blattwaechter", wasserwaechter: "wasserwaechter", luftwaechter: "luftwaechter-ha", spawaechter: "spawaechter", stromwaechter: "stromwaechter" };
  const RANK = { neutral: 0, unknown: 0, good: 1, fair: 2, poor: 3 };
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => "&#" + c.charCodeAt(0) + ";");
  const get = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const set = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* private window */ } };
  /* One language for all guardians: the choice in the bar, else the old choice of this app, else Home Assistant. */
  const lang = (hass, old) => { for (const v of [get("waechter-lang"), old && get(old)]) if (v === "de" || v === "en") return v; return /^de/.test(hass?.language || "") ? "de" : "en"; };
  const tx = (k, l) => TX[k][l === "de" ? 1 : 0];
  const own = () => new URLSearchParams(location.search).has("window");
  const face = (app, lv) => `/${app}_static/mascot/${RANK[lv] == null ? "unknown" : lv}.svg`;
  /* How things stand in each app, from the entities described in docs/FAMILY.md. */
  function levels(states) {
    const out = {}, up = (a, v) => { if (!(a in out) || RANK[v] > RANK[out[a]]) out[a] = v; };
    for (const s of Object.values(states || {})) {
      const a = s.attributes; if (!a) continue;
      if (a.guardian === "wasserwaechter") up("wasserwaechter", RANK[a.level] ? a.level : "good");
      else if (a.guardian === "spawaechter" || a.guardian === "stromwaechter") up(a.guardian, a.level in RANK ? a.level : "good");
      else if (a.guardian === "luftwaechter") up("luftwaechter", RANK[s.state] ? s.state : "unknown");
      else if (a.guardian === "blattwaechter") up("blattwaechter", s.state === "on" ? ((a.reasons || []).some((r) => r === "health_poor" || r === "soil_dry") ? "poor" : "fair") : "good");
      else if (a.planting && "judged_on" in a && RANK[s.state]) up("blattwaechter", s.state);
    }
    return out;
  }
  function open(path) { history.pushState(null, "", path); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); }
  /* Home Assistant scrolls the window; in its own window the page scrolls itself. */
  function top(host, smooth) { const o = { top: 0, behavior: smooth ? "smooth" : "auto" }; host.scrollTo(o); window.scrollTo(o); }
  function fonts(app) {
    if (typeof FontFace === "undefined" || !document.fonts || document.fonts.waechter) return; document.fonts.waechter = true;
    const L = "U+0000-00FF, U+2000-206F, U+20AC, U+2080-2089, U+2122", X = "U+0100-02BA, U+1E00-1EFF";
    for (const [n, f, w] of [["Figtree", "figtree", "300 900"], ["Gabarito", "gabarito", "400 900"]])
      for (const [p, r] of [["latin", L], ["latin-ext", X]]) document.fonts.add(new FontFace(n, `url(/${app}_static/fonts/${f}-${p}.woff2) format("woff2")`, { weight: w, unicodeRange: r, display: "swap" }));
  }
  /* The bar. opt: help(), lang(v), old (key of the old language choice). It redraws itself only when something changed. */
  class Bar {
    constructor(host, app, opt) {
      this.host = host; this.app = app; this.opt = opt; this.at = 0; fonts(app);
      this.el = document.createElement("header"); this.el.className = "fam";
      host.shadowRoot.addEventListener("click", (e) => { if (e.target.closest?.("[data-foot]")) opt.help(); });
      this.el.addEventListener("click", (e) => {
        const b = e.target.closest("[data-f]"); if (!b) return; const f = b.dataset.f;
        if (f === "menu") host.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }));
        else if (f === "help") opt.help();
        else if (f === "lang") { set("waechter-lang", b.dataset.v); opt.lang(b.dataset.v); this.draw(true); }
        else if (f === "go" && !(e.ctrlKey || e.metaKey || e.shiftKey || e.button)) { e.preventDefault(); if (b.dataset.v !== app) open(b.getAttribute("href")); else top(host, true); }
      });
    }
    set hass(h) { this._hass = h; this.host.dataset.app = this.app; this.host.classList.toggle("dark", Boolean(h.themes?.darkMode)); if (Date.now() - this.at > 2000) this.draw(); }
    level(v) { if (this.mine !== v) { this.mine = v; this.draw(); } }
    draw(force) {
      const h = this._hass; if (!h) return; this.at = Date.now();
      const l = lang(h, this.opt.old), lv = levels(h.states); if (this.mine) lv[this.app] = this.mine;
      const on = APPS.filter(([a]) => a === this.app || h.panels?.[a]), key = JSON.stringify([l, lv, on.map((x) => x[0]), own()]);
      if (!force && key === this.key) return; this.key = key; this.host.lang = l;
      this.el.innerHTML = `<div class="fin">${own() ? "" : `<button class="fb fmenu" id="side" data-f="menu" aria-label="${esc(tx("menu", l))}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>`}
        <nav class="${on.length > 3 ? "many" : ""}" aria-label="${esc(tx("bar", l))}">${on.map(([a, n]) => { const v = lv[a] || "neutral"; return `<a href="/${a}${own() ? "?window" : ""}" data-f="go" data-v="${a}" class="lv-${v}" ${a === this.app ? 'aria-current="page"' : ""} aria-label="${n}: ${esc(tx(v, l))}" title="${n}: ${esc(tx(v, l))}"><span class="ff"><img src="${face(a, v)}" alt="" width="28" height="38"></span><span class="fn">${n}</span></a>`; }).join("")}</nav>
        <div class="fseg" role="group" aria-label="${esc(tx("lang", l))}">${["en", "de"].map((v) => `<button data-f="lang" data-v="${v}" lang="${v}" aria-pressed="${v === l}" aria-label="${v === "en" ? "English" : "Deutsch"}">${v.toUpperCase()}</button>`).join("")}</div>
        <button class="fb" id="help" data-f="help" aria-label="${esc(tx("help", l))}" title="${esc(tx("help", l))}">?</button></div>`;
    }
  }
  const link = (u, t) => `<a href="${u}" target="_blank" rel="noopener noreferrer">${esc(t)}</a>`;
  /* The same last line on every page. */
  const foot = (app, l, version, extra = "") => `<footer class="ffoot">${extra}<button class="linkb" data-foot="help">${esc(tx("help", l))}</button>${link("https://github.com/DanStasiak/" + REPO[app], tx("src", l))}${link("https://buymeacoffee.com/dstasiak", tx("coffee", l))}${link("https://paypal.biz/DanStasiak", tx("paypal", l))}<span>${APPS.find((x) => x[0] === app)[1]} ${esc(version || "")}</span></footer>`;
  /* Colours: one recipe, one colour per guardian. The action colour and the status colours are the same everywhere. */
  const tokens = `:host{--display:"Gabarito","Avenir Next","Segoe UI",sans-serif;--body:"Figtree","Segoe UI",system-ui,sans-serif;--act:#BF3F0B;--actink:#fff;--good:#3B7A1C;--fair:#D99400;--poor:#D03B3B;--unk:#7A8594;--fairt:#985700;--poort:#B5302F;--goodt:#3B7A1C;--bg:#fff;--surface:#fff;--lift:0 1px 2px rgba(16,30,40,.06),0 10px 28px -12px rgba(16,30,40,.22)}
:host(.dark){--act:#FF9C66;--actink:#10281B;--good:#7DBB45;--fair:#E0A93B;--poor:#E06060;--unk:#8C97A4;--fairt:#F0B45A;--poort:#F08C86;--goodt:#A9DB62;--lift:0 1px 2px rgba(0,0,0,.3),0 12px 30px -14px rgba(0,0,0,.7);color-scheme:dark}
:host([data-app=blattwaechter]){--band:#0F3D27;--hi:#D4F07A;--soft:#BCD3BF;--tint:#EFF6DF;--line:#D5E1C6;--ink:#10281B;--muted:#526659}
:host([data-app=wasserwaechter]){--band:#0E3B5E;--hi:#9BDCFF;--soft:#B9D2E4;--tint:#E8F2FA;--line:#CBDDEA;--ink:#0F2535;--muted:#4F6475;--main:#1F87C9}
:host([data-app=luftwaechter]){--band:#38346B;--hi:#D9D0FF;--soft:#C8C5E6;--tint:#F0EEFB;--line:#D9D5EE;--ink:#1E1B3A;--muted:#5B5779;--main:#6250D6}
:host([data-app=spawaechter]){--band:#5A2145;--hi:#FFC7DC;--soft:#E8C6D6;--tint:#FBEEF4;--line:#EBD3DF;--ink:#2E1022;--muted:#735566;--main:#B93A78}
:host([data-app=stromwaechter]){--band:#4B3608;--hi:#FFD95A;--soft:#E3D3A6;--tint:#FBF3DC;--line:#E8DBB4;--ink:#2A1E04;--muted:#6B5B33;--main:#A66F00}
:host(.dark[data-app=blattwaechter]){--band:#0F3423;--bg:#0A1810;--surface:#11251A;--ink:#EAF4E3;--muted:#A3B8A7;--line:#2A4733;--tint:#1A3525}
:host(.dark[data-app=wasserwaechter]){--band:#0D3250;--bg:#081520;--surface:#0F2333;--ink:#E5F0F8;--muted:#9FB6C7;--line:#27455C;--tint:#183449;--main:#4BA9E6}
:host(.dark[data-app=luftwaechter]){--band:#2C2958;--bg:#100F1F;--surface:#1A1931;--ink:#ECEAF8;--muted:#ABA7C9;--line:#3B3862;--tint:#29264C;--main:#9A8DF0}
:host(.dark[data-app=spawaechter]){--band:#47193A;--bg:#190A13;--surface:#28121F;--ink:#F8E9F1;--muted:#C2A1B3;--line:#523044;--tint:#3A1C2E;--main:#E57BAE}
:host(.dark[data-app=stromwaechter]){--band:#3D2C07;--bg:#161005;--surface:#241B0A;--ink:#F8F0DA;--muted:#BFB08A;--line:#4D3E1C;--tint:#352910;--main:#F2BE3A}
.fam{position:sticky;top:env(safe-area-inset-top,0px);z-index:8;background:var(--band);color:#F6FAF2;font:500 16px/1.3 var(--body);padding:6px max(20px,env(safe-area-inset-right,0px)) 6px max(20px,env(safe-area-inset-left,0px));margin:0;display:block}
.fam,.fam *{box-sizing:border-box}.fam::before{content:"";position:absolute;left:0;right:0;bottom:100%;height:env(safe-area-inset-top,0px);background:var(--band)}:host(.own) .fam{top:0;padding-top:calc(env(safe-area-inset-top,0px) + 6px)}:host(.own) .fam::before{display:none}
.fam .fin{max-width:1180px;margin:0 auto;display:flex;align-items:center;gap:8px}.fam nav{display:flex;gap:4px;flex:1;min-width:0}
.fam a{display:flex;align-items:center;gap:8px;min-height:46px;padding:3px 14px 3px 8px;border-radius:14px;color:inherit;text-decoration:none;font:700 16px var(--display)}.fam a:hover{background:rgba(255,255,255,.08)}.fam a[aria-current]{background:rgba(255,255,255,.17)}
.fam .ff{position:relative;display:block;width:28px;height:38px;flex:none}.fam .ff img{width:28px;height:38px;object-fit:contain;display:block}.fam .lv-fair .ff::after,.fam .lv-poor .ff::after{content:"";position:absolute;right:-4px;top:0;width:10px;height:10px;border-radius:50%;border:2px solid var(--band);background:#F2B233}.fam .lv-poor .ff::after{background:#FF6B5E}
.fam button{font:700 14.7px var(--display);color:inherit;border:0;cursor:pointer;background:none}.fam .fb{width:44px;height:44px;border-radius:50%;background:rgba(255,255,255,.15);font-size:16.8px;flex:none;padding:0;display:grid;place-items:center}.fam .fb svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}.fam .fmenu{display:none;background:none}:host(.narrow) .fam .fmenu{display:grid}
.fam .fseg{display:flex;border-radius:22px;background:rgba(255,255,255,.12);padding:3px;flex:none}.fam .fseg button{min-width:38px;min-height:38px;border-radius:19px;padding:0 8px}.fam .fseg [aria-pressed=true]{background:var(--hi);color:#10281B}
.fam :focus-visible{outline:3px solid var(--hi);outline-offset:2px}
@media(max-width:700px){.fam{padding-inline:max(8px,env(safe-area-inset-left,0px)) max(8px,env(safe-area-inset-right,0px))}.fam .fin{gap:3px}.fam a{padding-inline:6px;gap:6px;font-size:15px}.fam .fb{width:40px;height:44px;border-radius:22px}.fam a:not([aria-current]) .fn{display:none}.fam nav{gap:2px}.fam .fseg button{min-width:40px}.fam .fseg [aria-pressed=true]{display:none}}
@media(max-width:384px){.fam .fn{display:none}}@media(max-width:460px){.fam nav.many .fn{display:none}}
@media print{.fam{display:none}}`;
  /* Header, cards, buttons, windows: the parts Wasserwächter and Luftwächter draw in the style of Blattwächter. */
  const parts = `:host{display:block;min-height:calc(100vh - env(safe-area-inset-top,0px) - env(safe-area-inset-bottom,0px));min-height:calc(100dvh - env(safe-area-inset-top,0px) - env(safe-area-inset-bottom,0px));background:var(--bg);color:var(--ink);font:16px/1.5 var(--body);--primary-background-color:var(--bg);--primary-text-color:var(--ink);--card-background-color:var(--surface);--secondary-background-color:var(--tint);--divider-color:var(--line);--primary-color:var(--main)}
:host(.own){position:fixed;inset:0;z-index:9;overflow:auto}*{box-sizing:border-box}[hidden]{display:none!important}button,input,select{font:inherit;color:inherit}button{cursor:pointer}:focus-visible{outline:3px solid var(--main);outline-offset:3px}.band :focus-visible{outline-color:var(--hi)}
.band{background:var(--band);color:#F6FAF2;padding:18px max(20px,env(safe-area-inset-right,0px)) 26px max(20px,env(safe-area-inset-left,0px))}.bin{max-width:1180px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;gap:16px 20px}.band .face{width:84px;height:110px;flex:none;object-fit:contain;filter:drop-shadow(0 6px 14px rgba(0,0,0,.35))}.band .ti{flex:1 1 260px;min-width:0}
.band h1{font:800 clamp(32px,5vw,49.6px)/1 var(--display);margin:0;overflow-wrap:anywhere}.band .tagl{font-size:17.6px;font-weight:500;color:var(--hi);margin:6px 0 0}.band .sub{font-size:14.7px;color:var(--soft);margin:5px 0 0}.band.slim .face{width:62px;height:82px}.band.slim h1{font-size:clamp(25.6px,4vw,36.8px)}
.tally{display:flex;flex-wrap:wrap;gap:8px;margin:0}.tally div{background:rgba(255,255,255,.1);border-radius:14px;padding:10px 16px;min-width:104px}.tally dt{font-size:13.1px;color:var(--soft)}.tally dd{margin:0;font:800 27.2px/1.1 var(--display);font-variant-numeric:tabular-nums;text-align:left}.tally dd small{font:600 13.6px var(--body);margin-left:4px;opacity:.85}.tally div{display:flex;flex-direction:column-reverse;justify-content:flex-end}
.wrap{max-width:1220px;margin:0 auto;padding:22px max(20px,env(safe-area-inset-right,0px)) 48px max(20px,env(safe-area-inset-left,0px))}
.wrap h2,.wrap h3,.dlg h2,.dlg h3,dialog h2,dialog h3{font-family:var(--display);font-weight:700;color:var(--ink);opacity:1}
.fbtn{border:0;border-radius:999px;min-height:44px;padding:8px 20px;font-weight:700;display:inline-flex;align-items:center;gap:8px;background:none;color:var(--act);box-shadow:inset 0 0 0 1.5px var(--act);white-space:nowrap}
.fupd{background:var(--band);padding:0 20px}.fupd:empty{display:none}.fupd>*{max-width:1180px;margin:0 auto}.ubar{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;background:var(--hi);color:#10281B;border-radius:14px;padding:10px 16px;font-weight:600}.ubar a{color:inherit}.ubar button{border:0;border-radius:999px;min-height:40px;padding:6px 18px;background:#10281B;color:#fff;font-weight:700;margin-left:auto}
.ffoot{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center;border-top:1px solid var(--line);margin-top:28px;padding-top:16px;font-size:14.4px;color:var(--muted)}.ffoot a{color:inherit}.linkb{border:0;background:none;padding:0;min-height:36px;color:var(--act);font-weight:600;text-decoration:underline;text-underline-offset:3px}
.sico{width:1.15em;height:1.15em;vertical-align:-.2em;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;flex:none}.sico.good{color:var(--goodt)}.sico.fair{color:var(--fairt)}.sico.poor{color:var(--poort)}
.tagl .fbad{margin-right:8px;vertical-align:2px}.fbad{display:inline-block;border-radius:999px;padding:3px 12px;font-size:13.1px;font-weight:700;color:#fff;white-space:nowrap}.fbad.b-good{background:#2F6E1B}.fbad.b-fair{background:#8F5600}.fbad.b-poor{background:#B5302F}.fbad.b-unknown,.fbad.b-neutral{background:#5E6A75}
@media(max-width:640px){.band{padding-top:12px;padding-bottom:20px}.bin{align-items:flex-start;gap:14px 16px}.band .face{width:64px;height:84px}.band.slim .face{width:52px;height:68px}.band h1{font-size:32px}.band .ti{flex-basis:200px}.tally{width:100%}.tally div{flex:1 1 0;min-width:0;padding:9px 11px}.tally dd{font-size:22.4px}.wrap,.band{padding-left:16px;padding-right:16px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}`;
  const I = (d, c = "") => `<svg class="sico ${c}" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
  const icon = {
    good: I('<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.7 2.7L16 9.8"/>', "good"), fair: I('<path d="M12 4 2.8 20h18.4z"/><path d="M12 10v4.5M12 17.3v.1"/>', "fair"), poor: I('<path d="M8.2 3h7.6L21 8.2v7.6L15.8 21H8.2L3 15.8V8.2z"/><path d="M12 7.5v5.2M12 16.3v.1"/>', "poor"), unknown: I('<circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.4 2.6c-.7.3-1 .8-1 1.6M12 16.6v.1"/>'),
    bell: I('<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15zM10 21h4"/>'), window: I('<rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M12 3v18M4 12h16"/>'), lock: I('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'), clock: I('<circle cx="12" cy="13" r="8"/><path d="M12 8.5V13l3 2M9.5 2.5h5"/>'), drop: I('<path d="M12 3c4 5 6 7.8 6 11a6 6 0 0 1-12 0c0-3.2 2-6 6-11z"/>'), leaf: I('<path d="M5 19C4 10 10 5 20 4c0 10-5 16-13 14M5 21c1-5 4-8 8-10"/>'),
  };
  /* A plant in its growth stage, drawn on 120 x 80 with the soil at the bottom. */
  const STAGES = { seedling: ["Seedling", "Keimling"], young: ["Young plant", "Jungpflanze"], stretch: ["Stretching", "Streckung"], flower: ["Flowering", "Blüte"], bud: ["Buds, fruit", "Knospen, Früchte"], ripe: ["Ready to harvest", "Erntereif"] };
  function plant(stage) {
    const G = "#6DB33F", D = "#4E8F2B", s = STAGES[stage] ? stage : "young";
    const leaf = (x, y, dx, dy, w, c = G) => { const mx = x + dx * .5, my = y + dy * .5, n = Math.hypot(dx, dy) || 1, ox = (-dy / n) * w, oy = (dx / n) * w; return `<path d="M${x} ${y}Q${(mx + ox).toFixed(1)} ${(my + oy).toFixed(1)} ${x + dx} ${y + dy}Q${(mx - ox).toFixed(1)} ${(my - oy).toFixed(1)} ${x} ${y}z" fill="${c}" stroke="${D}" stroke-width="1"/>`; };
    const pair = (y, l, up, w, c) => leaf(60, y, -l, -up, w, c) + leaf(60, y, l, -up, w, c), stem = (y, w) => `<path d="M60 80Q58 ${(80 + y) / 2} 60 ${y}" stroke="${D}" stroke-width="${w}" fill="none" stroke-linecap="round"/>`;
    const twig = (y, x, t) => `<path d="M60 ${y}Q${(60 + x) / 2} ${y - 3} ${x} ${t}" stroke="${D}" stroke-width="2" fill="none" stroke-linecap="round"/>`;
    const bloom = (x, y, r) => [0, 72, 144, 216, 288].map((a) => `<ellipse cx="${x}" cy="${y - r}" rx="${r * .62}" ry="${r * .9}" fill="#fff" stroke="#E3A9C4" stroke-width=".7" transform="rotate(${a} ${x} ${y})"/>`).join("") + `<circle cx="${x}" cy="${y}" r="${r * .55}" fill="#F2B233"/>`;
    const bud = (x, y, r, a, b) => `<path d="M${x} ${y - r * 1.5}C${x + r * 1.25} ${y - r * .7} ${x + r} ${y + r} ${x} ${y + r}C${x - r} ${y + r} ${x - r * 1.25} ${y - r * .7} ${x} ${y - r * 1.5}z" fill="${a}" stroke="${b}" stroke-width="1"/><path d="M${x - r * .7} ${y}Q${x} ${y + r * .55} ${x + r * .7} ${y}M${x - r * .55} ${y - r * .55}Q${x} ${y} ${x + r * .55} ${y - r * .55}" stroke="${b}" stroke-width=".8" fill="none"/>`;
    const body = pair(66, 27, 3, 8) + pair(52, 29, 9, 9) + pair(37, 23, 9, 8) + twig(58, 36, 40) + twig(58, 84, 40), tips = [[60, 15, 1], [36, 36, .8], [84, 36, .8], [45, 25, .7], [75, 25, .7]];
    const all = {
      seedling: () => stem(60, 2.4) + pair(61, 13, 5, 6, "#8CCB4E") + leaf(60, 60, -5, -9, 3.4) + leaf(60, 60, 5, -9, 3.4),
      young: () => stem(38, 3) + pair(66, 20, 5, 7) + pair(53, 21, 9, 7.5) + leaf(60, 40, -10, -14, 5) + leaf(60, 40, 10, -14, 5) + leaf(60, 40, 0, -17, 5),
      stretch: () => stem(14, 3) + pair(68, 20, 5, 6) + pair(53, 23, 9, 6) + pair(38, 20, 10, 5.5) + pair(25, 14, 9, 4.5) + leaf(60, 16, 0, -14, 4),
      flower: () => stem(20, 3.2) + body + tips.map(([x, y, k]) => bloom(x, y, 5.2 * k)).join(""),
      bud: () => stem(20, 3.4) + body + tips.map(([x, y, k]) => bud(x, y, 7 * k, "#A9CF5B", "#5E8F2C")).join(""),
      ripe: () => stem(20, 3.6) + pair(66, 27, 0, 8, "#A8BE45") + pair(52, 29, 7, 9) + pair(37, 23, 8, 8) + twig(58, 36, 40) + twig(58, 84, 40) + tips.map(([x, y, k]) => bud(x, y, 9.4 * k, "#E98A3A", "#A9501B")).join("") + '<path d="M100 12v9M95.500 16.500h9M18 22v7M14.500 25.500h7" stroke="#F2B233" stroke-width="1.8" stroke-linecap="round"/>',
    };
    return `<g>${all[s]()}</g>`;
  }
  /* All stages in a row; the one the plant is in stands out. */
  function strip(stage, l) {
    const ks = Object.keys(STAGES), at = ks.indexOf(stage); if (at < 0) return ""; const n = (k) => STAGES[k][l === "de" ? 1 : 0];
    return `<div role="img" aria-label="${esc(n(stage))} (${at + 1}/${ks.length})" style="text-align:center"><div style="display:flex;align-items:flex-end;gap:2px">${ks.map((k, i) => `<div style="flex:${i === at ? 2.1 : 1} 1 0;min-width:0;${i === at ? "" : `opacity:${i < at ? .75 : .32};`}${i > at ? "filter:grayscale(.8);" : ""}"><svg viewBox="14 0 92 82" style="display:block;width:100%;max-height:120px" aria-hidden="true">${plant(k)}<path d="M20 81h80" stroke="#8A5A3C" stroke-width="3" stroke-linecap="round"/></svg></div>`).join("")}</div><div style="display:flex;gap:4px;margin-top:7px">${ks.map((k, i) => `<i style="flex:${i === at ? 2.1 : 1};height:5px;border-radius:3px;background:${i <= at ? "var(--good,#5C9C31)" : "var(--line,#D5E1C6)"};opacity:${i < at ? .5 : 1}"></i>`).join("")}</div><b style="display:block;margin-top:7px;font:700 17px var(--display,inherit)">${esc(n(stage))}</b></div>`;
  }
  return { STAGES, plant, strip, Bar, lang, levels, open, top, own, face, foot, tokens, parts, icon, tx, esc, set, TX, rank: RANK };
})();
/* family:end */

/* Links to stored photos. An <img> cannot send a login, so Home Assistant signs the links: they belong to this login and
   end after a day. One store for the page and all cards of this tab. A restart of Home Assistant ends all links at once. */
const PHOTOS = {
  links: new Map(), seen: new WeakSet(), round: 0,
  /* The link, or nothing if there is none that is still good. Never an unsigned one: Home Assistant would count it as a failed login. */
  src(id) { const x = this.links.get(id); return x && x.until > Date.now() ? x.url : ""; },
  /* All photo ids that are mentioned anywhere in these records. */
  ids(data) { return [...new Set(JSON.stringify(data ?? "").match(/\b[0-9a-f]{32}\b/g) || [])]; },
  watch(hass) { const c = hass.connection; if (this.seen.has(c)) return; this.seen.add(c); c.addEventListener?.("ready", () => this.links.clear()); },
  /* Resolves when every id has a link that is good for at least half its life. */
  async sign(hass, ids) {
    this.watch(hass);
    const need = ids.filter((id) => !(this.links.get(id)?.renew > Date.now()));
    for (let i = 0; i < need.length; i += 500) {
      const at = Date.now(), r = await hass.callWS({ type: "blattwaechter/sign_photos", ids: need.slice(i, i + 500) }), life = r.expires_in * 1000;
      for (const [id, url] of Object.entries(r.urls)) this.links.set(id, { url, renew: at + life / 2, until: at + life - 60000 });
    }
    if (need.length) this.round++;
  },
  fresh(ids) { return ids.every((id) => this.links.get(id)?.renew > Date.now()); },
};

class BlattwaechterPanel extends HTMLElement {
  set hass(hass) {
    const old = this._hass;
    this._hass = hass;
    if (this._bar) this._bar.hass = hass;
    if (!this._bridge) return;
    if (old?.themes !== hass.themes) {
      this._bridge.dark = Boolean(hass.themes?.darkMode);
      this._bridge.onTheme?.();
    }
    if (old?.states !== hass.states) this._bridge.onStates?.();
  }

  set narrow(narrow) {
    this._narrow = narrow;
    this._layout();
  }

  set panel(panel) {
    this._panel = panel;
  }

  connectedCallback() {
    if (!this._frame) this._build();
  }

  disconnectedCallback() {
    for (const stop of this._stops ?? []) stop.then((f) => f()).catch(() => {});
    this._stops = [];
    this._frame?.remove();
    this._frame = this._bridge = undefined;
  }

  _build() {
    const own = new URLSearchParams(location.search).has("window");
    const root = this.shadowRoot ?? this.attachShadow({ mode: "open" });
    root.innerHTML = `<style>${FAM.tokens}
      /* Home Assistant already keeps clear of the notch and the home bar around a panel. */
      :host { display: flex; flex-direction: column; height: calc(100vh - env(safe-area-inset-top, 0px) - env(safe-area-inset-bottom, 0px)); height: calc(100dvh - env(safe-area-inset-top, 0px) - env(safe-area-inset-bottom, 0px)); background: var(--bg); }
      :host(.own) { position: fixed; inset: 0; z-index: 9; height: auto; }
      iframe { flex: 1; border: 0; width: 100%; }
    </style>`;
    this._bar = this._bar ?? new FAM.Bar(this, "blattwaechter", {
      old: "bw-lang", help: () => this._bridge?.onHelp?.(), lang: (v) => this._bridge?.onLang?.(v),
    });
    this._bar.hass = this._hass;
    this._bar.draw(true);
    root.append(this._bar.el);
    this.classList.toggle("own", own);

    const version = this._panel?.config?.version ?? "0";
    const hass = () => this._hass;
    this._stops = [];
    this._bridge = {
      version,
      ownWindow: own,
      lang: FAM.lang(hass(), "bw-lang"),
      level: (v) => this._bar.level(v),
      stages: FAM.STAGES, strip: (stage, l) => FAM.strip(stage, l),
      currency: hass().config?.currency || "EUR",
      dark: Boolean(hass().themes?.darkMode),
      ws: (msg) => hass().callWS(msg),
      subscribe: (cb, msg) => {
        const stop = hass().connection.subscribeMessage(cb, msg);
        this._stops.push(stop);
        return stop;
      },
      photos: { round: () => PHOTOS.round, src: (id) => PHOTOS.src(id), ids: (data) => PHOTOS.ids(data), fresh: (ids) => PHOTOS.fresh(ids), sign: (ids) => PHOTOS.sign(hass(), ids) },
      fetch: (path, options) => hass().fetchWithAuth(path, options),
      states: () => hass().states,
      areas: () => Object.values(hass().areas || {}).map((a) => [a.area_id, a.name]),
      moreInfo: (entityId) =>
        this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId } })),
      open: (path) => {
        history.pushState(null, "", path);
        window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
      },
      reload: () => location.reload(),
      call: (domain, service, data) => hass().callService(domain, service, data),
      openWindow: () => window.open(`${location.pathname}?window`, "blattwaechter", "popup,width=1280,height=900"),
    };
    this._frame = document.createElement("iframe");
    this._frame.title = "Blattwächter";
    this._frame.bridge = this._bridge;
    /* A card on a dashboard links to one planting: hand its name on to the page. */
    this._frame.src = `/blattwaechter_static/app.html?v=${version}${/^#[a-z0-9-]+(\.[a-z0-9]+)?$/.test(location.hash) ? location.hash : ""}`;
    root.append(this._frame);
    this._layout();
  }

  _layout() {
    this.classList.toggle("narrow", Boolean(this._narrow));
  }
}
if (!customElements.get("blattwaechter-panel")) customElements.define("blattwaechter-panel", BlattwaechterPanel);
export { FAM, PHOTOS };
