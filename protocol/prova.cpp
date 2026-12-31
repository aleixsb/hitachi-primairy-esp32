// Prova el lector de l'ESP32 sense cap dispositiu. Cada línia d'entrada
// conté una trama hexadecimal vàlida, amb els octets separats per espais.
#include "esphome/primairy.h"
#include "model_tx.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

// Valors anotats per funció, mode, velocitat, registre SET i ambient.
// Cada cas s'ha de correspondre byte per byte amb una captura completa.
using namespace primairy;
constexpr Ordre casos[] = {
    {Funcio::Set, Mode::Calor, Fan::Alta, 23, 221},       // TX 03
    {Funcio::Set, Mode::Calor, Fan::Alta, 22, 221},       // TX 05
    {Funcio::Fan, Mode::Calor, Fan::Mitjana, 22, 232},    // TX 07
    {Funcio::Fan, Mode::Calor, Fan::Baixa, 22, 232},      // TX 08
    {Funcio::Fan, Mode::Calor, Fan::Auto, 22, 232},       // TX 09
    {Funcio::Fan, Mode::Calor, Fan::Alta, 22, 232},       // TX 10
    {Funcio::Mode, Mode::Auto, Fan::Alta, 23, 233},       // TX 11
    {Funcio::Mode, Mode::Fred, Fan::Alta, 28, 233},       // TX 12
    {Funcio::Mode, Mode::Sec, Fan::Auto, 23, 233},        // TX 13
    {Funcio::Fan, Mode::Ventilacio, Fan::Mitjana, 23, 234}, // TX 15
    {Funcio::Mode, Mode::Calor, Fan::Mitjana, 22, 234},   // TX 16
    {Funcio::Fan, Mode::Calor, Fan::Alta, 22, 235},       // TX 17
};

static void check_diagnostics() {
  using Kind = Reader::Diagnostic;
  Reader reader;
  std::vector<Kind> events;
  unsigned known = 0;
  auto report = [&](const uint8_t *, size_t) { ++known; };
  auto observe = [&](Kind kind, const uint8_t *, size_t) { events.push_back(kind); };
  auto feed = [&](const std::vector<uint8_t> &wire) {
    for (uint8_t b : wire) reader.push(b, report, observe);
  };
  feed({0xfc, 0x31});                            // Outside the framed protocol.
  feed({0x7e, 0x04, 0x80, 0x84, 0x00});          // Valid ACK, no state update.
  feed({0x7e, 0x04, 0x80, 0x85, 0x00});          // Invalid checksum.
  feed({0x7e, 0x22, 0x01});                      // Truncated on the next delimiter.
  feed({0x7e, 0x22, 0x7d, 0x42});                // Invalid escape.
  feed({0x7e, 0x01});                            // Invalid length.
  feed({0x7e, 0x06, 0x03, 0x17, 0, 0x20, 0});  // Normal ambient query.
  assert(known == 1);
  assert((events == std::vector<Kind>{Kind::Unframed, Kind::Unhandled, Kind::Checksum,
                                     Kind::Truncated, Kind::Escape, Kind::Length}));
}

int main() {
  check_diagnostics();
  std::array<bool, std::size(casos)> trobats{};
  assert(!model_tx({Funcio::Set, Mode::Ventilacio, Fan::Alta, 23, 234}));
  assert(!model_tx({Funcio::Fan, Mode::Sec, Fan::Alta, 23, 234}));
  assert(!model_tx({Funcio::Set, Mode::Calor, Fan::Auto, 31, 234}));
  const auto parcial = model_tx({Funcio::Mode, Mode::Ventilacio, Fan::Alta, 23, 233});
  constexpr uint8_t prefix14[] = {0x7e,0x1c,0x01,0x06,0x22,0,0x56,0xdd,2,0,0,0,0,0};
  assert(parcial && std::equal(std::begin(prefix14), std::end(prefix14), parcial->begin()));
  using R = primairy::Reader;
  for (auto v : {0x06, 0x26, 0x46, 0x66}) {
    assert(std::string(R::mode(v)) == "Calefacció");
    assert(R::te_consigna(v));
  }
  assert(std::string(R::mode(0x0a)) == "Fred");
  assert(std::string(R::mode(0x0e)) == "Deshumidificació");
  assert(std::string(R::mode(0x1e)) == "Automàtic");
  assert(std::string(R::mode(0x32, true)) == "Automàtic");
  assert(std::string(R::mode(0x32)) == "Desconegut");
  assert(R::te_consigna(0x32, true));
  assert(std::string(R::mode(0x2a, true)) == "Fred");
  assert(std::string(R::funcio(0x06)) == "MODE");
  assert(std::string(R::funcio(0x11)) == "FAN");
  assert(std::string(R::funcio(0x12)) == "SET");
  assert(std::string(R::mode(0x00)) == "Desconegut");
  for (auto v : {0x22, 0x62}) {
    assert(std::string(R::mode(v)) == "Ventilació");
    assert(!R::te_consigna(v));
  }
  assert(std::string(R::ventilador(0x06)) == "Automàtica");
  assert(std::string(R::ventilador(0x46)) == "Baixa");
  assert(std::string(R::ventilador(0x66)) == "Mitjana");
  assert(std::string(R::ventilador(0x26)) == "Alta");
  assert(std::string(R::ventilador(0x62)) == "Mitjana");
  assert(std::string(R::ventilador(0x22)) == "Alta");
  std::string line;
  unsigned passed = 0;
  primairy::Reader parser;
  while (std::getline(std::cin, line)) {
    std::istringstream input(line);
    std::vector<uint8_t> frame;
    unsigned digit;
    while (input >> std::hex >> digit) frame.push_back(digit);
    if (frame.empty()) continue;
    assert(frame.size() == 7 || frame.size() == 8 || frame.size() == 29 || frame.size() == 35);
    if (frame.size() == 29) {
      for (size_t i = 0; i < trobats.size(); ++i) {
        const auto model = model_tx(casos[i]);
        if (model && std::equal(frame.begin(), frame.end(), model->begin())) trobats[i] = true;
      }
    }
    unsigned count = 0;
    auto callback = [&](const uint8_t *p, size_t n) {
      assert(std::vector<uint8_t>(p, p+n) == frame);
      auto t = primairy::Reader::ambient(p, n);
      if (n == 7) assert(std::isnan(t));
      else assert(std::isfinite(t) && t > -20 && t < 60);
      if (n == 35 || n == 29) {
        if (p[6] == 0x54) assert(primairy::Reader::consigna(p) == 22);
        if (p[6] == 0x56) assert(primairy::Reader::consigna(p) == 23);
        if (p[7] == 0xd4 && p[8] == 2) assert(std::abs(t - 22.4f) < 0.001f);
        if (p[7] == 0xd8 && p[8] == 2) assert(std::abs(t - 22.8f) < 0.001f);
      }
      ++count;
    };
    // Reprodueix els octets físics, inclosos els escapes de RX 09 i RX 12.
    auto feed = [&](const std::vector<uint8_t> &logical) {
      for (size_t j = 0; j < logical.size(); ++j) {
        uint8_t b = logical[j];
        if (j && (b == 0x7e || b == 0x7d)) {
          parser.push(0x7d, callback);
          b ^= 0x20;
        }
        parser.push(b, callback);
      }
    };
    for (uint8_t v : {0x00, 0x7e, 0xff, 0x70, 0x7e, 0x22, 0x7d, 0x01}) parser.push(v, callback);
    auto corrupt = frame;
    corrupt[4] ^= 0x04;
    feed(corrupt);
    auto high_byte_error = frame;
    high_byte_error.back() ^= 0x01;
    feed(high_byte_error);
    // Recuperació després d'un missatge tallat.
    for (size_t j = 0; j < frame.size() / 2; ++j) parser.push(frame[j], callback);
    assert(count == 0);
    for (int repeat = 0; repeat < 2; ++repeat) feed(frame);
    assert(count == 2);
    ++passed;
  }
  std::cout << passed << " trames provades, amb soroll, error i repetició.\n";
  assert(std::all_of(trobats.begin(), trobats.end(), [](bool hit){ return hit; }));
  std::cout << trobats.size() << " ordres TX reproduïdes íntegrament. TX 14 només parcial.\n";
  return passed ? 0 : 1;
}
