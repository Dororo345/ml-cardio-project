"""Pinned free CPU model, isolated from medical assistant. Linux x86-64 only."""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import subprocess
import tarfile
import time
from urllib.request import ProxyHandler, build_opener

ENGINE_URL = 'https://github.com/ggml-org/llama.cpp/releases/download/b12823/llama-b12823-bin-ubuntu-x64.tar.gz'
ENGINE_SHA = '7f5a7c2ea9fe5b4ec3ef2af1ece4841f7dd9d82d07f8f96e6f0b4ac4ec46e16e'
MODEL_URL = ('https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/'
             '9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf')
MODEL_SHA = '74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db'


def digest(path):
    h = sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def download(url, target, expected):
    if target.exists() and digest(target) == expected:
        return
    temporary = target.with_suffix('.part')
    try:
        subprocess.run(['curl', '--fail', '--location', '--retry', '3', '--connect-timeout', '20',
                        '--max-time', '300', '--silent', '--show-error', '-o', str(temporary), url + '?download=1'], check=True)
        if digest(temporary) != expected:
            raise RuntimeError('Download checksum mismatch: ' + target.name)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def server(cache, output):
    if platform.system() != 'Linux' or platform.machine() != 'x86_64':
        raise RuntimeError('Use Ollama on Windows/macOS; bundled runtime is Linux x86-64')
    cache, output = Path(cache).resolve(), Path(output).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    download(ENGINE_URL, cache / 'engine.tar.gz', ENGINE_SHA)
    download(MODEL_URL, cache / 'qwen.gguf', MODEL_SHA)
    with tarfile.open(cache / 'engine.tar.gz') as archive:
        archive.extractall(cache, filter='data')
    engine = next(cache.rglob('llama-server'))
    engine.chmod(engine.stat().st_mode | 0o111)
    with (output / 'server.log').open('wb') as log:
        proc = subprocess.Popen([str(engine), '-m', str(cache / 'qwen.gguf'), '--host', '127.0.0.1',
                                 '--port', '18913', '-c', '8192', '-np', '1', '-t', '4', '-tb', '4',
                                 '--no-warmup'], cwd=engine.parent, stdout=log, stderr=subprocess.STDOUT,
                                env={k: v for k, v in os.environ.items() if k not in ('GH_TOKEN', 'GITHUB_TOKEN')})
        try:
            local = build_opener(ProxyHandler({}))
            deadline = time.monotonic() + 90
            while time.monotonic() < deadline and proc.poll() is None:
                try:
                    with local.open('http://127.0.0.1:18913/health', timeout=2) as response:
                        if json.load(response).get('status') == 'ok':
                            break
                except (OSError, ValueError):
                    pass
                time.sleep(0.5)
            else:
                raise RuntimeError('Local model failed to start; inspect server.log')
            yield 'http://127.0.0.1:18913'
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def main():
    import argparse
    from .cli import main as cli_main
    import sys
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', default=os.getenv('PM_MODEL_CACHE', '/tmp/cardio-pm-model'))
    parser.add_argument('--logs', default='pm-runtime')
    args, rest = parser.parse_known_args()
    with server(args.cache, args.logs):
        sys.argv = [sys.argv[0], '--backend', 'llama', *rest]
        cli_main()


if __name__ == '__main__':
    main()
