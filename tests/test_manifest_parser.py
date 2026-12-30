"""Compile the actual embedded strict manifest parser as host code.
Usage: python tests/test_manifest_parser.py path/to/PhantomUpdate.cpp
"""
import sys, subprocess, tempfile
from pathlib import Path
source=Path(sys.argv[1]).read_text()
body=source[source.index('bool version('):source.index('std::string key()')]
current='constexpr char current[]="'+sys.argv[2]+'";'; assert 'PHANTOM_RELEASE_VERSION' in source
struct=source[source.index('struct Manifest {'):source.index('struct Candidate')]
test=r'''
#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>
''' + current + struct + body + r'''
int main(){
    unsigned a,b,c; assert(version(current,a,b,c));
    std::string next=std::to_string(a)+"."+std::to_string(b)+"."+std::to_string(c+1);
    std::string raw="PHANTOM-MESH-OTA-1\nversion="+next+"\nchannel=stable\ntarget=t-deck-tft\nsize=4256928\nsha256="+std::string(64,'a')+"\n";
    Manifest m; assert(parse(raw,m));
    auto reject=[&](std::string from,std::string to){auto s=raw;s.replace(s.find(from),from.size(),to);assert(!parse(s,m));};
    reject(next,current);reject(next,"0.0.0");reject(next,"099.1.1");
    reject("stable","nightly");reject("stable","beta");reject("t-deck-tft","t-deck-epaper");
    reject("4256928","6553601");reject("4256928","0004256928");
    reject("4256928","1"); reject(std::string(64,'a'),std::string(64,'g'));
    assert(!parse(raw+"\n",m)); assert(!parse(raw.substr(0,raw.size()-1),m));
    puts("PASS: tatsächlicher C++-Manifestparser: gültige neue Version, Ablehnung gleicher/älterer Version, Ziel/Kanal/Länge/Hashsyntax und zusätzliche Bytes.");
}
'''
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
    path=Path(temp); (path/'test.cpp').write_text(test)
    subprocess.run(['g++','-std=c++17',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
