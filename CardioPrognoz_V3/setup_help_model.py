"""Download the pinned, quantized multilingual MiniLM files for the site help."""
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent / "instance" / "help-model"
REVISION = "2c4055b12046f11709e9df2c122e59ffbdc2f900"
SOURCE = f"https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2/resolve/{REVISION}"
FILES = {
    "model.onnx": ("onnx/model_quantized.onnx", "66fc00f5f29afcaff34092e1bdd20008ca3918265a82fb9695a551e510cc4ebc"),
    "tokenizer.json": ("tokenizer.json", "b60b6b43406a48bf3638526314f3d232d97058bc93472ff2de930d43686fa441"),
}


def install():
    ROOT.mkdir(parents=True, exist_ok=True)
    for filename, (remote, expected) in FILES.items():
        target = ROOT / filename
        if target.is_file():
            with target.open("rb") as existing:
                if sha256_file(existing) == expected:
                    print(f"{filename}: already installed")
                    continue
        print(f"Downloading {filename}...", flush=True)
        with NamedTemporaryFile(dir=ROOT, delete=False) as tmp:
            temporary = Path(tmp.name)
        try:
            with urlopen(f"{SOURCE}/{remote}", timeout=60) as response, temporary.open("wb") as file:
                actual = sha256_file(response, copy_to=file)
            if actual != expected:
                raise RuntimeError(f"Checksum mismatch for {filename}")
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
    print("AI help model is ready.")


def sha256_file(source, copy_to=None):
    digest = sha256()
    while chunk := source.read(1024 * 1024):
        digest.update(chunk)
        if copy_to is not None:
            copy_to.write(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    install()
