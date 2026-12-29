/* Blattwächter: the card for dashboards. The shared look comes from panel.js, and only when a dashboard really shows this card.
     type: custom:blattwaechter-card
     planting: tomato.g1   # id or name of the planting; left out: all running plantings in short
     title: Grow tent      # heading of the short list
     picture: false        # hide the pictures
     stage: false          # hide the drawing of the growth stage
     climate: false        # hide the live values
     devices: false        # hide lamps, fans and other devices
     verdict: false        # hide the verdict of the AI
     family: false         # hide water and air from the other guardians
     tabs: false           # no tabs for water and air (they need the cards of Wasserwächter and Luftwächter)
     language: de          # de or en; left out: as in the app */
const VER = new URL(import.meta.url).search, PANEL = `/blattwaechter_static/panel.js${VER}`;
const DAY = 86400000;
const T = {
  tPlant: ["Plant", "Pflanze"], tWater: ["Water", "Wasser"], tAir: ["Air", "Luft"], tabs: ["Views", "Ansichten"],
  loading: ["Loading …", "Wird geladen …"], gone: ["Blattwächter does not answer. Trying again.", "Blattwächter antwortet nicht. Neuer Versuch läuft."], admin: ["Only administrators may see the plants of this house.", "Nur Administratoren dürfen die Pflanzen dieses Hauses sehen."],
  missing: ["There is no running planting called “{a}”.", "Es gibt keine laufende Pflanzung namens „{a}“."], empty: ["Nothing is growing right now.", "Gerade wächst nichts."], open: ["Open Blattwächter", "Blattwächter öffnen"],
  day: ["Day {a}", "Tag {a}"], flower: ["Flower day", "Blütetag"], harvest: ["Harvest in", "Ernte in"], days: ["{a} days", "{a} Tagen"], harvestNow: ["Harvest", "Ernte"], now: ["now, {a} days left", "jetzt, noch {a} Tage"], past: ["{a} days late", "{a} Tage drüber"], since: ["since {a}", "seit {a}"],
  live: ["Live", "Live"], photo: ["Last photo", "Letztes Foto"], video: ["Time-lapse", "Zeitraffer"], noPic: ["The camera gives no picture.", "Die Kamera liefert kein Bild."], pics: ["Picture", "Bild"],
  good: ["Healthy", "Gesund"], fair: ["Keep an eye on it", "Im Auge behalten"], poor: ["Needs help", "Braucht Hilfe"], unknown: ["No fresh verdict", "Kein frisches Urteil"],
  byAi: ["Judged by AI", "Von KI beurteilt"], byMe: ["Judged by you", "Von dir beurteilt"], next: ["Next step", "Nächster Schritt"], more: ["Show all", "Alles zeigen"], less: ["Show less", "Weniger zeigen"], ask: ["Ask the AI", "KI fragen"], asking: ["The AI is looking at your plant …", "Die KI sieht sich deine Pflanze an …"], asked: ["The AI has looked at your plant.", "Die KI hat sich deine Pflanze angesehen."], failed: ["The AI did not answer. Open Blattwächter to see why.", "Die KI hat nicht geantwortet. Öffne Blattwächter, dort steht der Grund."],
  climate: ["Climate now", "Klima jetzt"], goal: ["goal {a}", "Ziel {a}"], h48: ["Lines: the last 48 hours. Tap a value for its history.", "Linien: die letzten 48 Stunden. Tippe auf einen Wert für den Verlauf."], devices: ["Lamps, fans and other devices", "Lampen, Lüfter und andere Geräte"],
  feed: ["Feeding", "Düngen"], fed: ["Last feed", "Zuletzt gedüngt"], dueIn: ["due in {a} days", "fällig in {a} Tagen"], due1: ["due tomorrow", "morgen fällig"], due0: ["due today", "heute fällig"], late1: ["overdue by 1 day", "seit 1 Tag überfällig"], late: ["overdue by {a} days", "seit {a} Tagen überfällig"],
  water: ["Water", "Wasser"], air: ["Air in the room", "Luft im Raum"], needs: ["needs water in about {a}", "braucht in etwa {a} Wasser"], wOk: ["no warnings", "keine Warnungen"], wRest: ["harvested, the guard is quiet", "geerntet, der Wächter ist still"], wWarn: ["Wasserwächter has a warning", "Wasserwächter hat eine Warnung"], dUnit: ["{a} days", "{a} Tagen"],
  log: ["Newest log entry", "Neuester Eintrag"], phases: ["So far", "Bisher"], today: ["today", "heute"],
  c_temp: ["Air temperature", "Lufttemperatur"], c_hum: ["Air humidity", "Luftfeuchte"], c_vpd: ["VPD", "VPD"], c_moist: ["Soil moisture", "Bodenfeuchte"], c_co2: ["CO₂", "CO₂"], c_light: ["Light", "Licht"], c_tank: ["Water tank", "Wassertank"], c_soil: ["Soil temperature", "Bodentemperatur"], c_ec: ["Soil conductivity", "Leitfähigkeit"], c_dtemp: ["Drying: temperature", "Trocknung: Temperatur"], c_dhum: ["Drying: humidity", "Trocknung: Feuchte"],
  r_soil_dry: ["The soil is too dry.", "Der Boden ist zu trocken."], r_too_wet: ["The soil has been wet for long, and the plant does not look well.", "Der Boden ist schon lange nass, und der Pflanze geht es nicht gut."], r_drying_humid: ["Too humid for drying.", "Zu feucht zum Trocknen."], r_no_picture: ["The daily check got no picture from the camera.", "Die tägliche Prüfung bekam kein Bild von der Kamera."],
  low: ["{a} is below your range.", "{a} liegt unter deinem Bereich."], high: ["{a} is above your range.", "{a} liegt über deinem Bereich."],
};
/* The usual words for a status and a phase. Everything else is shown as it was written. */
const WORDS = { Growing: "Wachstum", Harvested: "Geerntet", Drying: "Trocknung", Storage: "Lagerung", "Re-veg": "Re-Veg", Flowering: "Blüte", Vegetative: "Wachstum", Seedling: "Keimling", Germination: "Keimung" };
const CLIMATE = [["temp", "air"], ["hum", "hum"], ["vpd", "vpd"], ["moist", "moist"], ["co2"], ["light", "light"], ["tank"], ["soil", "soil"], ["ec", "ec"], ["dtemp"], ["dhum"]];
const obj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : {}), arr = (v) => (Array.isArray(v) ? v : []), num = (v) => (typeof v === "number" && isFinite(v) ? v : null);
const dms = (iso) => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || "")); return m ? new Date(+m[1], m[2] - 1, +m[3]).getTime() : null; };
const midnight = () => { const d = new Date(); return new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime(); };
const blob = (p, src) => { const u = String(obj(p).url || ""), id = (/^\/_blob\/([0-9a-f]{32})$/.exec(u) || [0, String(obj(p).id || "")])[1]; return /^https:\/\//.test(u) ? u : /^[0-9a-f]{32}$/.test(id) ? src(id) : ""; };

const CSS = `:host{display:block;min-height:0!important;background:none!important}.shell{container-type:inline-size;background:var(--surface);color:var(--ink);border-radius:var(--ha-card-border-radius,18px);box-shadow:inset 0 0 0 1px var(--line);overflow:hidden;font:16px/1.45 var(--body)}
.shell :focus-visible{outline:3px solid var(--good);outline-offset:2px}.shell p{margin:0}.muted{color:var(--muted)}.sm{font-size:14.4px}
.top{display:flex;align-items:center;gap:14px;background:var(--band);color:#F6FAF2;padding:12px 16px}.top .face{width:46px;height:60px;object-fit:contain;flex:none}.top>div{flex:1;min-width:0}.top .nm{border:0;background:none;color:inherit;padding:0;text-align:left;font:800 22px/1.15 var(--display);overflow-wrap:anywhere}.top .nm:hover{text-decoration:underline}.top p{margin-top:4px;font-size:14.7px;color:var(--soft)}.top :focus-visible{outline-color:var(--hi)}.top .fbad{flex:none}
.pic{position:relative;background:#0A1810;aspect-ratio:16/9}.pic img,.pic video{width:100%;height:100%;object-fit:cover;display:block}.pic .none{position:absolute;inset:0;display:grid;place-items:center;color:#BCD3BF;padding:16px;text-align:center}.pic .big{position:absolute;left:12px;top:10px;font:800 24px/1 var(--display);color:#fff;background:rgba(10,24,16,.72);border-radius:12px;padding:8px 12px;pointer-events:none}
.seg{display:flex;gap:4px;position:absolute;right:10px;top:10px;background:rgba(10,24,16,.72);border-radius:22px;padding:3px}.seg button{border:0;background:none;color:#fff;min-height:38px;padding:0 13px;border-radius:19px;font:700 14.4px var(--display)}.seg [aria-pressed=true]{background:var(--hi);color:#10281B}
.in{padding:14px 16px 16px;display:grid;grid-template-columns:minmax(0,1fr);gap:16px}.in h2{font:700 18px/1.2 var(--display);margin:0}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(104px,1fr));gap:8px;margin:0}.figs div{background:var(--tint);border-radius:14px;padding:9px 12px;display:flex;flex-direction:column-reverse;justify-content:flex-end}.figs dt{font-size:13.6px;color:var(--muted)}.figs dd{margin:0;font:800 23px/1.15 var(--display)}
.tl{display:flex;height:12px;border-radius:6px;overflow:hidden;background:var(--line);gap:2px}.tl i{display:block}.lg{display:flex;flex-wrap:wrap;gap:4px 14px;margin-top:8px;font-size:13.6px;color:var(--muted)}.lg i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px}
.warn{display:grid;gap:6px;margin:0;padding:0;list-style:none}.warn li{background:color-mix(in srgb,var(--fair) 16%,transparent);border-radius:12px;padding:9px 12px;font-weight:600;display:flex;gap:9px;align-items:flex-start}.warn .sico{margin-top:3px}
.ver{border-left:4px solid var(--unk);padding-left:13px;display:grid;gap:6px}.ver.good{border-color:var(--good)}.ver.fair{border-color:var(--fair)}.ver.poor{border-color:var(--poor)}.ver .cl{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}.lk{border:0;background:none;padding:4px 0;min-height:32px;color:var(--act);font:600 14.4px var(--body);text-decoration:underline;text-underline-offset:3px;justify-self:start}
.vals{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:8px;margin-top:10px}.val{position:relative;overflow:hidden;border:0;text-align:left;background:var(--tint);color:var(--ink);border-radius:14px;padding:9px 12px 26px;font:inherit;display:flex;flex-direction:column;justify-content:flex-start;min-height:84px}.val.flat{padding-bottom:9px;min-height:0}.val span{display:block;font-size:13.6px;color:var(--muted);line-height:1.25}.val b{display:block;font:800 20px/1.25 var(--display)}.val small{font-size:12.8px;color:var(--muted)}.val:hover{box-shadow:inset 0 0 0 1.5px var(--good)}.val.off{box-shadow:inset 0 0 0 2px var(--fair)}.val.off small{color:var(--fairt);font-weight:700}.val svg.sp{position:absolute;left:0;right:0;bottom:0;width:100%;height:24px}
.rows{display:grid}.row{display:flex;align-items:center;gap:12px;width:100%;border:0;border-top:1px solid var(--line);background:none;color:inherit;font:inherit;padding:10px 0;text-align:left}.row:first-child{border:0}.row img{width:26px;height:35px;object-fit:contain}.row .ic{flex:none;width:26px;text-align:center;color:var(--good)}.row span{flex:1;min-width:0}.row b{display:block;font:700 16px var(--display)}.row small{color:var(--muted);font-size:14.4px}.row.late small{color:var(--poort);font-weight:700}button.row:hover b{text-decoration:underline}.row .th{width:64px;height:48px;border-radius:10px;object-fit:cover}.row em{font:800 18px var(--display);font-style:normal}
.dev{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.dev button{border:0;border-radius:999px;background:var(--tint);color:var(--ink);min-height:40px;padding:7px 14px;font:500 14.4px var(--body);text-align:left}.dev button:hover{box-shadow:inset 0 0 0 1.5px var(--good)}
.acts{display:flex;flex-wrap:wrap;gap:8px}.acts button{flex:1 1 auto;min-height:46px;border-radius:999px;border:0;padding:8px 20px;font:700 16px var(--body);background:none;color:var(--act);box-shadow:inset 0 0 0 1.5px var(--act)}.acts .go{background:var(--act);color:var(--actink);box-shadow:none}.acts button:disabled{opacity:.6}.note{background:var(--tint);border-radius:12px;padding:10px 14px}.box{padding:18px 16px;color:var(--muted)}
.tabs{display:flex;gap:4px;background:var(--band);padding:7px 9px;border-bottom:1px solid rgba(255,255,255,.14)}.tabs button{flex:1 1 0;min-width:0;display:flex;align-items:center;justify-content:center;gap:8px;border:0;background:none;color:#F6FAF2;border-radius:14px;min-height:46px;padding:3px 8px;font:700 16px var(--display)}.tabs button:hover{background:rgba(255,255,255,.08)}.tabs [aria-selected=true]{background:rgba(255,255,255,.18)}.tabs img{width:26px;height:35px;object-fit:contain}.tabs :focus-visible{outline-color:var(--hi)}.tabs .d{width:10px;height:10px;border-radius:50%;background:#F2B233;flex:none}.tabs .d.poor{background:#FF6B5E}.side{--ha-card-border-radius:0px;display:grid;gap:0}
@container(max-width:360px){.top .fbad{display:none}.top .nm{font-size:19px}.seg button{padding:0 9px;font-size:13.6px}.pic .big{font-size:19px;top:auto;bottom:10px}}`;
const COL = ["#7DBB45", "#3E8E7E", "#D99400", "#B56BB0", "#C7573F"];

let ready;
const load = () => (ready ||= import(PANEL).then(({ FAM, PHOTOS }) => {
  const esc = FAM.esc;
  class View extends HTMLElement {
    constructor() {
      super(); this._c = {};
      const r = this.attachShadow({ mode: "open" }); r.innerHTML = `<style>${FAM.tokens}${FAM.parts}${CSS}</style><div class="shell"><div id="t"></div><div id="m"></div><div id="water" class="side" hidden></div><div id="air" class="side" hidden></div></div>`; this._m = r.getElementById("m"); this._tb = "plant"; this._side = {};
      new FAM.Bar(this, "blattwaechter", { help() {}, lang() {} }); /* brings the fonts along */
      r.addEventListener("click", (e) => this._click(e));
      r.addEventListener("keydown", (e) => { if (e.target.role !== "tab" && e.target.getAttribute?.("role") !== "tab") return; const l = [...r.querySelectorAll("[role=tab]")], i = l.indexOf(e.target), n = { ArrowRight: i + 1, ArrowLeft: i - 1 }[e.key]; if (n == null) return; e.preventDefault(); const b = l[(n + l.length) % l.length]; b.click(); r.querySelector(`[role=tab][data-id="${b.dataset.id}"]`)?.focus(); });
      this._m.addEventListener("error", (e) => { if (e.target.id === "live") { this._dead = Date.now(); this._draw(true); } }, true);
    }
    set config(c) { this._c = c || {}; this._draw(true); }
    set hass(h) { const old = this._h; this._h = h; for (const l of Object.values(this._side)) for (const c of l.els) c.hass = h; this.dataset.app = "blattwaechter"; this.classList.toggle("dark", Boolean(h.themes?.darkMode)); if (!old) this._connect(); if (old?.states !== h.states || old?.themes !== h.themes) this._soon(); }
    connectedCallback() { this._clock = setInterval(() => { if (this._new) this._sign(); this._draw(); }, 30000); if (this._h) this._connect(); }
    disconnectedCallback() { clearInterval(this._clock); clearTimeout(this._rest); clearTimeout(this._wait); this._rest = this._wait = null; this._sub?.then((f) => f()).catch(() => {}); this._sub = null; }
    _connect() {
      if (this._sub || this._rest || !this.isConnected) return;
      const again = (s) => { if (this._sub !== s) return; this._sub = null; this._rest = setTimeout(() => { this._rest = null; this._connect(); }, 15000); this._draw(true); };
      const s = this._sub = this._h.connection.subscribeMessage((ev) => { this._err = null; this._new = ev.plantings; this._sign(); }, { type: "blattwaechter/plantings" });
      s.catch((e) => { this._err = e?.code === "unauthorized" ? "admin" : "gone"; again(s); });
      this._h.callWS({ type: "blattwaechter/info" }).then((i) => { this._info = i; this._draw(true); }, () => {});
    }
    /* Show new records when their photos have a signed link. Also renews the links of a card that stays open. */
    _sign() {
      const l = this._new, ids = PHOTOS.ids(arr(l).map((p) => [obj(p).photo, obj(p).video])), show = () => { if (l !== this._new) return; this._all = l; this._draw(true); };
      if (PHOTOS.fresh(ids)) { if (this._all !== l) show(); } else PHOTOS.sign(this._h, ids).then(show, show);
    }
    _soon() { if (!this._wait) this._wait = setTimeout(() => { this._wait = null; this._draw(); }, 700); }
    get _l() { const l = this._c.language; return l === "de" || l === "en" ? l : FAM.lang(this._h, "bw-lang"); }
    t(k, a) { return T[k][this._l === "de" ? 1 : 0].replace("{a}", a ?? ""); }
    n(v, d) { return Number(v).toLocaleString(this._l, { minimumFractionDigits: d, maximumFractionDigits: d }); }
    day(ms, y) { return new Date(ms).toLocaleDateString(this._l, { day: "numeric", month: "short", ...(y ? { year: "numeric" } : {}) }); }
    /* A text of the planting: in German if a translation is stored with the plant. */
    w(p, s) { s = String(s ?? ""); return this._l === "de" ? obj(p.words)[s]?.de || WORDS[s] || s : s; }
    _st(id) { return id ? this._h.states[id] : undefined; }
    _find(x) { const q = String(x).trim().toLowerCase(); return arr(this._all).find((p) => p.key === q) || arr(this._all).find((p) => [p.title, p.name].some((n) => String(n || "").toLowerCase() === q)); }
    /* What the attention entity of this planting says: reasons, room, water. */
    _fam(p) { const k = "blattwaechter|" + p.key; if (this._fk !== k || !this._st(this._fid)) { this._fk = k; this._fid = Object.keys(this._h.states).find((i) => i.startsWith("binary_sensor.") && this._h.states[i].attributes.guardian === "blattwaechter" && this._h.states[i].attributes.planting === p.key); } return obj(this._st(this._fid)?.attributes); }
    _goal(p, k) { const r = obj(obj(p.ranges)[k]); let lo = num(r.lo), hi = num(r.hi); if (k === "moist") lo = this._line(p) || null; if (k === "dhum" && hi == null && p.phase === "drying") hi = 65; return { lo, hi }; }
    _line(p) { const e = obj(p.entities); return num(e.waterLine) || num(arr(this._fam(p).water).find((z) => e.moist && z.probe === e.moist)?.start) || 0; }
    _off(g, s) { const v = s && s.state !== "" ? Number(s.state) : NaN; return isFinite(v) && ((g.lo != null && v < g.lo) || (g.hi != null && v > g.hi)); }
    _goalT(g) { const f = (v) => this.n(v, v % 1 ? 1 : 0); return g.lo != null && g.hi != null ? f(g.lo) + "–" + f(g.hi) : g.lo != null ? "≥ " + f(g.lo) : g.hi != null ? "≤ " + f(g.hi) : ""; }
    _val(s) {
      const v = s.state, f = Number(v), u = s.attributes.unit_of_measurement;
      if (v === "unavailable" || v === "unknown") return "–";
      if (v !== "" && isFinite(f)) return this.n(f, u === "kPa" ? 2 : Math.abs(f) >= 100 || f === Math.round(f) ? 0 : 1) + (u ? (u === "%" && this._l === "en" ? "%" : " " + u) : "");
      return this._h.formatEntityState ? this._h.formatEntityState(s) : v;
    }
    _health(p) { const q = obj(p.health), d = dms(q.date), age = d == null ? null : Math.round((midnight() - d) / DAY); if (!["good", "fair", "poor"].includes(q.level)) return null; return { ...q, d, old: age != null && age > 3 }; }
    _due(p) {
      const f = p.feed, every = num(obj(p.carePlan).everyDays), d = dms(f?.date); if (d == null) return null;
      const n = every > 0 && p.phase === "growing" ? every - Math.round((midnight() - d) / DAY) : null;
      return { d, n, late: n != null && n < 0, text: n == null ? "" : n > 1 ? this.t("dueIn", n) : n === 1 ? this.t("due1") : n === 0 ? this.t("due0") : n === -1 ? this.t("late1") : this.t("late", -n) };
    }
    _dayNo(iso) { const d = dms(iso); return d == null ? null : Math.round((midnight() - d) / DAY) + 1; }
    /* The same worries as in the app: the worst one decides the face. */
    _level(p) {
      const rank = { good: 1, fair: 2, poor: 3 }; let lv = "good"; const up = (v) => { if (rank[v] > rank[lv]) lv = v; };
      const h = this._health(p), a = this._fam(p), due = this._due(p), rs = arr(a.reasons);
      if (h && !h.old) up(h.level); if (due?.late) up("poor"); else if (due?.n === 0) up("fair");
      if (rs.includes("soil_dry") || rs.includes("too_wet")) up("poor"); else if (rs.length) up("fair");
      for (const z of arr(a.water)) if (arr(z.reasons).length) up(z.level);
      return lv;
    }
    _warns(p) {
      const out = [];
      for (const r of arr(this._fam(p).reasons)) {
        const m = /^(temp|hum|vpd|tank)_(low|high)$/.exec(r);
        if (m) out.push(this.t(m[2], this.t("c_" + m[1]))); else if (T["r_" + r]) out.push(this.t("r_" + r));
      }
      return out;
    }
    _until(iso) { const h = Math.max(1, Math.round((Date.parse(iso) - Date.now()) / 3600000)), d = Math.round(h / 12) / 2; return h < 36 ? h + " h" : this.t("dUnit", this.n(d, d % 1 ? 1 : 0)); }
    /* 48 hours of a value as a small line. The data is asked for once in 15 minutes. */
    _series(p) {
      if (this._sk === p.key && Date.now() - this._sat < 900000) return this._sd;
      if (this._sk !== p.key) this._sd = null;
      this._sk = p.key; this._sat = Date.now();
      this._h.callWS({ type: "blattwaechter/series", planting: p.key }).then((d) => { if (this._sk === p.key) { this._sd = d.empty ? null : d.hourly; this._draw(true); } }, () => {});
      return this._sd;
    }
    _spark(vals) {
      const v = arr(vals).slice(-48), x = v.filter((y) => y != null); if (x.length < 4) return "";
      const lo = Math.min(...x), span = Math.max(...x) - lo || 1; let d = "", pen = "M";
      v.forEach((y, i) => { if (y == null) { pen = "M"; return; } d += `${pen}${((i / (v.length - 1)) * 100).toFixed(1)} ${(21 - ((y - lo) / span) * 18).toFixed(1)}`; pen = "L"; });
      return `<svg class="sp" viewBox="0 0 100 24" preserveAspectRatio="none" aria-hidden="true"><path d="${d}" fill="none" stroke="var(--good)" stroke-width="1.6" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>`;
    }
    _pics(p) {
      const cam = this._st(obj(p.entities).camera), out = {};
      if (cam) { if (!this._cat || Date.now() - this._cat > 60000) this._cat = Date.now(); out.live = `/api/camera_proxy/${cam.entity_id}?token=${encodeURIComponent(cam.attributes.access_token || "")}&t=${this._cat}`; }
      const src = (id) => PHOTOS.src(id), ph = blob(p.photo, src), v = blob(p.video, src); if (ph) out.photo = ph;
      if (v) out.video = v;
      return out;
    }
    _pic(p) {
      const s = this._pics(p), ks = Object.keys(s); if (!ks.length) return "";
      const at = ks.includes(this._pk) ? this._pk : ks[0], dead = at === "live" && (this._dead && Date.now() - this._dead < 60000), cd = this._dayNo(obj(p.clock).day1), alt = esc(`${this.w(p, p.title)}: ${this.t(at)}`), date = dms(at === "photo" ? p.photo.date : at === "video" ? p.video.date : null);
      return `<div class="pic" data-at="${at}">${dead ? `<div class="none">${esc(this.t("noPic"))}</div>` : at === "video" ? `<video src="${esc(s.video)}" controls playsinline muted preload="metadata" aria-label="${alt}"></video>` : `<img id="${at === "live" ? "live" : "ph"}" src="${esc(s[at])}" alt="${alt}">`}
        ${cd ? `<span class="big">${esc(this.t("day", (obj(p.clock).approx ? "≈ " : "") + cd))}${date != null ? `<small style="display:block;font:500 13px var(--body);margin-top:4px">${esc(this.t(at))}, ${esc(this.day(date))}</small>` : ""}</span>` : ""}
        ${ks.length > 1 ? `<div class="seg" role="group" aria-label="${esc(this.t("pics"))}">${ks.map((k) => `<button data-a="pic" data-id="${k}" aria-pressed="${k === at}">${esc(this.t(k))}</button>`).join("")}</div>` : ""}</div>`;
    }
    _figs(p) {
      const c = obj(p.clock), hv = obj(c.harvest), now = midnight(), f = [], cd = this._dayNo(c.day1), fl = this._dayNo(c.flower), hf = dms(hv.from), ht = dms(hv.to) ?? hf;
      if (cd && (this._c.picture === false || !Object.keys(this._pics(p)).length)) f.push([this.t("day", "").trim(), (c.approx ? "≈ " : "") + cd]);
      if (fl > 0) f.push([this.t("flower"), (c.flowerApprox ? "≈ " : "") + fl]);
      if (hf != null) { const a = Math.round((hf - now) / DAY), b = Math.round((ht - now) / DAY); f.push(a > 0 ? [this.t("harvest"), this.t("days", a === b ? a : `${a}–${b}`)] : [this.t("harvestNow"), b >= 0 ? this.t("now", b) : this.t("past", -b)]); }
      return f.length ? `<dl class="figs">${f.map(([a, b]) => `<div><dd>${esc(b)}</dd><dt>${esc(a)}</dt></div>`).join("")}</dl>` : "";
    }
    _phases(p) {
      const now = midnight(), ps = arr(obj(p.clock).phases).map(obj).map((x) => ({ n: x.name, f: dms(x.from), t: x.to ? dms(x.to) : now, run: !x.to })).filter((x) => x.f != null && x.t != null && x.f <= now);
      if (!ps.length) return "";
      return `<div><div class="tl" role="img" aria-label="${esc(this.t("phases"))}">${ps.map((x, i) => `<i style="flex:${Math.max(1, Math.round((Math.min(x.t, now) - x.f) / DAY) + 1)};background:${COL[i % COL.length]}"></i>`).join("")}</div><div class="lg">${ps.map((x, i) => `<span><i style="background:${COL[i % COL.length]}"></i>${esc(this.w(p, x.n))}, ${esc(x.run ? this.t("since", this.day(x.f)) : `${this.day(x.f)} – ${this.day(x.t)}`)}</span>`).join("")}</div></div>`;
    }
    _verdict(p) {
      const q = this._health(p); if (!q || this._c.verdict === false) return "";
      const text = this.w(p, q.text), long = text.length > 210;
      return `<div class="ver ${q.old ? "" : q.level}"><b>${esc(this.t(q.old ? "unknown" : q.level))}</b>${text ? `<p class="${long && !this._full ? "cl" : ""}">${esc(text)}</p>` : ""}${long ? `<button class="lk" data-a="full" aria-expanded="${!!this._full}">${esc(this.t(this._full ? "less" : "more"))}</button>` : ""}${q.tip && !q.old ? `<p><b>${esc(this.t("next"))}:</b> ${esc(this.w(p, q.tip))}</p>` : ""}<p class="sm muted">${esc(this.t(q.by === "AI" ? "byAi" : "byMe"))}${q.d ? ", " + esc(this.day(q.d)) : ""}</p></div>`;
    }
    _climate(p) {
      const e = obj(p.entities), rows = CLIMATE.filter(([k]) => this._st(e[k])); if (!rows.length || this._c.climate === false) return "";
      const hr = this._series(p); let any = false;
      const tiles = rows.map(([k, sk]) => {
        const s = this._st(e[k]), g = this._goal(p, k), off = (k !== "moist" || p.phase === "growing") && this._off(g, s), gt = this._goalT(g), sp = sk && hr ? this._spark(hr[sk]) : ""; any ||= !!sp;
        return `<button class="val ${off ? "off" : ""} ${sp ? "" : "flat"}" data-a="info" data-id="${esc(s.entity_id)}"><span>${esc(this.t("c_" + k))}</span><b>${esc(this._val(s))}</b>${gt ? `<small>${off ? "! " : "✓ "}${esc(this.t("goal", gt))}</small>` : ""}${sp}</button>`;
      }).join("");
      return `<div><h2>${esc(this.t("climate"))}</h2><div class="vals">${tiles}</div>${any ? `<p class="sm muted" style="margin-top:8px">${esc(this.t("h48"))}</p>` : ""}</div>`;
    }
    _devices(p) {
      const l = arr(obj(p.entities).more).map((i) => this._st(i)).filter(Boolean); if (!l.length || this._c.devices === false) return "";
      return `<div><h2>${esc(this.t("devices"))}</h2><div class="dev">${l.map((s) => `<button data-a="info" data-id="${esc(s.entity_id)}">${esc(s.attributes.friendly_name || s.entity_id)}: <b>${esc(this._val(s))}</b></button>`).join("")}</div></div>`;
    }
    /* The cards of the other guardians, if they are installed and know this plant. */
    _air(p) { const a = this._fam(p); return (a.room && Object.values(this._h.states).find((s) => s.attributes.guardian === "luftwaechter" && s.attributes.room === a.room && s.entity_id.startsWith("sensor."))) || null; }
    _tabs(p) {
      const out = []; if (!p || this._c.tabs === false) return out;
      const zs = arr(this._fam(p).water), r = this._air(p), rank = { good: 1, fair: 2, poor: 3 };
      if (zs.length && customElements.get("wasserwaechter-card")) out.push(["water", "tWater", zs.map((z) => z.level).sort((a, b) => (rank[b] || 0) - (rank[a] || 0))[0], "wasserwaechter", zs.map((z) => ["wasserwaechter-card", { zone: z.zone, language: this._l }])]);
      if (r && customElements.get("luftwaechter-card")) out.push(["air", "tAir", r.state, "luftwaechter", [["luftwaechter-card", { room: r.attributes.room_name || r.attributes.room, chart: true, language: this._l }]]]);
      return out;
    }
    _strip(p) {
      const l = this._tabs(p), box = this.shadowRoot.getElementById("t"); if (!l.some((x) => x[0] === this._tb)) this._tb = "plant";
      const all = l.length ? [["plant", "tPlant", this._level(p), "blattwaechter"], ...l] : [];
      const x = all.length ? `<div class="tabs" role="tablist" aria-label="${esc(this.t("tabs"))}">${all.map(([id, n, lv, app]) => `<button role="tab" data-a="tab" data-id="${id}" aria-selected="${id === this._tb}" aria-controls="${id === "plant" ? "m" : id}" tabindex="${id === this._tb ? 0 : -1}" title="${esc(FAM.tx(["good", "fair", "poor"].includes(lv) ? lv : "unknown", this._l))}"><img src="${FAM.face(app, lv)}" alt=""><span>${esc(this.t(n))}</span>${lv === "fair" || lv === "poor" ? `<i class="d ${lv}"></i>` : ""}</button>`).join("")}</div>` : "";
      if (box._x !== x) { const f = box.contains(this.shadowRoot.activeElement) && this.shadowRoot.activeElement.dataset.id; box._x = x; box.innerHTML = x; if (f) box.querySelector(`[data-id="${f}"]`)?.focus({ preventScroll: true }); }
      this._m.hidden = this._tb !== "plant";
      for (const id of ["water", "air"]) {
        const el = this.shadowRoot.getElementById(id), tab = l.find((y) => y[0] === id); el.hidden = this._tb !== id; if (el.hidden || !tab) continue;
        const k = JSON.stringify(tab[4]); if (this._side[id]?.k === k) continue;
        const els = tab[4].map(([n, cfg]) => { const c = document.createElement(n); c.setConfig(cfg); c.hass = this._h; return c; }); this._side[id] = { k, els }; el.replaceChildren(...els);
      }
    }
    _rows(p) {
      const out = [], due = this._due(p), a = this._fam(p), tb = this._tabs(p).map((x) => x[0]);
      if (due) { const f = p.feed, l = [num(f.litres) && this.n(f.litres, f.litres % 1 ? 1 : 0) + " L", f.product].filter(Boolean).join(", "); out.push(`<button class="row ${due.late ? "late" : ""}" data-a="open"><span class="ic">${FAM.icon.leaf}</span><span><b>${esc(this.t("feed"))}${due.text ? ": " + esc(due.text) : ""}</b><small>${esc(this.t("fed"))} ${esc(this.day(due.d))}${l ? ", " + esc(l) : ""}</small></span></button>`); }
      if (this._c.family !== false) {
        for (const z of arr(a.water)) { const bad = arr(z.reasons).length; out.push(`<button class="row ${bad ? "late" : ""}" ${tb.includes("water") ? `data-a="tab" data-id="water"` : `data-a="go" data-id="/wasserwaechter#${encodeURIComponent(z.zone)}"`}><img src="${FAM.face("wasserwaechter", z.level)}" alt=""><span><b>${esc(this.t("water"))}: ${esc(z.name)}</b><small>${esc(bad ? this.t("wWarn") : z.resting ? this.t("wRest") : z.dry_at && Date.parse(z.dry_at) > Date.now() ? this.t("needs", this._until(z.dry_at)) : this.t("wOk"))}</small></span></button>`); }
        const r = this._air(p);
        if (r) { const x = r.attributes; out.push(`<button class="row" ${tb.includes("air") ? `data-a="tab" data-id="air"` : `data-a="go" data-id="/luftwaechter"`}><img src="${FAM.face("luftwaechter", r.state)}" alt=""><span><b>${esc(this.t("air"))}: ${esc(x.room_name || x.room)}</b><small>${esc([num(x.co2) != null && this.n(x.co2, 0) + " ppm", num(x.temperature) != null && this.n(x.temperature, 1) + " °C", num(x.humidity) != null && this.n(x.humidity, 0) + " %"].filter(Boolean).join(" · "))}</small></span></button>`); }
      }
      if (p.entry) out.push(`<button class="row" data-a="open"><span class="ic">${FAM.icon.clock}</span><span><b>${esc(this.t("log"))}, ${esc(this.day(dms(p.entry.date) ?? Date.now()))}</b><small style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(this.w(p, p.entry.text))}</small></span></button>`);
      return out.length ? `<div class="rows">${out.join("")}</div>` : "";
    }
    _one(p) {
      const lv = this._level(p), ws = this._warns(p), may = this._info?.can_write && this._info.ai && obj(p.entities).camera;
      return `<div class="top"><img class="face" src="${FAM.face("blattwaechter", lv)}" alt=""><div><button class="nm" data-a="open" title="${esc(this.t("open"))}">${esc(this.w(p, p.title || p.name))}</button><p>${esc([this.w(p, p.name), this.w(p, p.status)].filter(Boolean).join(" · "))}</p></div><span class="fbad b-${lv}">${esc(FAM.tx(lv, this._l))}</span></div>
        ${this._c.picture === false ? "" : this._pic(p)}<div class="in">${this._note ? `<p class="note" role="status">${esc(this._note)}</p>` : ""}${ws.length ? `<ul class="warn">${ws.map((x) => `<li>${FAM.icon.fair}${esc(x)}</li>`).join("")}</ul>` : ""}${this._c.stage === false ? "" : FAM.strip(p.growth, this._l)}${this._figs(p)}${this._phases(p)}${this._verdict(p)}${this._climate(p)}${this._rows(p)}${this._devices(p)}
        <div class="acts">${may ? `<button class="go" data-a="ask" ${this._busy ? "disabled" : ""}>${esc(this.t(this._busy ? "asking" : "ask"))}</button>` : ""}<button data-a="open">${esc(this.t("open"))}</button></div></div>`;
    }
    _list(ps) {
      const rank = { good: 1, fair: 2, poor: 3 }, lv = ps.map((p) => this._level(p)).sort((a, b) => rank[b] - rank[a])[0] || "neutral";
      return `<div class="top"><img class="face" src="${FAM.face("blattwaechter", lv)}" alt=""><div><button class="nm" data-a="go" data-id="/blattwaechter" title="${esc(this.t("open"))}">${esc(this._c.title || "Blattwächter")}</button><p>${esc(FAM.tx(lv, this._l))}</p></div></div><div class="in"><div class="rows">${ps.map((p) => {
        const s = this._c.picture === false ? {} : this._pics(p), src = s.photo || s.live, d = this._dayNo(obj(p.clock).day1), l = this._level(p), h = this._health(p);
        return `<button class="row" data-a="go" data-id="/blattwaechter#${esc(p.key)}">${src ? `<img class="th" src="${esc(src)}" alt="">` : FAM.icon[l]}<span><b>${esc(this.w(p, p.title || p.name))}</b><small>${esc([h && !h.old ? this.t(h.level) : FAM.tx(l, this._l), this._due(p)?.text && `${this.t("feed")}: ${this._due(p).text}`].filter(Boolean).join(" · "))}</small></span>${d ? `<em>${esc(this.t("day", d))}</em>` : ""}</button>`;
      }).join("") || `<span class="muted">${esc(this.t("empty"))}</span>`}</div></div>`;
    }
    _draw(force) {
      if (!this._h || !this.isConnected) return;
      let x; const box = (k, a) => `<div class="box">${esc(this.t(k, a))}</div>`; this.lang = this._l;
      if (!this._all) x = box(this._err || "loading");
      else { const want = this._c.planting, p = want ? this._find(want) : null; this._strip(p); x = want ? (p ? this._one(p) : box("missing", want)) : this._list(this._all); }
      if (x === this._last) return; this._last = x;
      const act = this.shadowRoot.activeElement, key = act?.dataset?.a ? `[data-a="${act.dataset.a}"]${act.dataset.id ? `[data-id="${act.dataset.id.replace(/["\\]/g, "\\$&")}"]` : ""}` : "";
      /* Keep the picture and a running film: only what changed is exchanged. */
      const old = this._m.querySelector(".pic"), tmp = document.createElement("div"); tmp.innerHTML = x; const neu = tmp.querySelector(".pic");
      if (old && neu && old.dataset.at === neu.dataset.at) {
        const a = old.querySelector("img,video"), b = neu.querySelector("img,video");
        if (a && b && a.tagName === b.tagName) { if (a.getAttribute("src") !== b.getAttribute("src")) { if (a.tagName === "IMG") { const src = b.getAttribute("src"), im = new Image(); im.onload = () => { if (a.isConnected) a.src = src; }; im.src = src; } else a.src = b.getAttribute("src"); } a.setAttribute(a.tagName === "IMG" ? "alt" : "aria-label", b.getAttribute(b.tagName === "IMG" ? "alt" : "aria-label") || ""); b.replaceWith(a); }
      }
      this._m.replaceChildren(...tmp.childNodes); if (key) this._m.querySelector(key)?.focus({ preventScroll: true });
    }
    _click(e) {
      const b = e.target.closest?.("[data-a]"); if (!b) return; const a = b.dataset.a, id = b.dataset.id, p = this._c.planting && this._find(this._c.planting);
      if (a === "open") FAM.open("/blattwaechter" + (p ? "#" + p.key : ""));
      else if (a === "go") FAM.open(id);
      else if (a === "tab") { this._tb = id; this._strip(p); this.scrollIntoView?.({ block: "nearest" }); }
      else if (a === "info") this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: id } }));
      else if (a === "pic") { this._pk = id; if (id === "live") this._dead = 0; this._draw(true); }
      else if (a === "full") { this._full = !this._full; this._draw(true); }
      else if (a === "ask" && !this._busy) {
        const end = (k) => { this._busy = false; this._note = this.t(k); this._draw(true); };
        this._busy = true; this._note = null; this._draw(true); this._h.callWS({ type: "blattwaechter/ai_check", planting: p.key }).then(() => end("asked"), () => end("failed"));
      }
    }
  }
  if (!customElements.get("blattwaechter-card-view")) customElements.define("blattwaechter-card-view", View);
}));

class BlattwaechterCard extends HTMLElement {
  setConfig(c) { this._c = c || {}; if (this._v) this._v.config = this._c; }
  set hass(h) { this._h = h; if (this._v) this._v.hass = h; }
  connectedCallback() {
    if (this._v) return;
    load().then(() => { if (this._v) return; const v = document.createElement("blattwaechter-card-view"); v.config = this._c || {}; if (this._h) v.hass = this._h; this._v = v; this.replaceChildren(v); })
      .catch(() => { ready = null; this.textContent = "Blattwächter"; });
  }
  getCardSize() { return this._c?.planting ? 14 : 4; }
  getGridOptions() { return { columns: 12, rows: "auto", min_columns: 6 }; }
  static getStubConfig(h) { const s = plantings(h)[0]; return s ? { planting: s.value } : {}; }
  static getConfigElement() { return document.createElement("blattwaechter-card-editor"); }
}
/* The running plantings, from the entities of their devices. */
const plantings = (h) => Object.values(h?.states || {}).filter((s) => s.attributes.guardian === "blattwaechter" && s.attributes.planting && s.entity_id.startsWith("binary_sensor.")).map((s) => { const d = h.devices?.[h.entities?.[s.entity_id]?.device_id]; return { value: s.attributes.planting, label: d?.name_by_user || d?.name || s.attributes.planting }; });

const ED = { planting: ["Planting (empty: all)", "Pflanzung (leer: alle)"], title: ["Heading of the list", "Überschrift der Liste"], picture: ["Show the pictures", "Bilder zeigen"], stage: ["Show the growth stage", "Wachstumsstufe zeigen"], verdict: ["Show the verdict of the AI", "Urteil der KI zeigen"], climate: ["Show the live values", "Messwerte zeigen"], family: ["Show water and air from the other guardians", "Wasser und Luft der anderen Wächter zeigen"], devices: ["Show lamps, fans and other devices", "Lampen, Lüfter und andere Geräte zeigen"], tabs: ["Tabs for water and air", "Reiter für Wasser und Luft"], language: ["Language", "Sprache"] };
const FLAGS = ["picture", "stage", "verdict", "climate", "family", "devices", "tabs"];
class BlattwaechterCardEditor extends HTMLElement {
  setConfig(c) { this._c = c; this._draw(); }
  set hass(h) { this._h = h; this._draw(); }
  _draw() {
    if (!this._h || !this._c) return; const L = /^de/.test(this._h.language || "") ? 1 : 0;
    let f = this.firstChild;
    if (!f) { f = document.createElement("ha-form"); f.addEventListener("value-changed", (e) => { const v = { ...e.detail.value }; for (const k of ["planting", "title", "language"]) if (!v[k]) delete v[k]; for (const k of FLAGS) if (v[k] !== false) delete v[k]; this._c = v; this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: v }, bubbles: true, composed: true })); }); this.append(f); }
    f.hass = this._h; f.computeLabel = (s) => ED[s.name]?.[L] || s.name; f.data = { ...Object.fromEntries(FLAGS.map((k) => [k, true])), ...this._c };
    f.schema = [{ name: "planting", selector: { select: { mode: "dropdown", options: plantings(this._h), custom_value: true } } }, ...(this._c.planting ? FLAGS : ["picture"]).map((name) => ({ name, selector: { boolean: {} } })), ...(this._c.planting ? [] : [{ name: "title", selector: { text: {} } }]), { name: "language", selector: { select: { mode: "dropdown", options: [{ value: "en", label: "English" }, { value: "de", label: "Deutsch" }] } } }];
  }
}
/* Home Assistant replaces the list of elements while it starts. What was defined before is forgotten, so wait for it. */
(function offer(tries) {
  if (!customElements.get("home-assistant") && tries < 200) { setTimeout(offer, 50, tries + 1); return; }
  if (customElements.get("blattwaechter-card")) return;
  customElements.define("blattwaechter-card", BlattwaechterCard); customElements.define("blattwaechter-card-editor", BlattwaechterCardEditor);
})(0);
if (!(window.customCards || []).some((c) => c.type === "blattwaechter-card")) {
  (window.customCards ||= []).push({ type: "blattwaechter-card", name: "Blattwächter", description: "One planting with camera, day, verdict of the AI, climate and feeding, or all running plantings in short.", documentationURL: "https://github.com/DanStasiak/blattwaechter" });
}
