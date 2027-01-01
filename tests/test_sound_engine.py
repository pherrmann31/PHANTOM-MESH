"""Compile the actual patched firmware playback worker with fake decoder, storage and NVS."""
from pathlib import Path
import subprocess,sys,tempfile
fw=Path(sys.argv[1]).resolve(); ui=Path(sys.argv[2]).resolve()
source=(fw/'src/modules/ExternalNotificationModule.cpp').read_text()
a=source.index('#define PHANTOM_SOUND 1');b=source.index('\n#endif',a)
block='\n'.join(l for l in source[a:b].splitlines() if not l.startswith('#include'))
prefix=r'''
#include "graphics/view/TFT/PhantomSoundProfile.h"
#include <cassert>
#include <atomic>
#include <mutex>
#include <memory>
#include <new>
#include <cstdlib>
#include <cstdio>
#include <vector>
#include <cstring>
using namespace phantom::sound;
static uint32_t clockNow=0;
uint32_t millis(){return clockNow;}
constexpr int INPUT=0, MALLOC_CAP_SPIRAM=1, MALLOC_CAP_8BIT=2;
void pinMode(int,int){}
void *heap_caps_malloc(size_t n,int){return malloc(n);}
struct Preferences{
 static inline std::vector<uint8_t> record; static inline uint32_t old=Default; static inline bool fail=false;
 bool begin(const char *,bool){return !fail;}
 uint32_t getUInt(const char*,uint32_t){return old;}
 size_t getBytesLength(const char*){return record.size();}
 size_t getBytes(const char*,void *p,size_t n){if(record.size()!=n)return 0;memcpy(p,record.data(),n);return n;}
 size_t putBytes(const char*,const void *p,size_t n){if(fail)return 0;auto *b=(const uint8_t*)p;record.assign(b,b+n);return n;}
 void end(){}
};
static bool goodFile=false, decoderFail=false, finishWav=false;
struct AudioFileSourcePROGMEM{AudioFileSourcePROGMEM(const void*,size_t){}};
struct AudioGeneratorWAV{
 bool running=false;bool begin(AudioFileSourcePROGMEM*,void*){return running=!decoderFail;}
 bool isRunning(){return running;}bool loop(){return running=!finishWav;}
 bool stop(){running=false;return true;}
};
struct FakeAudio{
 float gain=1;bool playing=false;const char *last=nullptr;
 void stop(){playing=false;}
 void setNotificationGain(float f){gain=f;}
 void *notificationOutput(){return this;}
 void beginRttl(const void *p,size_t){last=(const char*)p;playing=true;}
 bool isPlaying(){return playing;}
} fakeAudio;
auto *audioThread=&fakeAudio;
extern "C" size_t phantomSoundLoadWav(unsigned slot,uint8_t *dest,size_t cap){
 assert(slot>=1&&slot<=10&&cap>=46);
 if(!goodFile)return 0;
 const uint8_t sample[46]={'R','I','F','F',38,0,0,0,'W','A','V','E','f','m','t',' ',16,0,0,0,1,0,1,0,128,62,0,0,0,125,0,0,2,0,16,0,'d','a','t','a',2,0,0,0,0,0};
 memcpy(dest,sample,sizeof(sample));return sizeof(sample);
}
'''
test=r'''
int main(){
 Preferences::old=Default|(1u<<6);loadSound();Profile p;assert(phantomSoundGetProfile(&p)&&p.choice[Message]==1);
 p.choice[Message]=20;p.choice[Emergency]=29;p.gain[Emergency]=2;
 assert(phantomSoundSetProfile(&p));soundProfile=migrate(Default);loadSound();assert(snapshot().choice[Message]==20);
 assert(phantomSoundSave(phantomSoundConfig()|(1u<<4)));assert(snapshot().choice[Message]==20&&muted(snapshot().global));
 assert(phantomSoundSave(phantomSoundConfig()&~(1u<<4)));
 Preferences::fail=true;p.choice[Message]=5;assert(!phantomSoundSetProfile(&p)&&snapshot().choice[Message]==20);Preferences::fail=false;
 phantomSoundRequest(Message,true);assert(serviceSound()&&activePreview&&wavStatus==1&&fakeAudio.last==pattern(fallback(Message)));
 goodFile=true;phantomSoundRequest(Message,true);assert(serviceSound()&&wavFile&&wavStatus==2);
 phantomSoundRequest(Emergency,false);assert(serviceSound()&&activeSound==Emergency&&!activePreview&&wavFile&&fakeAudio.gain<0.33f);
 phantomSoundRequest(Message,true);assert(serviceSound()&&activeSound==Emergency);
 clockNow=13000;finishWav=true;assert(!serviceSound()&&!wavFile&&!wavData&&fakeAudio.gain==1);
 finishWav=false;decoderFail=true;phantomSoundRequest(Message,true);assert(serviceSound()&&wavStatus==1&&fakeAudio.last==pattern(fallback(Message)));
 phantomSoundStop();assert(!serviceSound()&&activeSound==None);
 puts("PASS: actual firmware worker with mocked decoder/NVS/SD: migration, persistence failure, WAV, missing/decoder fallback, preemption, stop and cleanup.");
}
'''
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
 p=Path(temp);(p/'t.cpp').write_text(prefix+block+test)
 subprocess.run(['g++','-std=c++17','-pthread','-DT_DECK','-DARDUINO_ARCH_ESP32','-DVIEW_320x240','-I'+str(ui/'include'),str(p/'t.cpp'),'-o',str(p/'t')],check=True)
 subprocess.run([str(p/'t')],check=True)
