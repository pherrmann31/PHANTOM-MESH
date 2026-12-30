"""One-time migration: existing local P-256 key -> public repo file + encrypted GitHub secret."""
from pathlib import Path
import base64, getpass, shutil, subprocess
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec
from release_config import public_bytes

ROOT=Path(__file__).resolve().parents[1]
REPO="pherrmann31/PHANTOM-MESH"
def main():
    keys=Path.home()/"PHANTOM-MESH-Keys"
    if not (keys/"private.pem").is_file() or not (keys/"public.pem").is_file():
        raise SystemExit("Bisheriges Schlüsselpaar fehlt. Nicht neu erzeugen: zuerst vorhandene Sicherung wiederherstellen.")
    gh=shutil.which("gh")
    if not gh:
        raise SystemExit("GitHub CLI fehlt. In PowerShell: winget install --id GitHub.cli -e. Danach Fenster schließen und erneut starten.")
    if subprocess.run([gh,"auth","status","--hostname","github.com"]).returncode:
        subprocess.run([gh,"auth","login","--hostname","github.com","--web"],check=True)
    login=subprocess.check_output([gh,"api","user","--jq",".login"],text=True).strip()
    if login.lower()!="pherrmann31":
        raise SystemExit("Falsches GitHub-Konto. Bitte als pherrmann31 anmelden.")
    print("Ziel: "+REPO+". Der private Schlüssel wird als verschlüsseltes GitHub Actions Secret hinterlegt.")
    if input("Einmalig einrichten? [JA]: ").strip().upper()!="JA":
        raise SystemExit("Abgebrochen.")
    try:
        key=ser.load_pem_private_key((keys/"private.pem").read_bytes(),password=getpass.getpass("Bisheriges Schlüsselpasswort (lokal): ").encode())
    except Exception:
        raise SystemExit("Passwort oder Schlüssel ungültig.") from None
    if not isinstance(key,ec.EllipticCurvePrivateKey) or not isinstance(key.curve,ec.SECP256R1):
        raise SystemExit("P-256-Schlüssel erforderlich.")
    public=public_bytes(keys/"public.pem")
    if key.public_key().public_bytes(ser.Encoding.PEM,ser.PublicFormat.SubjectPublicKeyInfo)!=public:
        raise SystemExit("Öffentlicher und privater Schlüssel passen nicht zusammen.")
    dest=ROOT/"release-public.pem"
    if dest.exists() and public_bytes(dest)!=public:
        raise SystemExit("Anderer öffentlicher Schlüssel im Repository. Abbruch, keine Rotation.")
    secret=base64.b64encode(key.private_bytes(ser.Encoding.PEM,ser.PrivateFormat.PKCS8,ser.NoEncryption()))
    subprocess.run([gh,"secret","set","PHANTOM_SIGNING_KEY_B64","--repo",REPO],input=secret,check=True)
    dest.write_bytes(public)
    print("FERTIG: release-public.pem darf ins Repository. Private Schlüsseldatei bleibt am PC.")
    print("Jetzt GitHub Desktop: Commit to main, Push origin.")
if __name__=="__main__":
    main()
