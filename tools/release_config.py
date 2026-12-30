"""Generate an unambiguous firmware version from VERSION."""
from pathlib import Path
import argparse,re
def generate(version,target):
    if not re.fullmatch(r"(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})",version):
        raise ValueError("VERSION ungültig")
    Path(target).write_text('#pragma once\n#define PHANTOM_RELEASE_VERSION "'+version+'"\n',encoding='ascii')
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument('version');p.add_argument('target')
    a=p.parse_args();generate(a.version,a.target)
