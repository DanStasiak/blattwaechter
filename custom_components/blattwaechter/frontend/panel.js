/* Blattwächter: the sidebar panel. The page itself runs in a frame of its own so that its styles and
   Home Assistant's never touch. Both come from this Home Assistant; nothing is loaded from outside. */
class BlattwaechterPanel extends HTMLElement {
  set hass(hass) {
    const old = this._hass;
    this._hass = hass;
    if (!this._bridge) return;
    if (old?.themes !== hass.themes) {
      this._bridge.dark = Boolean(hass.themes?.darkMode);
      this._bridge.onTheme?.();
    }
    if (old?.states !== hass.states) this._bridge.onStates?.();
    this._label();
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
    root.innerHTML = `<style>
      :host { display: flex; flex-direction: column; height: 100%; min-height: 100vh; min-height: 100dvh; background: var(--primary-background-color); }
      :host(.own) { position: fixed; inset: 0; z-index: 9; }
      header { display: none; align-items: center; gap: 8px; height: 48px; padding: env(safe-area-inset-top) 8px 0; background: #0f3d27; color: #f3faea; font: 600 17px system-ui, sans-serif; box-sizing: content-box; }
      :host(.narrow:not(.own)) header { display: flex; }
      button { width: 44px; height: 44px; border: 0; background: none; color: inherit; cursor: pointer; }
      iframe { flex: 1; border: 0; width: 100%; }
    </style><header><button type="button"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path fill="currentColor" d="M3 6h18v2H3zm0 5h18v2H3zm0 5h18v2H3z"/></svg></button><img src="/blattwaechter_static/mascot/neutral.svg" width="26" height="34" alt=""><span>Blattwächter</span></header>`;
    root.querySelector("button").addEventListener("click", () =>
      this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true })));
    this.classList.toggle("own", own);

    const version = this._panel?.config?.version ?? "0";
    const hass = () => this._hass;
    this._stops = [];
    this._bridge = {
      version,
      ownWindow: own,
      lang: hass().language,
      currency: hass().config?.currency || "EUR",
      dark: Boolean(hass().themes?.darkMode),
      ws: (msg) => hass().callWS(msg),
      subscribe: (cb, msg) => {
        const stop = hass().connection.subscribeMessage(cb, msg);
        this._stops.push(stop);
        return stop;
      },
      fetch: (path, options) => hass().fetchWithAuth(path, options),
      states: () => hass().states,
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
    this._frame.src = `/blattwaechter_static/app.html?v=${version}`;
    root.append(this._frame);
    this._layout();
    this._label();
  }

  _layout() {
    this.classList.toggle("narrow", Boolean(this._narrow));
  }

  _label() {
    const text = this._hass?.localize?.("ui.sidebar.sidebar_toggle") || "Menu";
    this.shadowRoot?.querySelector("button")?.setAttribute("aria-label", text);
  }
}
customElements.define("blattwaechter-panel", BlattwaechterPanel);
