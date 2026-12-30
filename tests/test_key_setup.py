"""Simulate the one-time Windows workflow, never contact GitHub."""
from pathlib import Path
import tempfile,sys,base64,subprocess
from unittest.mock import patch
from cryptography.hazmat.primitives import serialization as s
from cryptography.hazmat.primitives.asymmetric import ec
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import setup_github_key as k
with tempfile.TemporaryDirectory() as temp:
    root=Path(temp); repo=root/"repo";repo.mkdir();keys=root/"PHANTOM-MESH-Keys";keys.mkdir()
    key=ec.generate_private_key(ec.SECP256R1())
    private=key.private_bytes(s.Encoding.PEM,s.PrivateFormat.PKCS8,s.BestAvailableEncryption(b"disposable test password"))
    public=key.public_key().public_bytes(s.Encoding.PEM,s.PublicFormat.SubjectPublicKeyInfo)
    (keys/"private.pem").write_bytes(private);(keys/"public.pem").write_bytes(public)
    uploads=[]
    def mock_run(args,**kw):
        if args[1:3]==["secret","set"]:
            assert args==["gh","secret","set","PHANTOM_SIGNING_KEY_B64","--repo","pherrmann31/PHANTOM-MESH"]
            decoded=s.load_pem_private_key(base64.b64decode(kw["input"]),password=None)
            assert decoded.private_numbers()==key.private_numbers()
            uploads.append(True)
        return subprocess.CompletedProcess(args,0)
    with patch.object(k,"ROOT",repo), patch("pathlib.Path.home",return_value=root),patch("shutil.which",return_value="gh"),patch("subprocess.run",side_effect=mock_run),patch("subprocess.check_output",return_value="pherrmann31\n"),patch("getpass.getpass",return_value="disposable test password"),patch("builtins.input",return_value="JA"):
        k.main()
        assert list(repo.iterdir())==[repo/"release-public.pem"]
        assert (repo/"release-public.pem").read_bytes()==public and (keys/"private.pem").read_bytes()==private
        assert uploads==[True]
        (repo/"release-public.pem").write_bytes(ec.generate_private_key(ec.SECP256R1()).public_key().public_bytes(s.Encoding.PEM,s.PublicFormat.SubjectPublicKeyInfo))
        try:k.main()
        except SystemExit:pass
        else:raise AssertionError("Wrong pinned key accepted")
        assert uploads==[True]
print("PASS: existing key checked; secret only via stdin, no secret files in repo, mismatching public key blocks upload.")
