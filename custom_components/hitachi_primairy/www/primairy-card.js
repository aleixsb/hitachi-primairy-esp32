const CARD_TYPE = "hitachi-primairy-card";
const INTEGRATION = "hitachi_primairy";

const LABELS = {
  en: {
    room: "Room temperature", target: "Set temperature", mode: "Mode", fan: "Fan selection",
    on: "On", off: "Off", unverified: "Power unverified", no_data: "No data",
    heat: "Heating", cool: "Cooling", dry: "Dry", fan_only: "Fan only", auto: "Auto",
    low: "Low", medium: "Medium", high: "High", unknown: "Unknown",
    inactive: "Inactive", select: "Select a Hitachi PRIMAIRY status sensor in the card settings.",
  },
  ca: {
    room: "Temperatura ambient", target: "Consigna", mode: "Mode", fan: "Ventilador seleccionat",
    on: "Encès", off: "Apagat", unverified: "Encesa sense verificar", no_data: "Sense dades",
    heat: "Calefacció", cool: "Fred", dry: "Deshumidificació", fan_only: "Ventilació", auto: "Auto",
    low: "Baixa", medium: "Mitjana", high: "Alta", unknown: "Desconegut",
    inactive: "Inactiva", select: "Tria el sensor d’estat Hitachi PRIMAIRY a les opcions de la targeta.",
  },
  es: {
    room: "Temperatura ambiente", target: "Consigna", mode: "Modo", fan: "Ventilador seleccionado",
    on: "Encendido", off: "Apagado", unverified: "Encendido sin verificar", no_data: "Sin datos",
    heat: "Calefacción", cool: "Frío", dry: "Deshumidificación", fan_only: "Ventilación", auto: "Auto",
    low: "Baja", medium: "Media", high: "Alta", unknown: "Desconocido",
    inactive: "Inactiva", select: "Elige el sensor de estado Hitachi PRIMAIRY en los ajustes de la tarjeta.",
  },
};

const MODE_ICONS = {
  heat: "mdi:fire",
  cool: "mdi:snowflake",
  dry: "mdi:water-percent",
  fan_only: "mdi:weather-windy",
  auto: "mdi:thermostat-auto",
};

const STATUS_ICONS = {
  on: "mdi:check-circle-outline",
  off: "mdi:power-standby",
  unverified: "mdi:help-circle-outline",
  no_data: "mdi:lan-disconnect",
};

const template = document.createElement("template");
template.innerHTML = `
  <style>
    :host {
      display: block;
      container-type: inline-size;
      --primairy-accent: var(--teal-color, #078275);
      --primairy-muted: var(--secondary-text-color, #55616a);
      --primairy-line: var(--divider-color, #dce5e8);
    }
    [hidden] { display: none !important; }
    ha-card { padding: clamp(14px, 5cqi, 24px); }
    header {
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 20px;
    }
    h2 {
      color: var(--primary-text-color);
      flex: 1;
      min-width: 90px;
      margin: 0;
      font-size: 19px;
      font-weight: 650;
      line-height: 1.25;
      overflow-wrap: anywhere;
    }
    .unit-icon, .reading-icon {
      display: grid;
      place-items: center;
      flex: none;
    }
    .unit-icon {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      color: var(--primary-text-color);
      background: color-mix(in srgb, var(--primairy-accent) 15%, transparent);
      --mdc-icon-size: 23px;
    }
    .status {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 9px;
      border-radius: 20px;
      background: color-mix(in srgb, var(--primairy-muted) 9%, transparent);
      color: var(--primary-text-color);
      font-size: 12px;
      font-weight: 600;
      line-height: 18px;
      --mdc-icon-size: 15px;
    }
    .status[data-state="on"] {
      background: color-mix(in srgb, var(--primairy-accent) 15%, transparent);
    }
    .status[data-state="unverified"] {
      background: color-mix(in srgb, var(--amber-color, #b67708) 18%, transparent);
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }
    .temperature {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      min-height: 91px;
      gap: 12px;
      padding: 14px;
      border-radius: 13px;
      border: 1px solid var(--primairy-line);
    }
    .temperature.room {
      background: color-mix(in srgb, var(--primairy-accent) 8%, transparent);
      border-color: color-mix(in srgb, var(--primairy-accent) 22%, var(--primairy-line));
    }
    dt { color: var(--primairy-muted); font-size: 13px; line-height: 1.25; }
    dd { margin: 0; color: var(--primary-text-color); }
    .value {
      display: flex;
      align-items: baseline;
      gap: 4px;
      flex-wrap: wrap;
      font-size: clamp(29px, 9.5cqi, 46px);
      font-weight: 650;
      line-height: 1;
      letter-spacing: -0.045em;
      font-variant-numeric: tabular-nums;
    }
    .value[data-inactive="true"] { font-size: 18px; letter-spacing: 0; }
    .degrees { color: var(--primairy-muted); font-size: .43em; letter-spacing: 0; }
    dl { margin: 0; }
    .selections {
      margin-top: 15px;
      border-top: 1px solid var(--primairy-line);
      padding-top: 14px;
    }
    .reading { position: relative; min-width: 0; padding-left: 35px; }
    .reading-icon {
      position: absolute;
      top: 0;
      left: 0;
      color: var(--primairy-muted);
      width: 26px;
      height: 30px;
      --mdc-icon-size: 20px;
    }
    .reading dd { margin-top: 4px; font-size: 14px; font-weight: 600; overflow-wrap: anywhere; }
    .message { color: var(--primairy-muted); margin: 0; line-height: 1.45; }
    @container (max-width: 280px) {
      .grid { grid-template-columns: 1fr; }
      .temperature { min-height: 65px; }
    }
  </style>
  <ha-card>
    <header>
      <span class="unit-icon" aria-hidden="true"><ha-icon icon="mdi:air-conditioner"></ha-icon></span>
      <h2 id="title"></h2>
      <div class="status" id="status" role="status">
        <ha-icon id="status-icon" aria-hidden="true"></ha-icon>
        <span id="status-label"></span>
      </div>
    </header>
    <p class="message" id="message" hidden></p>
    <div id="readings">
      <dl class="grid">
        <div class="temperature room">
          <dt id="room-label"></dt>
          <dd class="value"><span id="room-value"></span><span class="degrees" id="room-unit"></span></dd>
        </div>
        <div class="temperature">
          <dt id="target-label"></dt>
          <dd class="value" id="target"><span id="target-value"></span><span class="degrees" id="target-unit"></span></dd>
        </div>
      </dl>
      <dl class="grid selections">
        <div class="reading">
          <dt><span class="reading-icon" aria-hidden="true"><ha-icon id="mode-icon"></ha-icon></span><span id="mode-label"></span></dt>
          <dd id="mode-value"></dd>
        </div>
        <div class="reading">
          <dt><span class="reading-icon" aria-hidden="true"><ha-icon icon="mdi:fan"></ha-icon></span><span id="fan-label"></span></dt>
          <dd id="fan-value"></dd>
        </div>
      </dl>
    </div>
  </ha-card>
`;

class HitachiPrimairyCard extends HTMLElement {
  static getStubConfig(hass) {
    const entity = Object.values(hass.states).find(
      (state) => state.attributes.primairy_monitor === true,
    );
    return entity ? { entity: entity.entity_id } : {};
  }

  static getConfigForm() {
    return {
      schema: [
        {
          name: "entity", required: true,
          selector: { entity: { filter: [{ domain: "sensor", integration: INTEGRATION }] } },
        },
        { name: "title", selector: { text: {} } },
      ],
    };
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" }).append(template.content.cloneNode(true));
    this._nodes = Object.fromEntries(
      [...this.shadowRoot.querySelectorAll("[id]")].map((node) => [node.id, node]),
    );
  }

  setConfig(config) {
    this._config = config;
    this._nodes.title.textContent = config.title || "Hitachi PRIMAIRY";
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    return 6;
  }

  getGridOptions() {
    return { columns: 12, rows: "auto", min_columns: 6 };
  }

  _render() {
    if (!this._config || !this._hass) return;
    const { states, language, locale } = this._hass;
    const lang = locale?.language || language || "en";
    const labels = LABELS[lang.split("-")[0]] || LABELS.en;
    const entity = states[this._config.entity];
    if (entity === this._previousEntity && lang === this._previousLanguage &&
        this._config.entity === this._previousEntityId) return;
    this._previousEntity = entity;
    this._previousLanguage = lang;
    this._previousEntityId = this._config.entity;

    const needsEntity = !this._config.entity || (entity && !entity.attributes.primairy_monitor);
    this._nodes.message.hidden = !needsEntity;
    this._nodes.status.hidden = needsEntity;
    this._nodes.readings.hidden = needsEntity;
    if (needsEntity) {
      this._nodes.message.textContent = labels.select;
      return;
    }

    const status = Object.hasOwn(STATUS_ICONS, entity?.state) ? entity.state : "no_data";
    const readings = status === "no_data" ? {} : entity.attributes;
    this._nodes.status.dataset.state = status;
    this._nodes["status-icon"].setAttribute("icon", STATUS_ICONS[status]);
    this._nodes["status-label"].textContent = labels[status];
    for (const role of ["room", "target", "mode", "fan"]) {
      this._nodes[`${role}-label`].textContent = labels[role];
    }

    const format = new Intl.NumberFormat(lang, { maximumFractionDigits: 1 });
    const inactiveTarget = readings.mode === "fan_only" && !Number.isFinite(readings.target_temperature);
    this._nodes.target.dataset.inactive = String(inactiveTarget);
    this._updateTemperature("room", readings.room_temperature, readings.room_unit, format);
    this._updateTemperature("target", readings.target_temperature, readings.target_unit, format,
      inactiveTarget ? labels.inactive : "—");

    this._nodes["mode-value"].textContent = labels[readings.mode] ?? "—";
    this._nodes["fan-value"].textContent = labels[readings.fan] ?? "—";
    this._nodes["mode-icon"].setAttribute("icon", MODE_ICONS[readings.mode] || "mdi:tune-variant");
  }

  _updateTemperature(role, value, unit, format, missing = "—") {
    const valid = Number.isFinite(value);
    this._nodes[`${role}-value`].textContent = valid ? format.format(value) : missing;
    this._nodes[`${role}-unit`].textContent = valid ? (unit || "") : "";
  }
}

if (!customElements.get(CARD_TYPE)) {
  customElements.define(CARD_TYPE, HitachiPrimairyCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: CARD_TYPE,
    name: "Hitachi PRIMAIRY",
    description: "Room temperature, setpoint, mode, fan and observed power from ESPHome.",
  });
}
