// Test the actual dashboard control state machine without a browser or an AC.
const assert = require("node:assert/strict");
let Card;
global.HTMLElement = class {};
global.document = {createElement: () => ({})};
global.window = {};
global.customElements = {get: () => undefined, define: (_, ctor) => {Card = ctor;}};
require("../dist/hitachi-primairy-card.js");

const labels = {waiting:"pending", confirmed:"ok", unconfirmed:"timeout", no_data:"offline"};
const card = Object.create(Card.prototype);
card._controller = {entity_id:"climate.proxy",state:"heat",attributes:{hvac_modes:["heat","off"]}};
card._nodes = Object.fromEntries(["power","power-label","stepper","increase","decrease","command-result"]
  .map(k => [k, {setAttribute() {}}]));
card._renderSelect = () => {};
function check(state, disabled, text) {
  card._renderControls(labels,"heat","auto",{state});
  assert.equal(card._nodes.power.disabled, disabled);
  assert.equal(card._nodes["command-result"].textContent, text);
}
card._command = {climateId:"climate.proxy", field:"temperature", value:24};
check("Esperant estat i resposta del comandament",true,"pending");
check("Enviada, pendent de confirmació",true,"pending");
assert.ok(card._command);
check("Confirmada per la unitat",false,"ok");
assert.equal(card._command, undefined);
check("Sense confirmació, sense reintent",false,"timeout");
check("Sense estat recent de la unitat",false,"offline");
check("Ordre enviada, esperant el Hitachi",true,"pending");
check("Confirmada pel Hitachi",false,"ok");
console.log("Proxy and CYD dashboard states passed");
