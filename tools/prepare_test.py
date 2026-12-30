#!/usr/bin/env python3
"""Local stable/beta signing helper. Does not publish or upload secret keys."""
from pathlib import Path
import shutil
import subprocess
import sys
import os

ROOT=Path(__file__).resolve().parents[1]
VERSION=(ROOT/"VERSION").read_text().strip()
KEY_DIR=Path.home()/"PHANTOM-MESH-Keys"
OUTPUT=Path.home()/("PHANTOM-MESH-OTA-"+VERSION)
IMAGE=ROOT/"dist"/"PHANTOM-MESH-TDeck-OTA.bin"
RELEASE=OUTPUT/"GitHub-Release"
SD=OUTPUT/"SD-Karte"/"phantom-ota"

def run(*args):
    subprocess.run([sys.executable,str(ROOT/"tools"/"release.py"),*map(str,args)],check=True)

def main(channel=None):
    global OUTPUT, RELEASE, SD
    if channel is None:
        print("1 - NORMAL / STABLE (für alle)\n2 - BETA (nur manuell / Admin)")
        selection=input("Auswahl [1/2]: ").strip()
        channel={"1":"stable","2":"beta"}.get(selection)
    if channel not in ("stable","beta"):
        raise SystemExit("Keine gültige Auswahl. Abbruch ohne Dateien.")
    OUTPUT=Path.home()/("PHANTOM-MESH-OTA-"+VERSION)/channel
    RELEASE=OUTPUT/"GitHub-Release"
    SD=OUTPUT/"SD-Karte"/"phantom-ota"
    tag="v"+VERSION if channel=="stable" else "beta"
    if not IMAGE.is_file():
        raise SystemExit("OTA-BIN fehlt im dist-Ordner. Bitte zuerst das vollständige Projekt entpacken.")
    if ROOT==KEY_DIR.resolve() or ROOT in KEY_DIR.resolve().parents:
        raise SystemExit("Der Schlüsselordner darf nicht im Repository liegen.")
    if ROOT==OUTPUT.resolve() or ROOT in OUTPUT.resolve().parents:
        raise SystemExit("Der Ausgabeordner darf nicht im Repository liegen.")
    private=KEY_DIR/"private.pem"
    public=KEY_DIR/"public.pem"
    if not private.exists() and not public.exists():
        print("Einmalig eigenen privaten Schluessel erzeugen. Das Passwort NICHT weitergeben.")
        run("keygen","--out-dir",KEY_DIR)
    elif not private.is_file() or not public.is_file():
        raise SystemExit("Schluesselpaar unvollstaendig. Keine automatische Neuerstellung; zuerst Sicherung pruefen.")
    else:
        print("Vorhandener eigener Schluessel wird verwendet.")
    if RELEASE.exists() and any(RELEASE.iterdir()):
        print("Vorhandenes Release wird geprueft, nicht ueberschrieben.")
        run("verify","--dir",RELEASE,"--version",VERSION,"--channel",channel,"--key",public)
        if (RELEASE/"PHANTOM-MESH-TDeck-OTA.bin").read_bytes()!=IMAGE.read_bytes():
            raise SystemExit("Das vorhandene signierte Release stammt aus einem anderen Build. Nicht automatisch ersetzen.")
    else:
        run("sign","--bin",IMAGE,"--version",VERSION,"--channel",channel,"--key",private,"--out",RELEASE)
        run("verify","--dir",RELEASE,"--version",VERSION,"--channel",channel,"--key",public)
    SD.mkdir(parents=True,exist_ok=True)
    copy=SD/"public.pem"
    if copy.exists() and copy.read_bytes()!=public.read_bytes():
        raise SystemExit("Andere public.pem im SD-Ausgabeordner. Kein Ueberschreiben.")
    if not copy.exists():
        shutil.copyfile(public,copy)
    print("\nFERTIG: ",OUTPUT)
    print("SD-Karte: Nur den Ordner phantom-ota aus SD-Karte auf microSD kopieren.")
    print("GitHub-Release: Tag "+tag)
    print("Normales Release / Latest" if channel=="stable" else "Pre-release / Nicht als Latest")
    print("Die drei Dateien aus GitHub-Release unverändert anhängen.")
    print("https://github.com/pherrmann31/PHANTOM-MESH/releases/new")
    print("Privater Schluessel: "+str(private)+" (NICHT hochladen, offline sichern).")
    if os.name=="nt":
        os.startfile(str(OUTPUT))

if __name__=="__main__":
    main()
