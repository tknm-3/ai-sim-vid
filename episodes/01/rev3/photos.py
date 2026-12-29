"""Creative Commons BY 2.0 photos, downloaded separately at build time. No media in git."""
from pathlib import Path
from hashlib import sha256
from subprocess import run
root=Path(__file__).resolve().parent/'build'/'refs'
files=[
    ('Cesar I. Martins','7/7c/TAKABISHA_-_Fuji-q_%2815426242118%29.jpg','843640a1c6d70d5aa8ea9d5b92366a15c2f17e66dc9fc88b734c521df094a07a'),
    ('Dick Thomas Johnson','8/8e/Takabisha_1.jpg','c4b4b48c7da305ef9d689ab2596a00ed248edc0a4de6d512def5a8ec6e5f576e')]
def get(i):
    root.mkdir(exist_ok=True,parents=True)
    path=root/f'pick{i}.jpg'
    credit,url,digest=files[i]
    if not path.is_file():
        run(['curl','-fsSL','--retry','2','-o',str(path),'https://upload.wikimedia.org/wikipedia/commons/'+url],check=True)
    if sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError(path)
    return path
if __name__=='__main__':
    for i in range(2):print(get(i))
