"""Repeat all five lab approaches using pinned local models on a GitHub runner."""
from datetime import datetime, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
from time import monotonic, sleep
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUTPUT = PROJECT / "eval-actions"
CACHE = PROJECT / "instance" / "eval-runtime"
ENGINE_URL = "https://github.com/ggml-org/llama.cpp/releases/download/b12823/llama-b12823-bin-ubuntu-x64.tar.gz"
ENGINE_SHA = "7f5a7c2ea9fe5b4ec3ef2af1ece4841f7dd9d82d07f8f96e6f0b4ac4ec46e16e"
QWEN_URL = (
    "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/"
    "9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf"
)
QWEN_SHA = "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"
NAMES = {
    "keywords": "Правила по ключевым словам",
    "semantic": "MiniLM по смыслу",
    "hybrid": "MiniLM и ключевые слова",
    "qwen_zero_shot": "Qwen без примеров",
    "qwen_few_shot": "Qwen с примерами",
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def download(url, path, checksum):
    if path.is_file() and digest(path) == checksum:
        return
    tmp = path.with_suffix(".part")
    try:
        subprocess.run([
            "curl", "--fail", "--location", "--retry", "3", "--connect-timeout", "30",
            "--max-time", "300", "--output", str(tmp), url + "?download=1",
        ], check=True)
        if digest(tmp) != checksum:
            raise RuntimeError(f"Checksum mismatch: {path.name}")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def write_summary():
    metrics = json.loads((OUTPUT / "metrics.json").read_text())
    original = json.loads((HERE / "evidence" / "metrics.json").read_text())
    lines = [
        "# ЛЗ 12 — повторный прогон пяти подходов",
        "",
        "Каждый подход заново обработал одинаковые 40 вопросов. Время измерено на этом GitHub runner.",
        "",
        "| Подход | Верно сейчас | Верно в отчёте | Macro F1 сейчас | Отказы вне темы | Медиана, мс |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for key, label in NAMES.items():
        s, old = metrics[key], original[key]
        lines.append(
            f"| {label} | {s['correct']}/{s['total']} | {old['correct']}/{old['total']} | "
            f"{s['macro_f1']:.3f} | {s['ood_correct']}/{s['ood_total']} | {s['median_ms']:.2f} |"
        )
    lines.extend([
        "",
        "Macro F1 усредняется по восьми темам и классу отказа. "
        "Задержка и ответы Qwen могут отличаться между платформами.",
        "",
        "В артефакте lz12-five-approaches находятся новые ответы JSONL, metrics.json, "
        "метаданные прогона, исходный набор, скрипты и журнал локального сервера Qwen.",
    ])
    body = "\n".join(lines) + "\n"
    (OUTPUT / "summary.md").write_text(body, encoding="utf-8")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as stream:
            stream.write(body)
    print(body, flush=True)


def main():
    OUTPUT.mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    download(ENGINE_URL, CACHE / "engine.tar.gz", ENGINE_SHA)
    download(QWEN_URL, CACHE / "qwen.gguf", QWEN_SHA)
    with tarfile.open(CACHE / "engine.tar.gz") as archive:
        archive.extractall(CACHE, filter="data")
    engine = next(CACHE.rglob("llama-server"))
    engine.chmod(engine.stat().st_mode | 0o111)
    subprocess.run([sys.executable, str(PROJECT / "setup_help_model.py")], cwd=PROJECT, check=True)
    metadata = {
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "commit": os.environ.get("GITHUB_SHA"),
        "run_id": os.environ.get("GITHUB_RUN_ID"),
        "platform": platform.platform(), "python": sys.version,
        "dataset_sha256": digest(HERE / "eval_cases.tsv"),
        "qwen_sha256": QWEN_SHA, "engine_archive_sha256": ENGINE_SHA,
        "qwen_parameters": {"temperature": 0, "seed": 42, "n_predict": 12, "context": 1024, "threads": 4},
    }
    (OUTPUT / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    for name in ("eval_cases.tsv", "run.py"):
        shutil.copy2(HERE / name, OUTPUT / name)
    for name in ("help_search.py", "help_articles.py", "setup_help_model.py"):
        shutil.copy2(PROJECT / name, OUTPUT / name)
    with (OUTPUT / "qwen-server.log").open("wb") as log:
        server = subprocess.Popen([
            str(engine), "-m", str(CACHE / "qwen.gguf"), "--host", "127.0.0.1",
            "--port", "18912", "-c", "1024", "-np", "1", "-t", "4", "-tb", "4", "--no-warmup",
        ], cwd=engine.parent, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = monotonic() + 90
            local_http = build_opener(ProxyHandler({}))
            while monotonic() < deadline and server.poll() is None:
                try:
                    with local_http.open("http://127.0.0.1:18912/health", timeout=2) as response:
                        if json.load(response).get("status") == "ok":
                            break
                except (OSError, URLError, ValueError):
                    pass
                sleep(0.5)
            else:
                raise RuntimeError("Local Qwen server failed to start.")
            env = dict(os.environ, NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
            subprocess.run([
                sys.executable, str(HERE / "run.py"), "--output", str(OUTPUT),
                "--qwen-url", "http://127.0.0.1:18912",
            ], cwd=PROJECT, env=env, check=True)
        finally:
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
    metadata["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    (OUTPUT / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    write_summary()


if __name__ == "__main__":
    main()
