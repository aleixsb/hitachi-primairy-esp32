// Host harness. check_nodemcu.py supplies both lambdas directly from ESPHome.
#include "esphome/primairy.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <deque>
#include <optional>
#include <string>
#include <vector>

#define ESP_LOGI(...) ((void)0)
#define ESP_LOGW(...) ((void)0)
#define ESP_LOGE(...) ((void)0)
#define id(name) name
namespace esphome::climate {
enum ClimateMode {CLIMATE_MODE_OFF,CLIMATE_MODE_HEAT,CLIMATE_MODE_COOL,CLIMATE_MODE_AUTO,
                  CLIMATE_MODE_FAN_ONLY,CLIMATE_MODE_DRY};
enum ClimateFanMode {CLIMATE_FAN_AUTO,CLIMATE_FAN_HIGH,CLIMATE_FAN_LOW,CLIMATE_FAN_MEDIUM};
}
using namespace esphome::climate;

struct Call {
  std::optional<ClimateMode> mode = {};
  std::optional<ClimateFanMode> fan = {};
  std::optional<float> temp = {};
  auto get_mode() const { return mode; }
  auto get_fan_mode() const { return fan; }
  auto get_target_temperature() const { return temp; }
};
struct Entity {
  bool state = true;
  std::string text;
  void publish_state(bool b) { state = b; }
  void publish_state(float) {}
  void publish_state(const char *s) { text = s; }
} bridge_ready, full_log, mode_text, fan_text, wall_temp, unit_temp, target, wall_command, ha_command, outcome;
struct Climate {
  ClimateMode mode = CLIMATE_MODE_OFF;
  ClimateFanMode fan_mode = CLIMATE_FAN_AUTO;
  float target_temperature = NAN;
  void publish_state() {}
} device;
auto *hitachi = &device;
bool has_status, busy;
uint32_t clock_ms=1000, request_time, status_time, control_id, frame_errors, dropped_samples;
uint32_t queries, pairs, status_count, wall_keys, injections, ack_count;
uint32_t millis() { return clock_ms; }
std::array<uint8_t,3> intent;
using Msg = std::array<uint32_t,3>;
using Cmd = std::array<uint32_t,5>;
std::deque<Msg> samples;
auto *observations = &samples;
std::deque<Cmd> commands;
constexpr bool pdTRUE = true;
bool xQueueSend(std::deque<Cmd>& queue, Cmd *cmd, int) {
  if (!queue.empty()) return false;
  queue.push_back(*cmd);
  return true;
}
bool xQueueReceive(std::deque<Msg> *q, Msg *item, int) {
  if (q->empty()) return false;
  *item = q->front();
  q->pop_front();
  return true;
}
size_t uxQueueMessagesWaiting(std::deque<Msg> *q) { return q->size(); }
void control(Call x) {
  // INSERT_CONTROL
}
void loop() {
  // INSERT_LOOP
}
void feed(unsigned side, std::vector<uint8_t> bytes) {
  ++clock_ms;
  for (auto b:bytes) samples.push_back({side,b,clock_ms});
  loop();
}
void status(uint8_t state, uint8_t set) {
  clock_ms += 300;
  std::vector<uint8_t> p{0x7e,34,1,2,state,0,set,0xd7,2};
  p.resize(35);
  unsigned sum = 0;
  for (unsigned j=1; j<33; ++j) sum += p[j];
  p[33] = sum & 255;
  p[34] = sum >> 8;
  feed(0,p);
}
void room() {
  feed(0,{0x7e,6,3,0x17,0,0x20,0});
  clock_ms += 60;
  feed(1,{0x7e,7,0x83,0x17,0xd7,2,0x7a,1});
}
void exercise(Call call, unsigned op, uint8_t tx, uint8_t rx, uint8_t set=82) {
  room();
  status(6,82);
  control(call);
  status(6,82);
  assert(commands.size()==1);
  auto cmd = commands.front();
  commands.pop_front();
  assert(cmd[1]==tx && cmd[2]==set && cmd[3]==0x2d7 && cmd[4]==op);
  assert(device.mode==CLIMATE_MODE_HEAT && device.target_temperature==21);
  samples.push_back({2,set,clock_ms});
  loop();
  feed(0,{0x7e,4,0x80,0x84,0});
  assert(busy && device.target_temperature==21);
  status(rx,set);
  assert(!busy && outcome.text=="Confirmada per la unitat");
}
int main() {
  control({{}, {}, 22});
  assert(!busy);
  exercise({{}, {}, 22},0x12,6,6,84);
  exercise({{}, CLIMATE_FAN_MEDIUM},0x11,0x66,0x66);
  exercise({CLIMATE_MODE_AUTO},6,0x12,0x1e);
  exercise({CLIMATE_MODE_COOL, CLIMATE_FAN_LOW, 25},6,0x4a,0x4a,90);
  exercise({CLIMATE_MODE_FAN_ONLY},6,0x22,0x22);
  exercise({CLIMATE_MODE_DRY},6,14,14);
  exercise({CLIMATE_MODE_OFF},1,4,4);
  assert(device.mode==CLIMATE_MODE_OFF && ack_count==7);
  control({{}, {}, 31});
  assert(!busy);
  status(6,82);
  control({{}, {}, 23});
  feed(1,{0x7e,0x1c,1,0x11,0x26,0,0x52,0xd7,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0x38,0x68,0,0,0x1f,2});
  assert(!busy && wall_keys==1 && commands.empty());
  control({{}, {}, 23});
  clock_ms += 1900;
  loop();
  assert(!busy && commands.empty());
  feed(1,{0x7e,0x1c,1});
  clock_ms += 30;
  loop();
  assert(frame_errors==1);
  clock_ms += 6000;
  loop();
  assert(!has_status && std::isnan(device.target_temperature));
  puts("Proxy control and confirmation scenarios passed");
}
