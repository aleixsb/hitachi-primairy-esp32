"""Verify KiCad XML export against the intended connectivity and assembly options."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

def check(xml):
    if not __debug__:
        raise SystemExit("Run this check without Python optimizations.")
    root = ET.parse(xml)
    comps = {c.attrib['ref']: c for c in root.findall('components/comp')}
    pins = {}
    canonical = {}
    for net in root.findall('nets/net'):
        full = net.attrib['name']
        name = 'NC' if full.startswith('unconnected-') else full.split('/')[-1]
        if name != 'NC':
            assert canonical.setdefault(name, full) == full, (name, full)
        for node in net.findall('node'):
            key = node.attrib['ref'], node.attrib['pin']
            assert key not in pins, key
            pins[key] = name
    expected = {}
    dnp = {ref for ref, c in comps.items() if c.find("property[@name='dnp']") is not None}
    assert dnp == {'F1','F2','U3','C2','D2','J3','R1','R22','R23'}, dnp
    rows = Path(__file__).with_name('connections.tsv').read_text().splitlines()[1:]
    refs = {row.split('\t', 1)[0] for row in rows}
    assert len(refs) == len(rows) and refs.issubset(comps)
    assert set(comps) - refs <= {'H1','H2','H3','H4'}, set(comps) - refs
    for row in rows:
        ref, value, fit, mpn, *pairs = row.split('\t')
        assert comps[ref].findtext('value') == value, ref
        assert (ref in dnp) == (fit == 'DNP'), ref
        if mpn:
            assert comps[ref].findtext("fields/field[@name='MPN']") == mpn, ref
        for pair in pairs:
            number, name = pair.split('=')
            expected[ref, number] = name
    diff = [(k, expected.get(k), pins.get(k)) for k in set(expected) | set(pins)
            if expected.get(k) != pins.get(k)]
    assert not diff, diff
    # From the G6K-2P (non-Y) terminal drawing, Omron p6. Common goes to
    # receiver, NC to the original source, NO to the separately linked TX.
    for common, nc, no, sink, source, link in (
        ('11','12','14',('J1','3'),('J2','3'),'R22'),
        ('21','22','24',('J2','4'),('J1','4'),'R23')):
        assert pins['K1', common] == pins[sink]
        assert pins['K1', nc] == pins[source]
        assert pins['K1', no] == pins[link, '2']
        assert len({pins['K1', p] for p in (common, nc, no)}) == 3
    assert pins['J1','2'] == pins['J2','2'] == '+12V'
    assert pins['J1','1'] == pins['J2','1'] == 'GND'
    print(f"Matched {len(rows)} electrical parts, {len(pins)} pins and {len(dnp)} DNP flags.")
    print("Both bypass paths and power pass-through agree with the relay model.")

if __name__ == '__main__':
    check(sys.argv[1])
