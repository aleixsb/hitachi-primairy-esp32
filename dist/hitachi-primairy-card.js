const CARD_TYPE = "hitachi-primairy-card";
const TARGET_TEMPERATURE = 1;
const FAN_MODE = 8;
const WAITING_STATES = new Set([
  "Ordre enviada, esperant el Hitachi",
  "Esperant estat i resposta del comandament",
  "Enviada, pendent de confirmació",
]);
const RESULT_LABELS = {
  "Confirmada per la unitat": "confirmed",
  "Sense confirmació, sense reintent": "unconfirmed",
  "Sense estat recent de la unitat": "no_data",
  "Confirmada pel Hitachi": "confirmed",
  "El Hitachi no ha confirmat el canvi": "unconfirmed",
  "Sense estat recent i vàlid del Hitachi": "no_data",
};

const LABELS = {
  en: {
    room: "Room temperature", target: "Set temperature", mode: "Mode", fan: "Fan selection",
    on: "On", off: "Off", unverified: "Power unverified", no_data: "No data",
    heat: "Heating", cool: "Cooling", dry: "Dry", fan_only: "Fan only", auto: "Auto",
    low: "Low", medium: "Medium", high: "High", unknown: "Unknown",
    inactive: "Inactive", select: "Select the Hitachi Clima thermostat in the card settings.",
    increase: "Raise set temperature", decrease: "Lower set temperature",
    power: "Power", turn_on: "Turn on", turn_off: "Turn off",
    power_heat_only: "Power control is available in heating mode",
    waiting: "Waiting for Hitachi…", confirmed: "Confirmed by Hitachi",
    unconfirmed: "The change has not been confirmed", failed: "Home Assistant could not send the command",
  },
  ca: {
    room: "Temperatura ambient", target: "Consigna", mode: "Mode", fan: "Ventilador seleccionat",
    on: "Encès", off: "Apagat", unverified: "Encesa sense verificar", no_data: "Sense dades",
    heat: "Calefacció", cool: "Fred", dry: "Deshumidificació", fan_only: "Ventilació", auto: "Auto",
    low: "Baixa", medium: "Mitjana", high: "Alta", unknown: "Desconegut",
    inactive: "Inactiva", select: "Tria el termòstat Hitachi Clima a les opcions de la targeta.",
    increase: "Puja la consigna", decrease: "Baixa la consigna",
    power: "Encesa", turn_on: "Encén", turn_off: "Apaga",
    power_heat_only: "L’encesa i l’apagada estan disponibles en mode calefacció",
    waiting: "Esperant el Hitachi…", confirmed: "Confirmada pel Hitachi",
    unconfirmed: "El canvi encara no s’ha confirmat", failed: "Home Assistant no ha pogut enviar l’ordre",
  },
  es: {
    room: "Temperatura ambiente", target: "Consigna", mode: "Modo", fan: "Ventilador seleccionado",
    on: "Encendido", off: "Apagado", unverified: "Encendido sin verificar", no_data: "Sin datos",
    heat: "Calefacción", cool: "Frío", dry: "Deshumidificación", fan_only: "Ventilación", auto: "Auto",
    low: "Baja", medium: "Media", high: "Alta", unknown: "Desconocido",
    inactive: "Inactiva", select: "Elige el termostato Hitachi Clima en los ajustes de la tarjeta.",
    increase: "Sube la consigna", decrease: "Baja la consigna",
    power: "Encendido", turn_on: "Enciende", turn_off: "Apaga",
    power_heat_only: "El encendido y el apagado están disponibles en modo calefacción",
    waiting: "Esperando al Hitachi…", confirmed: "Confirmada por Hitachi",
    unconfirmed: "El cambio todavía no se ha confirmado", failed: "Home Assistant no ha podido enviar la orden",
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
    .stepper { display: flex; gap: 6px; flex-wrap: wrap; }
    button, select {
      font: inherit;
      color: var(--primary-text-color);
      border: 1px solid var(--primairy-line);
      border-radius: 8px;
      background: var(--card-background-color, var(--primary-background-color));
      min-height: 36px;
      cursor: pointer;
    }
    button { min-width: 38px; font-size: 18px; }
    .power {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding-inline: 9px;
      font-size: 13px;
      font-weight: 600;
      --mdc-icon-size: 16px;
    }
    select { width: 100%; padding-inline: 5px; }
    button:disabled, select:disabled { opacity: .55; cursor: default; }
    button:focus-visible, select:focus-visible { outline: 2px solid var(--primairy-accent); }
    .command-result { color: var(--primairy-muted); margin: 14px 0 0; font-size: 13px; }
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
      <button class="power" type="button" id="power" hidden>
        <ha-icon icon="mdi:power" aria-hidden="true"></ha-icon>
        <span id="power-label"></span>
      </button>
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
          <dd class="stepper" id="stepper" hidden>
            <button type="button" id="decrease">−</button>
            <button type="button" id="increase">+</button>
          </dd>
        </div>
      </dl>
      <dl class="grid selections">
        <div class="reading">
          <dt><span class="reading-icon" aria-hidden="true"><ha-icon id="mode-icon"></ha-icon></span><span id="mode-label"></span></dt>
          <dd><span id="mode-value"></span><select id="mode-control" aria-labelledby="mode-label" hidden></select></dd>
        </div>
        <div class="reading">
          <dt><span class="reading-icon" aria-hidden="true"><ha-icon icon="mdi:fan"></ha-icon></span><span id="fan-label"></span></dt>
          <dd><span id="fan-value"></span><select id="fan-control" aria-labelledby="fan-label" hidden></select></dd>
        </div>
      </dl>
      <p class="command-result" id="command-result" role="status" hidden></p>
    </div>
  </ha-card>
`;

class HitachiPrimairyCard extends HTMLElement {
  static getStubConfig(hass) {
    const entity = Object.values(hass.states).find(
      (state) => state.entity_id.startsWith("climate.") &&
        state.attributes.friendly_name?.endsWith("Hitachi Clima"),
    );
    return entity ? { entity: entity.entity_id } : {};
  }

  static getConfigForm() {
    return {
      schema: [
        {
          name: "entity", required: true,
          selector: { entity: { filter: [{ domain: "climate", integration: "esphome" }] } },
        },
        {
          name: "command_result_entity",
          selector: { entity: { filter: [{ domain: "sensor", integration: "esphome" }] } },
        },
        { name: "title", selector: { text: {} } },
      ],
      computeLabel: (schema) => schema.name === "command_result_entity"
        ? "Command result sensor"
        : undefined,
    };
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" }).append(template.content.cloneNode(true));
    this._nodes = Object.fromEntries(
      [...this.shadowRoot.querySelectorAll("[id]")].map((node) => [node.id, node]),
    );
    for (const [role, field] of [["mode", "hvac_mode"], ["fan", "fan_mode"]]) {
      this._nodes[`${role}-control`].addEventListener("change", (event) => {
        this._send(field, event.target.value);
      });
    }
    for (const role of ["decrease", "increase"]) {
      this._nodes[role].addEventListener("click", () => {
        this._send("temperature", this._targetSteps?.[role]);
      });
    }
    this._nodes.power.addEventListener("click", () => {
      this._send("hvac_mode", this._controller?.state === "off" ? "heat" : "off");
    });
  }

  setConfig(config) {
    if (config.entity !== this._config?.entity ||
        config.command_result_entity !== this._config?.command_result_entity) this._clearCommand();
    this._config = config;
    this._nodes.title.textContent = config.title || "Hitachi PRIMAIRY";
    this._render(true);
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  disconnectedCallback() {
    this._clearCommand();
  }

  connectedCallback() {
    this._render(true);
  }

  getCardSize() {
    return 6;
  }

  getGridOptions() {
    return { columns: 12, rows: "auto", min_columns: 6 };
  }

  _render(force = false) {
    if (!this._config || !this._hass) return;
    const { states, language, locale, connected } = this._hass;
    const lang = locale?.language || language || "en";
    const labels = LABELS[lang.split("-")[0]] || LABELS.en;
    const climate = states[this._config.entity];
    const result = states[this._config.command_result_entity];
    if (!force && climate === this._previousClimate && result === this._previousResult &&
        lang === this._previousLanguage && connected === this._previousConnected) return;
    this._previousClimate = climate;
    this._previousResult = result;
    this._previousConnected = connected;
    this._previousLanguage = lang;

    const needsEntity = typeof this._config.entity !== "string" ||
      !this._config.entity.startsWith("climate.");
    this._nodes.message.hidden = !needsEntity;
    this._nodes.status.hidden = needsEntity;
    this._nodes.readings.hidden = needsEntity;
    if (needsEntity) {
      this._nodes.power.hidden = true;
      this._controller = undefined;
      this._clearCommand();
      this._nodes.message.textContent = labels.select;
      return;
    }

    const attributes = climate?.attributes;
    // The receiver publishes an unknown room temperature when its bus readings time out.
    const hasReadings = connected !== false && Number.isFinite(attributes?.current_temperature) &&
      attributes.hvac_modes?.includes(climate.state);
    this._controller = hasReadings ? climate : undefined;
    const mode = this._controller?.state;
    const status = !hasReadings ? "no_data" : mode === "off" ? "off" :
      mode === "heat" ? "on" : "unverified";
    this._nodes.status.dataset.state = status;
    this._nodes["status-icon"].setAttribute("icon", STATUS_ICONS[status]);
    this._nodes["status-label"].textContent = labels[status];
    for (const role of ["room", "target", "mode", "fan"]) {
      this._nodes[`${role}-label`].textContent = labels[role];
    }

    const format = new Intl.NumberFormat(lang, { maximumFractionDigits: 1 });
    const readings = this._controller?.attributes;
    const inactiveTarget = mode === "fan_only" || mode === "off";
    this._nodes.target.dataset.inactive = String(inactiveTarget);
    this._updateTemperature("room", readings?.current_temperature, readings?.temperature_unit, format);
    this._updateTemperature("target", inactiveTarget ? null : readings?.temperature,
      readings?.temperature_unit, format, inactiveTarget ? labels.inactive : "—");

    this._nodes["mode-icon"].setAttribute("icon", MODE_ICONS[mode] || "mdi:tune-variant");
    this._renderControls(labels, mode, readings?.fan_mode, result);
  }

  _renderControls(labels, mode, fan, result) {
    const climate = this._controller;
    const attributes = climate?.attributes;
    const resultState = result && !["unknown", "unavailable"].includes(result.state)
      ? result.state : undefined;
    if (this._command && this._command.climateId !== climate?.entity_id) {
      this._clearCommand();
    }
    if (this._commandNotice && result !== this._commandNotice.previousResult) {
      this._commandNotice = undefined;
    }
    if (this._command) {
      const newResult = resultState && result !== this._command.previousResult &&
        !WAITING_STATES.has(resultState);
      const observedChange = !WAITING_STATES.has(resultState) &&
        this._matchesRequest(climate, this._command);
      if (newResult || observedChange) {
        this._clearCommand();
        if (observedChange && !newResult) {
          this._commandNotice = { message: "confirmed", previousResult: result };
        }
      }
    }
    const busy = !!this._command || (WAITING_STATES.has(resultState) && !this._commandNotice);
    const modes = attributes?.hvac_modes.filter((option) => {
      if (mode === "off") return option === "off" || option === "heat";
      return option !== "off" || mode === "heat";
    });
    const powerMode = mode === "off" ? "heat" : "off";
    const canSwitchPower = modes?.includes(powerMode);
    this._nodes.power.hidden = !climate;
    this._nodes.power.disabled = busy || !canSwitchPower;
    this._nodes.power.title = canSwitchPower ? "" : labels.power_heat_only;
    this._nodes["power-label"].textContent = canSwitchPower
      ? labels[mode === "off" ? "turn_on" : "turn_off"]
      : labels.power;
    const fans = (attributes?.supported_features & FAN_MODE) && !["off", "dry"].includes(mode)
      ? attributes.fan_modes?.filter((option) => mode !== "fan_only" || option !== "auto")
      : undefined;
    this._renderSelect("mode", labels, modes, mode, busy);
    this._renderSelect("fan", labels, fans, fan, busy);
    this._targetSteps = this._temperatureSteps(climate);
    this._nodes.stepper.hidden = !this._targetSteps;
    for (const role of ["decrease", "increase"]) {
      const button = this._nodes[role];
      button.setAttribute("aria-label", labels[role]);
      button.disabled = busy || this._targetSteps?.[role] === undefined;
    }
    const message = this._commandNotice
      ? labels[this._commandNotice.message]
      : busy ? labels.waiting : labels[RESULT_LABELS[resultState]] || resultState || "";
    const display = this._nodes["command-result"];
    display.hidden = !climate || !message;
    if (display.textContent !== message) display.textContent = message;
  }

  _renderSelect(role, labels, options, value, busy) {
    const display = this._nodes[`${role}-value`];
    const select = this._nodes[`${role}-control`];
    const label = labels[value] ?? value ?? "—";
    display.hidden = !!options?.length;
    display.textContent = label;
    select.hidden = !display.hidden;
    if (select.hidden) return;
    const choices = options.includes(value) ? options : [value ?? "", ...options];
    const choiceLabels = choices.map((choice) => labels[choice] ?? (choice || "—"));
    if (select.options.length !== choices.length ||
        choices.some((choice, index) => select.options[index].value !== choice ||
          select.options[index].text !== choiceLabels[index])) {
      select.replaceChildren(...choices.map((choice, index) => new Option(choiceLabels[index], choice)));
    }
    select.value = value ?? "";
    select.options[0].disabled = !options.includes(choices[0]);
    select.disabled = busy;
  }

  _temperatureSteps(climate) {
    if (!climate || ["off", "fan_only"].includes(climate.state)) return undefined;
    const { supported_features, temperature, min_temp, max_temp, target_temp_step, temperature_unit } =
      climate.attributes;
    if (!(supported_features & TARGET_TEMPERATURE) ||
        ![temperature, min_temp, max_temp, target_temp_step].every(Number.isFinite) ||
        target_temp_step <= 0) return undefined;

    // ESPHome publishes whole Celsius setpoints. HA converts and rounds climate temperatures in °F,
    // but its target_temp_step still describes the ESPHome step in °C.
    const fahrenheit = temperature_unit === "°F";
    const toCelsius = (value) => fahrenheit ? Math.round((value - 32) / 1.8) : value;
    const toDisplayUnit = (value) => Number((fahrenheit ? value * 1.8 + 32 : value).toFixed(2));
    const current = toCelsius(temperature);
    const minimum = toCelsius(min_temp);
    const maximum = toCelsius(max_temp);
    return {
      decrease: current > minimum ? toDisplayUnit(Math.max(minimum, current - target_temp_step)) : undefined,
      increase: current < maximum ? toDisplayUnit(Math.min(maximum, current + target_temp_step)) : undefined,
    };
  }

  _matchesRequest(climate, { field, value }) {
    if (field === "hvac_mode") return climate.state === value;
    if (field === "fan_mode") return climate.attributes.fan_mode === value;
    const tolerance = climate.attributes.temperature_unit === "°F" ? 0.51 : 0.01;
    return Math.abs(climate.attributes.temperature - value) < tolerance;
  }

  _clearCommand() {
    clearTimeout(this._command?.timer);
    this._command = undefined;
    this._commandNotice = undefined;
  }

  async _send(field, value) {
    const climate = this._controller;
    if (!climate || this._command ||
        (WAITING_STATES.has(this._previousResult?.state) && !this._commandNotice) ||
        value === undefined || value === "" || this._matchesRequest(climate, { field, value })) return;

    this._commandNotice = undefined;
    const command = {
      climateId: climate.entity_id, previousResult: this._previousResult, field, value,
      timer: setTimeout(() => this._commandFailed(command, "unconfirmed"), 6000),
    };
    this._command = command;
    this._render(true);
    try {
      await this._hass.callService("climate", `set_${field}`, { [field]: value }, {
        entity_id: climate.entity_id,
      });
    } catch {
      this._commandFailed(command, "failed");
    }
  }

  _commandFailed(command, message) {
    if (command !== this._command) return;
    this._clearCommand();
    this._commandNotice = { message, previousResult: this._previousResult };
    this._render(true);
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
    description: "Hitachi readings and climate controls for compatible ESPHome receivers.",
  });
}
