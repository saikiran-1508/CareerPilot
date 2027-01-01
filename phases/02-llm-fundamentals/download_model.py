"""Download the pinned educational model into ignored project-local storage."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "model_spec.json").read_bytes())
MODEL_DIR = HERE.parents[1] / "data" / "models" / "smollm2-135m-instruct"


def verify_file(path, expected_size, expected_sha=None):
    if path.stat().st_size != expected_size:
        raise ValueError(f"Unexpected size for {path.name}")
    digest = sha256(path.read_bytes()).hexdigest()
    if expected_sha is not None and digest != expected_sha:
        raise ValueError("Model weights checksum differs from the published file")
    return digest


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for name, size in SPEC["files"].items():
        path = MODEL_DIR / name
        expected_sha = SPEC["weights_sha256"] if name == "model.safetensors" else None
        if not path.exists():
            url = f"https://huggingface.co/{SPEC['model_id']}/resolve/{SPEC['revision']}/{name}"
            with NamedTemporaryFile(dir=MODEL_DIR, delete=False) as staged:
                temporary = Path(staged.name)
                try:
                    with urlopen(url, timeout=120) as response:
                        while chunk := response.read(1024 * 1024):
                            staged.write(chunk)
                except Exception:
                    staged.close()
                    temporary.unlink(missing_ok=True)
                    raise
            try:
                verify_file(temporary, size, expected_sha)
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
        hashes[name] = verify_file(path, size, expected_sha)
        print(f"Verified {name}", flush=True)
    (MODEL_DIR / "download_manifest.json").write_text(
        json.dumps({"model": SPEC["model_id"], "revision": SPEC["revision"], "sha256": hashes}, indent=2) + "\n",
        encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
