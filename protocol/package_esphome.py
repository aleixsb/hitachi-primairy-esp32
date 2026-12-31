"""Create deterministic ESPHome source bundles. Only the files below ship."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SOURCE = Path(__file__).resolve().parent / 'esphome'
PROFILES = {
    'proxy': ('primairy-proxy.yaml', 'primairy.h'),
    'cyd': ('primairy-cyd-controller.example.yaml', 'primairy-cyd-control.yaml',
            'primairy-cyd-rx.yaml', 'primairy.h', 'primairy-cyd-control-ui.yaml',
            'primairy-cyd-room.yaml', 'primairy-cyd-room-bme680.yaml'),
}


def package(version, output):
    if len(version.split('.')) != 3 or not all(n.isdigit() for n in version.split('.')):
        raise ValueError('Use a numeric major.minor.patch version')
    output.mkdir(parents=True, exist_ok=True)
    for profile, files in PROFILES.items():
        dest = output / f'primairy-{profile}-esphome-{version}.zip'
        with ZipFile(dest, 'w') as bundle:
            for filename in files:
                bundle.writestr(ZipInfo(filename), (SOURCE / filename).read_bytes(),
                                compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(dest) as bundle:
            assert bundle.namelist() == list(files)
            for filename in files:
                assert bundle.read(filename) == (SOURCE / filename).read_bytes()
        print(dest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    package(args.version, args.output)
