#!/usr/bin/env python3
"""Prepare PHANTOM MESH from pinned, public upstream source. Never flashes hardware."""
import argparse
import shutil
import subprocess as sp
import sys
from tools.release_config import generate
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FW_REF = '518d1da5acdee1ac7d61f186f7c8f7dc87c5210a'
UI_REF = '71ec6f544dfe6a396304401f98744977e7c5a72d'


def run(*args, cwd=None, capture=False, check=True):
    return sp.run([str(x) for x in args], cwd=cwd, check=check, text=True,
                  stdout=sp.PIPE if capture else None,
                  stderr=sp.PIPE if capture else None)


def checkout(path, url, sha):
    if not path.exists():
        path.mkdir(parents=True)
        run('git', 'init', path)
        run('git', 'remote', 'add', 'origin', url, cwd=path)
        run('git', 'fetch', '--depth', '1', 'origin', sha, cwd=path)
        run('git', 'checkout', '--detach', 'FETCH_HEAD', cwd=path)
    if not (path / '.git').exists():
        raise SystemExit(f'Kein Git-Checkout: {path}. Bitte einen neuen Zielordner verwenden.')
    actual = run('git', 'rev-parse', 'HEAD', cwd=path, capture=True).stdout.strip()
    if actual != sha:
        raise SystemExit(f'Falscher Basis-Commit in {path}: {actual}. Erwartet: {sha}. Keine Dateien verändert.')


def apply(path, patch):
    def git_apply(*opts):
        return run('git', 'apply', *opts, patch, cwd=path, capture=True, check=False)
    if git_apply('--reverse', '--check').returncode == 0:
        print(f'Bereits angewendet: {patch.name}')
        return
    if run('git', 'status', '--porcelain', cwd=path, capture=True).stdout.strip():
        raise SystemExit(f'Lokale Änderungen in {path}. Abbruch, keine Überschreibung.')
    test = git_apply('--check')
    if test.returncode:
        raise SystemExit(f'Patch passt nicht zu {path}:\n{test.stderr}')
    run('git', 'apply', patch, cwd=path)
    print(f'Angewendet: {patch.name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, default=ROOT / 'checkout', help='Zielordner für die Git-Repositories')
    parser.add_argument('--build', action='store_true', help='Firmware nach Vorbereitung mit PlatformIO kompilieren')
    args = parser.parse_args()
    if not shutil.which('git'):
        raise SystemExit('Bitte Git installieren.')
    if args.build and run(sys.executable, '-m', 'platformio', '--version', capture=True, check=False).returncode:
        raise SystemExit('PlatformIO fehlt. Installation: python -m pip install platformio')
    work = args.workspace.resolve()
    fw, ui = work / 'firmware', work / 'device-ui'
    checkout(fw, 'https://github.com/meshtastic/firmware.git', FW_REF)
    checkout(ui, 'https://github.com/meshtastic/device-ui.git', UI_REF)
    run('git', 'submodule', 'update', '--init', '--recursive', '--depth', '1', cwd=fw)
    apply(ui, ROOT / 'patches' / 'device-ui.patch')
    apply(fw, ROOT / 'patches' / 'firmware.patch')
    generate(ROOT / "release-public.pem",(ROOT / "VERSION").read_text().strip(),ui / "source/graphics/TFT/PhantomReleaseConfig.h")
    print(f'PHANTOM MESH: {fw}\nBuildziel: t-deck-tft (LCD T-Deck und Plus)')
    if args.build:
        run(sys.executable, '-m', 'platformio', 'run', '-e', 't-deck-tft', cwd=fw)
        output = fw / '.pio' / 'build' / 't-deck-tft'
        print(f'Build abgeschlossen. Artefaktordner: {output}')
        for p in sorted(output.glob('*.bin')):
            print(f'  {p.name} ({p.stat().st_size} Bytes)')
        print('Kein Flashvorgang ausgeführt. Vor Installation Sicherung und Hardware-/Image-Prüfung.')
    else:
        print('Nur Quellcode vorbereitet. Bauen: python setup.py --build')


if __name__ == '__main__':
    try:
        main()
    except sp.CalledProcessError as e:
        raise SystemExit(f'Befehl fehlgeschlagen (Exitcode {e.returncode}): {e.cmd}') from e
