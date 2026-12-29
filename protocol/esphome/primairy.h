#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <limits>

#ifdef USE_LOGGER
#include "esphome/core/hal.h"
#include "esphome/core/log.h"
#endif
#if defined(USE_LOGGER) && defined(USE_API_HOMEASSISTANT_SERVICES)
#include "esphome/components/api/custom_api_device.h"
#endif

namespace primairy {

// Cada sentit té el seu propi lector. Consumeix fragments d'UART.
// La funció de retorn rep un punter vàlid només durant la crida.
class Reader {
 public:
  enum class Diagnostic : uint8_t {
    Unhandled, Checksum, Truncated, Escape, Length, Unframed, Count
  };

  template<class Callback>
  void push(uint8_t b, Callback report) {
    push(b, report, [this](Diagnostic kind, const uint8_t *bytes, size_t size) {
      log_diagnostic(kind, bytes, size);
    });
  }

  template<class Callback, class Observe>
  void push(uint8_t b, Callback report, Observe observe) {
    if (b == 0x7e) {
      if (count_ > 1 || escape_) observe(Diagnostic::Truncated, data_.data(), count_);
      if (raw_count_) observe(Diagnostic::Unframed, raw_.data(), raw_count_);
      raw_count_ = 0;
      count_ = 1;
      data_[0] = b;
      escape_ = false;
      return;
    }
    if (!count_) {
      raw_[raw_count_++] = b;
      if (raw_count_ == raw_.size()) {
        observe(Diagnostic::Unframed, raw_.data(), raw_count_);
        raw_count_ = 0;
      }
      return;
    }
    if (escape_) {
      escape_ = false;
      if (b != 0x5e && b != 0x5d) {
        data_[count_++] = b;
        observe(Diagnostic::Escape, data_.data(), count_);
        count_ = 0;
        return;
      }
      b ^= 0x20;
    } else if (b == 0x7d) {
      escape_ = true;
      return;
    }
    data_[count_++] = b;
    const size_t n = size_t(data_[1]) + 1;
    if (n < 5) {
      observe(Diagnostic::Length, data_.data(), count_);
      count_ = 0;
      return;
    }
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
    if (sum != received) observe(Diagnostic::Checksum, data_.data(), n);
    else if (!known) observe(Diagnostic::Unhandled, data_.data(), n);
    else report(data_.data(), n);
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
  void log_diagnostic(Diagnostic kind, const uint8_t *bytes, size_t size) {
#ifdef USE_LOGGER
    // One entry per category every two seconds per UART reader.
    static constexpr const char *labels[] = {
        "Valid frame without decoder", "Invalid checksum", "Truncated frame",
        "Invalid escape", "Invalid length", "Bytes outside a frame"};
    auto &limit = log_limits_[static_cast<size_t>(kind)];
    const uint32_t now = esphome::millis();
    if (limit.logged && now - limit.last < 2000) {
      if (limit.skipped != UINT32_MAX) ++limit.skipped;
      return;
    }
    char hex[3 * 64 + 1]{};
    static constexpr char digits[] = "0123456789ABCDEF";
    const size_t shown = size < 64 ? size : 64;
    for (size_t i = 0; i < shown; ++i) {
      hex[3 * i] = digits[bytes[i] >> 4];
      hex[3 * i + 1] = digits[bytes[i] & 0x0F];
      if (i + 1 < shown) hex[3 * i + 2] = ' ';
    }
    ESP_LOGD("primairy.rx", "%s (%u bytes, %lu skipped): %s%s",
             labels[static_cast<size_t>(kind)], static_cast<unsigned>(size),
             static_cast<unsigned long>(limit.skipped), hex, size > shown ? " ..." : "");
#ifdef USE_API_HOMEASSISTANT_SERVICES
    // Archive via the existing Home Assistant API action connection.
    static constexpr const char *kinds[] = {
        "unhandled", "checksum", "truncated", "escape", "length", "unframed"};
    std::string record = kinds[static_cast<size_t>(kind)];
    record += '.';
    record += std::to_string(limit.skipped);
    record += '.';
    record.reserve(record.size() + 2 * size);
    for (size_t i = 0; i < size; ++i) {
      record += digits[bytes[i] >> 4];
      record += digits[bytes[i] & 0x0F];
    }
    if (esphome::api::global_api_server && esphome::api::global_api_server->is_connected()) {
      esphome::api::CustomAPIDevice().call_homeassistant_service(
          "shell_command.primairy_archive", {{"record", record}});
    }
#endif
    limit = {now, 0, true};
#else
    (void) kind;
    (void) bytes;
    (void) size;
#endif
  }

#ifdef USE_LOGGER
  struct LogLimit {
    uint32_t last{0};
    uint32_t skipped{0};
    bool logged{false};
  };
  std::array<LogLimit, static_cast<size_t>(Diagnostic::Count)> log_limits_{};
#endif
  std::array<uint8_t, 256> data_{};
  std::array<uint8_t, 32> raw_{};
  size_t count_{0};
  size_t raw_count_{0};
  bool escape_{false};
};
}  // namespace primairy
