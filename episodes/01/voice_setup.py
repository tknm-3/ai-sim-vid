"""Download verified CPU dependencies for VOICEVOX Core (Linux x86-64). No redistribution."""
import hashlib, subprocess, sys, tarfile, urllib.request
from pathlib import Path

HOME=Path(__file__).resolve().parents[2]/'.local'
BASE='https://github.com/'
FILES=[
 ('VOICEVOX/voicevox_core/releases/download/0.17.2/voicevox_core-0.17.2-cp310-abi3-manylinux_2_34_x86_64.whl','5b0572eee618879a5f9783415e164e27fa7ba76754b6dd008c247644c9b4cb12'),
 ('VOICEVOX/voicevox_vvm/releases/download/0.17.1/0.vvm','ecd35374d4182cd883cba5040376f7f888cc6ba248b1c2f4cea07cdb34bb1318'),
 ('VOICEVOX/onnxruntime-builder/releases/download/voicevox_onnxruntime-1.17.3/voicevox_onnxruntime-linux-x64-1.17.3.tgz','72b5287fdd48dc833a9929f6e9e3826e793b54ce1202181be93f63823a222f58'),
 ('r9y9/open_jtalk/releases/download/v1.11.1/open_jtalk_dic_utf_8-1.11.tar.gz','fe6ba0e43542cef98339abdffd903e062008ea170b04e7e2a35da805902f382a')]
def install():
    HOME.mkdir(exist_ok=True)
    for path,digest in FILES:
        p=HOME/path.split('/')[-1]
        if not p.exists():
            with urllib.request.urlopen(BASE+path,timeout=180) as src:
                p.write_bytes(src.read())
        if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError(p)
        if p.suffix=='.whl':subprocess.run([sys.executable,'-m','pip','install',str(p)],check=True)
        if p.suffix in ('.tgz','.gz'):
            with tarfile.open(p) as t:t.extractall(HOME,filter='data')
if __name__=='__main__':install()
