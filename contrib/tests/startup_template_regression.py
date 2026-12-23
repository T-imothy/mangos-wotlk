"""Exercise the production template validation against valid and invalid inputs."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
src = (root / 'src/game/Globals/ObjectMgr.cpp').read_text()
start = src.index('bool const mantechItem =')
end = src.index(';', start)+1
assert 'sLog.outErrorDb(' in src[end:end+450]
code = r"""
#include <cassert>
struct Item { struct { int SpellId; } Spells[1]; };
bool custom(int i,int spell){
    Item item{};
    item.Spells[0].SpellId=spell;
    Item* proto=&item;
""" + src[start:end] + r"""
    return mantechItem;
}
int main(){
    assert(custom(65000,54710));
    assert(!custom(65000,1206));
    assert(!custom(65000,0));
    assert(!custom(65005,54710));
    assert(!custom(40768,54710));
    assert(custom(65001,28020));
    assert(!custom(65001,54710));
}
"""

with tempfile.TemporaryDirectory(prefix="template-check-") as tmp:
    path = Path(tmp) / 'check.cpp'
    path.write_text(code)
    subprocess.run(['cl','/nologo','/std:c++20','/EHsc','/UNDEBUG',path.name],cwd=tmp,check=True)
    subprocess.run([str(path.with_suffix('.exe'))],cwd=tmp,timeout=10,check=True)
