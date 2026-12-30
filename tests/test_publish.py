import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from publish_release import decision
def r(v,d=False,p=False):return dict(tag_name=v,draft=d,prerelease=p)
assert decision("3.0.2",[r("v3.0.1"),r("beta",p=True)])=="publish"
assert decision("3.0.2",[r("v3.0.2")])=="skip"
for rows in ([r("v3.0.2",d=True)],[r("v3.0.2",p=True)],[r("v3.0.10")]):
    try:decision("3.0.2",rows)
    except ValueError:pass
    else:raise AssertionError("existing or older release not blocked")
print("PASS: release only for a new version, no overwriting, no downgrade, draft conflict blocked.")
