#pragma once

// Model fora de línia del HCWA21NEWH. Només retorna bytes lògics.
// No controla cap UART. No inclou ON/OFF ni cap accés al maquinari.
#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>

namespace primairy {

enum class Funcio : uint8_t { Mode = 0x06, Fan = 0x11, Set = 0x12 };
enum class Mode : uint8_t {
  Ventilacio = 0x02, Calor = 0x06, Fred = 0x0a, Sec = 0x0e, Auto = 0x12
};
enum class Fan : uint8_t { Auto = 0, Alta = 0x20, Baixa = 0x40, Mitjana = 0x60 };

struct Ordre {
  Funcio funcio;
  Mode mode;
  Fan fan;
  int registre_set;  // °C. En ventilació es conserva el valor anterior, sense aplicar-lo.
  int ambient_deci;  // 235 per a 23,5 °C
};

using TramaTX = std::array<uint8_t, 29>;

inline std::optional<TramaTX> model_tx(const Ordre &o) {
  if (o.registre_set < 16 || o.registre_set > 30 ||
      o.ambient_deci < -200 || o.ambient_deci > 600) return std::nullopt;
  if (o.mode == Mode::Ventilacio && (o.funcio == Funcio::Set || o.fan == Fan::Auto))
    return std::nullopt;
  if (o.mode == Mode::Sec && (o.fan != Fan::Auto || o.funcio == Funcio::Fan))
    return std::nullopt;
  TramaTX a{0x7e, 0x1c, 0x01};
  a[3] = static_cast<uint8_t>(o.funcio);
  a[4] = static_cast<uint8_t>(o.mode) | static_cast<uint8_t>(o.fan);
  a[6] = static_cast<uint8_t>(2 * (o.registre_set + 20));
  const auto ambient = static_cast<uint16_t>(o.ambient_deci + 500);
  a[7] = static_cast<uint8_t>(ambient);
  a[8] = static_cast<uint8_t>(ambient >> 8);
  // Constants observades a totes les ordres completes d'aquest comandament.
  // La seva funció exacta es desconeix.
  a[23] = 0x38;
  a[24] = 0x68;
  uint16_t suma = 0;
  for (std::size_t i = 1; i < a.size() - 2; ++i) suma += a[i];
  a[27] = static_cast<uint8_t>(suma);
  a[28] = static_cast<uint8_t>(suma >> 8);
  return a;
}

}  // namespace primairy
