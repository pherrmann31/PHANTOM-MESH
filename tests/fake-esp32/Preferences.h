#pragma once
// Minimal in-memory stand-in for the ESP32 Arduino Preferences API.
// Tests the code's record path, not physical flash/NVS.
#include <cstddef>
#include <cstring>
#include <vector>
class Preferences {
  public:
    static inline std::vector<unsigned char> record, adminRecord, blackoutRecord, favoriteRecord;
    static inline bool fail = false;
    bool begin(const char *ns, bool ro) { readOnly=ro; active = !std::strcmp(ns,"phantom-family") ? &record : !std::strcmp(ns,"phantom-admin") ? &adminRecord : !std::strcmp(ns,"phantom-blkout") ? &blackoutRecord : !std::strcmp(ns,"phantom-favs") ? &favoriteRecord : nullptr; return !fail && active; }
    size_t getBytesLength(const char *key) { return !std::strcmp(key,"config") ? active->size() : 0; }
    size_t getBytes(const char *key, void *p, size_t n) {
        if(fail || getBytesLength(key)!=n) return 0;
        std::memcpy(p,active->data(),n); return n;
    }
    size_t putBytes(const char *key,const void *p,size_t n) {
        if(fail || readOnly || std::strcmp(key,"config")) return 0;
        const unsigned char *b=static_cast<const unsigned char *>(p);
        active->assign(b,b+n); return n;
    }
    void end() {}
  private:
    bool readOnly=false;
    std::vector<unsigned char> *active=nullptr;
};
