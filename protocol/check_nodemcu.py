"""Exercise the actual NodeMCU encoder and wire logger with scope and LA data."""
import subprocess
import tempfile
from pathlib import Path
from textwrap import dedent
from decodifica import llegeix, filtra, uart, trames
from kingst import decode

ROOT = Path(__file__).resolve().parent
SOURCE = (ROOT / 'esphome/primairy-proxy.yaml').read_text()


def section(begin, end):
    start = SOURCE.index(begin)
    return dedent(SOURCE[start:SOURCE.index(end, start)])


def run(code, lines):
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / 'proxy-check'
        subprocess.run(['c++', '-std=c++17', '-I', str(ROOT), '-x', 'c++', '-', '-o', str(exe)],
                       input=code, text=True, check=True)
        return subprocess.check_output([exe], input=''.join(lines), text=True).splitlines()


def check():
    body = section('uint8_t frame[29]', 'if (uart_write_bytes(lane.tx, wire, len)')
    code = """
    #include <array>
    #include <cstdio>
    #include <cstdint>
    int main() {
      std::array<uint32_t, 5> cmd{};
      while (scanf("%u %u %u %u", &cmd[1], &cmd[2], &cmd[3], &cmd[4]) == 4) {
    """ + body + """
        for (int j=0; j<len; ++j) printf("%02x", wire[j]);
        puts("");
      }
    }
    """
    captures = [(p, wire) for path in (ROOT / 'captures/kingst').glob('*.kvdat')
                for _, _, kind, p, wire in decode(path) if kind != 'raw']
    assert len(captures) == 2502
    cases = [p for p, _ in captures if len(p) == 29]
    for num in (3, 5, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17):
        path = ROOT / 'captures' / f'tx_{num:02}.csv'
        _, v, dt = llegeix(path, 'CH1')
        groups = list(trames(list(uart(filtra(v, dt), dt, 0.07, 7800)), dt, 7800))
        assert len(groups) == 1 and groups[0][3]
        cases.append(bytes(groups[0][1]))
    assert len(cases) == 30 and {p[3] for p in cases} == {1, 6, 17, 18}
    for raw in [0x27d, 0x27e, 0x2db]:
        p = bytearray(cases[0])
        p[7:9] = raw.to_bytes(2, 'little')
        p[-2:] = sum(p[1:-2]).to_bytes(2, 'little')
        cases.append(bytes(p))
    args = [f"{p[4]} {p[6]} {int.from_bytes(p[7:9], 'little')} {p[3]}\n" for p in cases]
    output = run(code, args)
    assert len(output) == len(cases)
    for ref, line in zip(cases, output):
        wire = ref[:1] + ref[1:].replace(b'\x7d', b'\x7d\x5d').replace(b'\x7e', b'\x7d\x5e')
        assert bytes.fromhex(line) == wire
    print('NodeMCU encoder: 30 captured commands and 3 synthetic cases passed')

    tap = section('struct Tap {', 'static Tap taps')
    code = """
    #include <cstdio>
    #include <cstdint>
    #include <cassert>
    int main() {
    """ + tap + """
      Tap tap;
      unsigned len, byte;
      while (scanf("%u", &len) == 1) {
        const char *quality = nullptr;
        for (unsigned j = 0; j < len; ++j) {
          assert(!quality && scanf("%02x", &byte)==1);
          quality = tap.push(byte, j);
          assert(tap.wire[j] == byte);
        }
        assert(tap.used == len && quality);
        printf("%s ", quality);
        for (size_t j=0; j<tap.n; ++j) printf("%02x", tap.data[j]);
        puts("");
        tap.clear();
      }
    }
    """
    bad = [('CHECKSUM', '7e04808401'), ('ESCAPE', '7e047d01'), ('LENGTH', '7e02'),
           ('RAW', 'ab' * 64)]
    args = [f'{len(w)} {w.hex()}\n' for p, w in captures]
    args.extend(f'{len(w)//2} {w}\n' for _, w in bad)
    output = run(code, args)
    assert output[:len(captures)] == ['OK ' + p.hex() for p, w in captures]
    assert [s.split()[0] for s in output[len(captures):]] == [k for k, _ in bad]
    print('NodeMCU logger: 2502 captured frames and 4 diagnostic cases passed')

    harness = (ROOT / 'check_proxy_controls.cpp').read_text()
    control = SOURCE[SOURCE.index('using namespace esphome::climate;', SOURCE.index('    on_control:')):]
    loop = section('if (!id(observations)) return;', '\nesp32:')
    harness = harness.replace('// INSERT_CONTROL', control).replace('// INSERT_LOOP', loop)
    print(*run(harness.replace('id(hitachi).', 'hitachi->'), []))


if __name__ == '__main__':
    check()
