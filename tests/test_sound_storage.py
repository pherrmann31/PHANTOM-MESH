"""Compile the real SD loader against a fake IStorage, and test the WAV converter."""
from pathlib import Path
import tempfile,subprocess,sys,wave
ui=Path(sys.argv[1]).resolve();s=(ui/'source/graphics/TFT/PhantomUpdate.cpp').read_text()
body=s[s.index('extern "C" size_t phantomSoundLoadWav'):s.index('void beginUpdater(')]
prefix=r'''
#include "graphics/view/TFT/PhantomSoundProfile.h"
#include <atomic>
#include <cassert>
#include <vector>
#include <cstdio>
#include <algorithm>
#include <memory>
#include <string>
namespace sound=phantom::sound;
enum class OpenMode{Read};
struct File {
 size_t len=0,pos=0;
 bool shortRead=false;
 size_t size(){return len;}
 int read(uint8_t *p,size_t n){if(shortRead)return 0;size_t k=std::min(n,len-pos);memset(p,0,k);pos+=k;return k;}
};
struct IStorage{
 bool missing=false,shortRead=false;size_t len=46;std::string path;
 std::unique_ptr<File> open(const char *p,OpenMode){path=p;if(missing)return {};auto f=std::make_unique<File>();f->len=len;f->shortRead=shortRead;return f;}
};
std::atomic<IStorage*> soundVolume{nullptr};
std::atomic<bool> busy{false};
'''
test=r'''
int main(){
 uint8_t dest[100];IStorage sd;
 assert(!phantomSoundLoadWav(1,dest,100));
 soundVolume=&sd;
 assert(!phantomSoundLoadWav(0,dest,100)&&!phantomSoundLoadWav(11,dest,100));
 assert(phantomSoundLoadWav(1,dest,100)==46&&sd.path=="/phantom-sounds/01.wav");
 assert(phantomSoundLoadWav(10,dest,100)==46&&sd.path=="/phantom-sounds/10.wav");
 busy=true;assert(!phantomSoundLoadWav(1,dest,100));busy=false;
 sd.len=101;assert(!phantomSoundLoadWav(1,dest,100));sd.len=46;
 sd.shortRead=true;assert(!phantomSoundLoadWav(1,dest,100));sd.shortRead=false;
 sd.missing=true;assert(!phantomSoundLoadWav(1,dest,100));
 puts("PASS: actual SD loader with mocked volume: slot paths, missing card/file, busy OTA, oversize/truncation.");
}
'''
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from prepare_sound import convert
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
 p=Path(temp);(p/'t.cpp').write_text(prefix+body+test)
 subprocess.run(['g++','-std=c++17','-I'+str(ui/'include'),str(p/'t.cpp'),'-o',str(p/'t')],check=True)
 subprocess.run([str(p/'t')],check=True)
 src=p/'in.wav';dst=p/'out.wav'
 with wave.open(str(src),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(8000);f.writeframes(bytes(8000*4))
 convert(src,dst)
 with wave.open(str(dst),'rb') as f:assert (f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes())==(1,2,16000,16000)
 assert dst.read_bytes()[36:40]==b'data'
 print('PASS: WAV converter creates canonical mono PCM16/16kHz.')
