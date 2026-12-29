/* Connects the page to Home Assistant. panel.js puts `bridge` on this iframe before it loads. */
(function () {
  "use strict";
  var bridge = window.frameElement && window.frameElement.bridge;
  if (!bridge) return;
  var versions = {};
  function fail(e) { throw { code: e && e.code, message: e && e.message }; }
  function write(path, data, merge, version) {
    var p = path.split("/"), m = { type: "blattwaechter/write", collection: p[0], doc_id: p[1], data: data, merge: merge };
    if (version != null) m.if_version = version;
    return bridge.ws(m).then(function (r) { delete versions[path]; return r; }, function (e) { delete versions[path]; fail(e); });
  }
  function http(method, path, body) {
    return bridge.fetch("/api/blattwaechter/" + path, { method: method, body: body }).then(function (r) { if (!r.ok) throw { code: "http_" + r.status }; return r; });
  }
  window.host = {
    version: bridge.version, ownWindow: bridge.ownWindow, lang: bridge.lang, currency: bridge.currency,
    openWindow: function () { bridge.openWindow(); },
    states: function () { return bridge.states(); },
    areas: function () { return bridge.areas ? bridge.areas() : []; },
    moreInfo: function (id) { bridge.moreInfo(id); },
    open: function (path) { bridge.open(path); },
    reload: function () { bridge.reload(); },
    install: function (id) { return bridge.call("update", "install", { entity_id: id }); },
    restart: function () { return bridge.call("homeassistant", "restart", {}); },
    onStates: function (cb) { bridge.onStates = cb; },
    onHelp: function (cb) { bridge.onHelp = cb; },
    onLang: function (cb) { bridge.onLang = cb; },
    stages: function () { return bridge.stages || {}; }, strip: function (s, l) { return bridge.strip ? bridge.strip(s, l) : ""; },
    level: function (v) { bridge.level(v); },
    info: function () { return bridge.ws({ type: "blattwaechter/info" }); },
    askAi: function (key) { return bridge.ws({ type: "blattwaechter/ai_check", planting: key }).catch(fail); },
    series: function (key) { return bridge.ws({ type: "blattwaechter/series", planting: key }); },
    /* The signed link of a stored photo. The records are handed on only when their photos have one. */
    photo: function (id) { return bridge.photos.src(id); }, photoRound: function () { return bridge.photos.round(); },
    upload: function (blob) { return http("POST", "photo", blob).then(function (r) { return r.json(); }).then(function (r) { function id() { return r.id; } return bridge.photos.sign([r.id]).then(id, id); }); },
    exportAll: function () { return http("GET", "export").then(function (r) { return r.blob(); }); },
    importAll: function (file) { return http("POST", "import", file).then(function (r) { return r.json(); }); },
    camera: function (id) { return bridge.fetch("/api/camera_proxy/" + id).then(function (r) { if (!r.ok) throw { code: "camera" }; return r.blob(); }); },
    db: {
      collection: function (name) {
        return { onSnapshot: function (ok, bad) {
          var all = {}, tell = function () { ok({ docs: Object.keys(all).map(function (id) { return { id: id, data: function () { return all[id].data; } }; }) }); };
          function signed() {
            var ids = bridge.photos.ids(all);
            if (bridge.photos.fresh(ids)) return tell();
            return bridge.photos.sign(ids).then(tell, tell);
          }
          /* A page that stays open gets new links before the old ones end. */
          setInterval(function () { if (!bridge.photos.fresh(bridge.photos.ids(all))) signed(); }, 600000);
          bridge.subscribe(function (ev) {
            if (ev.all) all = Object.assign({}, ev.all); else if (ev.record) all[ev.id] = ev.record; else delete all[ev.id];
            signed();
          }, { type: "blattwaechter/subscribe", collection: name }).catch(bad);
        } };
      },
      doc: function (path) {
        var p = path.split("/");
        return {
          get: function () { return bridge.ws({ type: "blattwaechter/get", collection: p[0], doc_id: p[1] }).then(function (r) { if (r) versions[path] = r.version; return { data: function () { return r ? r.data : null; } }; }, fail); },
          set: function (d) { return write(path, d, false); },
          create: function (d) { return write(path, d, false, 0); },
          update: function (d) { return write(path, d, true, versions[path]); },
          delete: function () { return bridge.ws({ type: "blattwaechter/delete", collection: p[0], doc_id: p[1] }).catch(fail); }
        };
      }
    }
  };
  document.documentElement.toggleAttribute("data-own", Boolean(bridge.ownWindow));
  function theme() { document.documentElement.setAttribute("data-theme", bridge.dark ? "dark" : "light"); }
  bridge.onTheme = theme; theme();
})();
