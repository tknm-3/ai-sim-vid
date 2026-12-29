"""Install pinned local English TTS assets. Do not bundle the model with videos."""
import hashlib,shutil,urllib.request
from pathlib import Path
HOME=Path(__file__).resolve().parents[3]/'.local'
BASE='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
FILES={'kokoro-v1.0.onnx':'7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5',
       'voices-v1.0.bin':'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'}
def install():
    HOME.mkdir(exist_ok=True)
    for name,digest in FILES.items():
        dest=HOME/name
        src=dest
        if not dest.exists():
            src=dest.with_suffix('.part')
            with urllib.request.urlopen(BASE+name,timeout=240) as r,src.open('wb') as out:
                shutil.copyfileobj(r,out)
        with src.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError(name)
        if src!=dest:src.replace(dest)
        print(name,'OK')
if __name__=='__main__':install()
