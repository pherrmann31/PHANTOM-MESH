"""Exercise both release choices using disposable credentials only."""
import sys,tempfile,getpass
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import prepare_test as p, release
def main():
    image=Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
        root=Path(temp)
        p.KEY_DIR=root/"keys"
        p.IMAGE=image
        original_home=Path.home
        original_prompt=getpass.getpass
        Path.home=classmethod(lambda cls:root)
        getpass.getpass=lambda _: "disposable-test-password"
        def run(*args):
            old=sys.argv;sys.argv=["release.py",*map(str,args)]
            try:release.main()
            finally:sys.argv=old
        p.run=run
        try:
            p.main("stable")
            original=(p.KEY_DIR/"public.pem").read_bytes()
            p.main("beta")
            p.main("stable")
            for channel in ("stable","beta"):
                folder=root/("PHANTOM-MESH-OTA-"+p.VERSION)/channel
                files=folder/"GitHub-Release"
                assert set(x.name for x in files.iterdir())=={"PHANTOM-MESH-TDeck-OTA.bin","phantom.manifest","phantom.sig"}
                assert ("channel="+channel+"\n").encode() in (files/"phantom.manifest").read_bytes()
                assert (files/"PHANTOM-MESH-TDeck-OTA.bin").read_bytes()==image.read_bytes()
                assert (folder/"SD-Karte"/"phantom-ota"/"public.pem").read_bytes()==original
                assert not (folder/"SD-Karte"/"phantom-ota"/"private.pem").exists()
            assert (p.KEY_DIR/"public.pem").read_bytes()==original
        finally:
            Path.home=original_home
            getpass.getpass=original_prompt
    print("PASS: Stable/Beta separat signiert und geprüft; gleicher öffentlicher Schlüssel, keine privaten Schlüssel in Ausgaben.")
if __name__=="__main__":main()
