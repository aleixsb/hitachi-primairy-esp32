#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <limits>

namespace primairy {

// Cada sentit té el seu propi lector. Consumeix fragments d'UART.
// La funció de retorn rep un punter vàlid només durant la crida.
class Reader {
 public:
  template<class Callback>
  void push(uint8_t b, Callback report) {
    if (b == 0x7e) {
      count_ = 1;
      data_[0] = b;
      escape_ = false;
      return;
    }
    if (!count_) return;
    if (escape_) {
      escape_ = false;
      if (b != 0x5e && b != 0x5d) { count_ = 0; return; }
      b ^= 0x20;
    } else if (b == 0x7d) {
      escape_ = true;
      return;
    }
    data_[count_++] = b;
    const size_t n = size_t(data_[1]) + 1;
    if (n != 7 && n != 8 && n != 29 && n != 35) { count_ = 0; return; }
    if (count_ < n) return;
    count_ = 0;
    uint16_t sum = 0;
    for (size_t j = 1; j < n-2; ++j) sum += data_[j];
    // La suma inclou la longitud. El byte menys significatiu va primer.
    const uint16_t received = data_[n-2] | (uint16_t(data_[n-1]) << 8);
    const bool known =
        (n == 7  && data_[2] == 0x03 && data_[3] == 0x17) ||
        (n == 8  && data_[2] == 0x83 && data_[3] == 0x17) ||
        (n == 29 && data_[2] == 0x01 &&
         (data_[3] == 0x06 || data_[3] == 0x11 || data_[3] == 0x12)) ||
        (n == 35 && data_[2] == 0x01 && data_[3] == 0x02);
    if (known && sum == received) report(data_.data(), n);
  }

  static float ambient(const uint8_t *p, size_t n) {
    if (n != 8 && n != 29 && n != 35) return std::numeric_limits<float>::quiet_NaN();
    const size_t i = n == 8 ? 4 : 7;
    return (p[i] + 256 * p[i+1]) * 0.1f - 50.0f;
  }
  static float consigna(const uint8_t *p) { return p[6] * 0.5f - 20.0f; }

  static const char *funcio(uint8_t b) {
    switch (b) {
      case 0x06: return "MODE";
      case 0x11: return "FAN";
      case 0x12: return "SET";
      default: return "Desconeguda";
    }
  }

  // El mode AUTO té ordres i estats diferents (TX 11 i RX 12).
  static const char *mode(uint8_t state, bool tx = false) {
    if (tx && (state & 0x9f) == 0x12) return "Automàtic";
    switch (state & 0x9f) {  // Treu només els bits 5 i 6 del ventilador.
      case 0x02: return "Ventilació";
      case 0x06: return "Calefacció";
      case 0x0a: return "Fred";
      case 0x0e: return "Deshumidificació";
      case 0x1e: return "Automàtic";
      default: return "Desconegut";
    }
  }
  static const char *ventilador(uint8_t state) {
    switch (state & 0x60) {
      case 0x20: return "Alta";
      case 0x40: return "Baixa";
      case 0x60: return "Mitjana";
      default: return "Automàtica";
    }
  }
  static bool te_consigna(uint8_t state, bool tx = false) {
    const uint8_t code = state & 0x9f;
    return code == 0x06 || code == 0x0a || code == 0x0e || code == 0x1e || (tx && code == 0x12);
  }

 private:
  std::array<uint8_t, 35> data_{};
  size_t count_{0};
  bool escape_{false};
};
}  // namespace primairy
