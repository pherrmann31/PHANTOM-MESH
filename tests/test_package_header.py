"""Extract and compile the actual firmware PMU2 header and manifest parsers."""
import subprocess,sys,tempfile
from pathlib import Path
source=Path(sys.argv[1]).read_text();v=sys.argv[2]
body=source[source.index('bool version('):source.index('using Sink=')]
struct=source[source.index('struct Manifest {'):source.index('struct Candidate')]
pack=source[source.index('constexpr char packageName[]'):source.index('enum Result {')]
raw=("PHANTOM-MESH-OTA-2\nversion="+v+"\nchannel=stable\ntarget=t-deck-tft\nsize=4256928\nsha256="+"a"*64+"\n").encode()
import struct as pystruct
sample=pystruct.pack("<4sHH",b"PMU2",len(raw),0)+raw+bytes(408-8-len(raw))
test='#include <cassert>\n#include <cstdio>\n#include <cstring>\n#include <string>\n#include <vector>\nconstexpr char current[]="'+v+'";\n'+struct+body+pack+'''
int main(){
std::vector<unsigned char> good={'''+','.join(str(x) for x in sample)+'''};
Manifest m;size_t offset=0;
assert(packageHeader(good,m,offset)&&offset=='''+str(8+len(raw))+''');
for(size_t i:{0u,4u,6u,9u}){auto bad=good;bad[i]^=1;assert(!packageHeader(bad,m,offset));}
auto bad=good;bad.resize(7);assert(!packageHeader(bad,m,offset));
bad=good;bad.resize('''+str(8+len(raw)-1)+''');assert(!packageHeader(bad,m,offset));
puts("PASS: real C++ PMU2 parser, offsets, invalid header, legacy magic and truncation rejected.");
}
'''
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
 p=Path(temp);(p/'t.cpp').write_text(test)
 subprocess.run(['g++','-std=c++17',str(p/'t.cpp'),'-o',str(p/'t')],check=True)
 subprocess.run([str(p/'t')],check=True)
