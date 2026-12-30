"""Compile the real C++ PMU header parser; use host OpenSSL for its signature callback."""
import subprocess,sys,tempfile
from pathlib import Path
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec
source=Path(sys.argv[1]).read_text()
version=sys.argv[2]
body=source[source.index('bool version('):source.index('std::string key()')]
struct=source[source.index('struct Manifest {'):source.index('struct Candidate')]
pack=source[source.index('constexpr char packageName[]'):source.index('enum Result {')]
key=ec.generate_private_key(ec.SECP256R1())
pem=key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo)
v=version.split('.');v[-1]=str(int(v[-1])+1)
raw=('PHANTOM-MESH-OTA-1\nversion='+'.'.join(v)+'\nchannel=stable\ntarget=t-deck-tft\nsize=4256928\nsha256='+'a'*64+'\n').encode()
sig=key.sign(raw,ec.ECDSA(hashes.SHA256()))
import struct as pystruct
sample=pystruct.pack('<4sHH',b'PMU1',len(raw),len(sig))+raw+sig+bytes(536-8-len(raw)-len(sig))
a=','.join(str(x) for x in sample)
test=r'''
#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <openssl/evp.h>
#include <openssl/pem.h>
'''+'constexpr char current[]="'+version+'";\n'+struct+body+r'''
std::string key(){return R"KEY('''+pem.decode()+r''')KEY";}
bool validKey(const std::string &key,const std::string *data,const std::vector<unsigned char>*sig){
  BIO *b=BIO_new_mem_buf(key.data(),key.size()); EVP_PKEY *p=PEM_read_bio_PUBKEY(b,nullptr,nullptr,nullptr);
  EVP_MD_CTX *ctx=EVP_MD_CTX_new();
  bool ok=p&&EVP_DigestVerifyInit(ctx,nullptr,EVP_sha256(),nullptr,p)==1&&EVP_DigestVerify(ctx,sig->data(),sig->size(),(const unsigned char*)data->data(),data->size())==1;
  EVP_MD_CTX_free(ctx);EVP_PKEY_free(p);BIO_free(b);return ok;
}
'''+pack+'''
int main(){
    std::vector<unsigned char> good={'''+a+'''};
    Manifest m;size_t offset=0;
    assert(packageHeader(good,m,offset)&&m.package&&offset=='''+str(8+len(raw)+len(sig))+''');
    for(size_t i:{0u,4u,6u,9u,'''+str(8+len(raw)) + '''u}){
      auto bad=good;bad[i]^=1;assert(!packageHeader(bad,m,offset));
    }
    auto bad=good;bad.resize(7);assert(!packageHeader(bad,m,offset));
    bad=good;bad.resize('''+str(8+len(raw)+len(sig)-1)+''');assert(!packageHeader(bad,m,offset));
    puts("PASS: actual C++ PMU parser: signed header/offset, damaged magic/length/manifest/signature, truncated header rejected.");
}
'''
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
    p=Path(temp);(p/'test.cpp').write_text(test)
    subprocess.run(['g++','-std=c++17',str(p/'test.cpp'),'-lcrypto','-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
