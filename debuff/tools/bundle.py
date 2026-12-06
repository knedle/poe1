import struct, ooz
def read_bundle(b):
    unc,total,head=struct.unpack_from('<III',b,0)
    enc,unk,unc64,tot64,blocks,gran=struct.unpack_from('<IIQQII',b,12)
    sizes=struct.unpack_from('<%dI'%blocks,b,60)
    pos=60+4*blocks; out=bytearray()
    for i,s in enumerate(sizes):
        n=min(gran, unc-i*gran)
        out+=ooz.decompress(b[pos:pos+s], n); pos+=s
    assert len(out)==unc, (len(out),unc)
    return bytes(out)
