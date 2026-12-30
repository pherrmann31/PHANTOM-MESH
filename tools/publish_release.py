"""Publish only a newer version; all assets are uploaded to a draft before making it Latest."""
import json, os, re, subprocess, sys
from pathlib import Path

REPO="pherrmann31/PHANTOM-MESH"
def gh(*args, capture=False):
    return subprocess.run(["gh",*args,"--repo",REPO],check=True,text=True,stdout=subprocess.PIPE if capture else None).stdout

def releases():
    # gh api has no --repo; the explicit endpoint is the authorization scope.
    p=subprocess.run(["gh","api",f"repos/{REPO}/releases?per_page=100","--paginate","--slurp"],check=True,text=True,stdout=subprocess.PIPE)
    return [r for page in json.loads(p.stdout) for r in page]

def version_tuple(text):
    if not re.fullmatch(r"(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})",text):
        raise ValueError("VERSION ungültig")
    return tuple(map(int,text.split(".")))

def decision(version,rows):
    target=version_tuple(version)
    for row in rows:
        tag=row["tag_name"]
        if tag=="v"+version:
            if row["draft"] or row["prerelease"]:
                raise ValueError("Tag hat bereits einen Entwurf/Pre-release. Manuell prüfen; nichts überschrieben.")
            return "skip"
    for row in rows:
        tag=row["tag_name"]
        if row["draft"] or row["prerelease"] or not tag.startswith("v"):
            continue
        try: existing=version_tuple(tag[1:])
        except ValueError: continue
        if existing>=target:
            raise ValueError("Eine neuere Version existiert bereits; keine Veröffentlichung.")
    return "publish"

def main():
    action,version=sys.argv[1:3]
    if os.environ.get("GITHUB_REPOSITORY")!=REPO or os.environ.get("GITHUB_REF")!="refs/heads/main":
        raise SystemExit("Veröffentlichung nur im eigenen main-Branch.")
    result=decision(version,releases())
    if action=="check":
        print(result)
        return
    if action!="publish": raise SystemExit("Unbekannte Aktion")
    if result=="skip":
        print("Version bereits veröffentlicht; unverändert.");return
    sha=os.environ["GITHUB_SHA"]
    # Don't publish an obsolete CI run after a newer push to main.
    actual=subprocess.check_output(["gh","api",f"repos/{REPO}/git/ref/heads/main","--jq",".object.sha"],text=True).strip()
    if actual!=sha:
        raise SystemExit("main hat sich geändert. Neuer Workflow übernimmt.")
    folder=Path(sys.argv[3])
    names=("PHANTOM-MESH-UPDATE.pmu","PHANTOM-MESH-TDeck-OTA.bin","phantom.manifest","phantom.sig")
    assert set(p.name for p in folder.iterdir())==set(names)
    tag="v"+version
    gh("release","create",tag,"--draft","--target",sha,"--title","PHANTOM MESH "+version,"--notes","Signiertes PHANTOM MESH Update. PMU für aktuelle Geräte, drei Altdateien nur für die Migration.",*[str(folder/n) for n in names])
    # Publish only if the expected complete asset set was uploaded.
    draft=json.loads(gh("release","view",tag,"--json","isDraft,assets",capture=True))
    expected={n:(folder/n).stat().st_size for n in names}
    observed={a["name"]:a["size"] for a in draft["assets"]}
    if not draft["isDraft"] or observed!=expected:
        raise SystemExit("Release-Entwurf unvollständig; nicht veröffentlicht.")
    gh("release","edit",tag,"--draft=false","--latest")
    print("Veröffentlicht: "+tag)
if __name__=="__main__":
    main()
