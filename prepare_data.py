"""Download and verify the original materials for the notebook."""
from hashlib import sha1
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
REVISION = "e04182806d969bde11e8c9db8988c77bb2091a2d"
BASE = "https://raw.githubusercontent.com/IImbryk/ml_2026/" + REVISION
SEMINAR = "4_seminar/data_seminar/"
WAV_HASHES = (
    "c1284571febd3328d5084ed70742f0ecd5db79b9", "db0831f36ddde00fd3997b0c3187241877b33154",
    "23be96510a732362afbec3ed089fa82377ace572", "cfbfc599b5900dede52b7ed420976bee8717b741",
    "5d5471548e93e8b50c24ee9aa8d1052a0e6a696c", "4e847528fd0b8d41761d6932ad850351a55e6962",
    "253a32f545fce0c27cbf9644154cc9b5cd91080b", "977490565367dd03cc68e55500a11dba96e121b6",
    "964158ffdc626962047f9128d661aa86f7eecffb", "98fff6ac5d9a3878d779d2b025536a5f71b39f67",
)
FILES = {
    "data/Bearing.mat": (SEMINAR + "Bearing.mat", "ccfaa1087670e4a09af754c53dff7ab33aa903c8"),
    "models/bearing_models_python.joblib": (
        SEMINAR + "bearing_models_python.joblib", "4967ba1f4f6f43c77d5a0cb9ae38836f56dcd732"
    ),
    "data/source_features.ipynb": (
        "4_seminar/04_seminar_model_diagnostics.ipynb", "e498d1d2801835c302a4e8dbcb322b058c28270a"
    ),
    "data/Подшипник_.wav": ("5_homework/data/Подшипник_.wav", "37877d101f365c9f24c58e9bcc4c6608b4c7d9ec"),
    "data/Подшипник_чд.wav": ("5_homework/data/Подшипник_чд.wav", "dc9227264d376e3656afda726c434e570f877a26"),
}
for i, digest in enumerate(WAV_HASHES, 1):
    name = f"Подшипник_{i}.wav"
    FILES[f"data/{name}"] = (SEMINAR + name, digest)


def git_blob(data):
    return sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def checked_bytes(name):
    path = ROOT / name
    data = path.read_bytes()
    if git_blob(data) != FILES[name][1]:
        raise ValueError(f"{name}: контрольная сумма отличается от оригинала")
    return data


def main():
    for name, (source, digest) in FILES.items():
        path = ROOT / name
        if path.exists():
            checked_bytes(name)
        else:
            with urlopen(f"{BASE}/{quote(source)}", timeout=60) as response:
                data = response.read()
            if git_blob(data) != digest:
                raise ValueError(f"{name}: контрольная сумма загрузки отличается")
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_suffix(path.suffix + ".part")
            temporary.write_bytes(data)
            temporary.replace(path)
        print(f"OK {name}")


if __name__ == "__main__":
    main()
