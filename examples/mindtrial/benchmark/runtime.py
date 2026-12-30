"""Fedora host checks and the narrow CLI boundary to MindTrial and a local Engine."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread

from . import ledger, reconcile, render

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MATRIX = REPO / "docs/NEXUS-three-lab-matrix-v1.json"
SEED = "42"
VERSION = "MindTrial v0.27.1"


def checksum(path):
    with Path(path).open("rb") as fh:
        from hashlib import file_digest
        return file_digest(fh, "sha256").hexdigest()


def runner_digest():
    files = [*HERE.glob("*.py"), *HERE.parent.glob("*.py"),
             *HERE.parent.glob("nexus-fresh-world-*.yaml")]
    return ledger.digest({str(p.relative_to(REPO)): checksum(p) for p in files})


def clean_env():
    # In particular, do not inherit provider URLs, proxies, extra keys or DOCKER_API_VERSION.
    keys = ("PATH", "HOME", "LANG", "USER", "XDG_RUNTIME_DIR", "XDG_CONFIG_HOME",
            "XDG_DATA_HOME", "DBUS_SESSION_BUS_ADDRESS", "TMPDIR", "TZ")
    return {key: os.environ[key] for key in keys if key in os.environ}


def command(argv, *, data=None, env=None, cwd=None, timeout=300):
    result = subprocess.run(argv, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            env=env or clean_env(), cwd=cwd, timeout=timeout)
    if result.returncode:
        # Child stderr may contain a provider response. Never copy it to a public event.
        raise ValueError(f"{Path(argv[0]).name} {str(argv[1]).split('=')[0]} exited {result.returncode}")
    return result.stdout.decode().strip()


def require_space(*paths, minimum=1 << 30):
    for path in paths:
        st = os.statvfs(path)
        if st.f_bavail * st.f_frsize < minimum or (st.f_files and st.f_favail < 4096):
            raise ValueError(f"low disk space or inodes at {path}")


def identify_engine():
    podman = shutil.which("podman")
    docker = shutil.which("docker")
    address = os.getenv("DOCKER_HOST")
    default_path = Path(os.getenv("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")) / "podman/podman.sock"
    if not address:
        address = "unix://" + (str(default_path) if podman else "/var/run/docker.sock")
    if not address.startswith("unix:///") or not Path(address[7:]).is_socket():
        raise ValueError("local Docker-compatible socket unavailable. For Podman run "
                         "systemctl --user start podman.socket and check DOCKER_HOST")
    cli = podman if "podman" in address and podman else docker
    if not cli:
        raise ValueError("a compatible podman or docker CLI is required")
    return cli, address


def prepare_image(cli, address, image, commit):
    env = dict(clean_env(), DOCKER_HOST=address)
    if not image:
        with TemporaryDirectory() as tmp:
            iid = Path(tmp) / "iid"
            print("Building the image from committed NEXUS source", flush=True)
            with subprocess.Popen(["git", "archive", commit], stdout=subprocess.PIPE,
                                  cwd=REPO, env=env) as archive:
                subprocess.run([cli, "build", "--build-arg", "VCS_REF=" + commit, "--iidfile",
                                iid, "-"], env=env, stdin=archive.stdout, check=True)
                if archive.wait():
                    raise ValueError("git archive failed")
            image = iid.read_text().strip()
    data, = json.loads(command([cli, "image", "inspect", image], env=env))
    labels = data.get("Labels") or data.get("Config", {}).get("Labels") or {}
    if labels.get("org.opencontainers.image.revision") != commit:
        raise ValueError("image source revision differs from the checkout")
    image_id = (data.get("Id") or data.get("ID") or "").removeprefix("sha256:")
    if not re.fullmatch("[a-f0-9]{64}", image_id):
        raise ValueError("image has no immutable ID")
    return "sha256:" + image_id


def identity(image=None, *, image_revision=None):
    cli, address = identify_engine()
    mt = shutil.which("mindtrial")
    if not mt or command([mt, "version"]).splitlines()[0] != VERSION:
        raise ValueError(f"require {VERSION} on PATH")
    commit = command(["git", "rev-parse", "HEAD"], cwd=REPO)
    if command(["git", "status", "--porcelain", "--", "examples/mindtrial",
                "docs/NEXUS-three-lab-matrix-v1.json", "src", "Dockerfile"], cwd=REPO):
        raise ValueError("use clean, committed NEXUS sources")
    modules = {}
    if shutil.which("go"):
        try:
            info = command(["go", "version", "-m", mt])
        except (ValueError, OSError):
            info = ""
        modules = {f[1]: f[2] for line in info.splitlines()
                   if len(f := line.split()) >= 3 and f[0] == "dep" and
                   any(x in f[1] for x in ["openai-go", "anthropic-sdk", "genai", "deepseek-go"])}
    return dict(mindtrial=mt, mindtrial_sha256=checksum(mt), mindtrial_version=VERSION,
                modules=modules, image=prepare_image(cli, address, image, image_revision or commit), cli=cli,
                docker_host=address, nexus_commit=commit, matrix_sha256=checksum(MATRIX),
                evaluation_seed=SEED, runner_sha256=runner_digest())


def container(manifest, *args, data=None):
    return command([manifest["cli"], "run", "--rm", "--network", "none", *args], data=data,
                   env=dict(clean_env(), DOCKER_HOST=manifest["docker_host"]))


def worker_env(manifest):
    return dict(clean_env(), DOCKER_HOST=manifest["docker_host"])


def prepare(directory, matrix, game, manifest):
    render.render(directory, matrix, game, manifest["image"])
    if render.fingerprint(directory) != manifest["renders"][game["slot"]]:
        raise ValueError("render fingerprint mismatch")
    # Relabel only the fresh per-start parent. Never relabel existing user storage.
    container(manifest, "-v", f"{directory}/private-audits:/audits:z", "--entrypoint",
              "python", manifest["image"], "-c",
              "import pathlib; p=pathlib.Path('/audits/test'); p.touch(exist_ok=False); p.unlink()")


def invocation(manifest, directory):
    return [manifest["mindtrial"], f"--config={directory}/config.yaml",
            f"--tasks={directory}/tasks.yaml", "--evaluation-seed=" + manifest["evaluation_seed"],
            "--interactive=false", "--debug", f"--log={directory}/results/execution.log",
            f"--output-dir={directory}/results", "--output-basename=mindtrial",
            "--json", "--html=false", "--csv=false", "run"]


def collect(directory, matrix, game, manifest, *, original=None):
    expected = original["render"] if original else manifest["renders"][game["slot"]]
    if render.fingerprint(directory) != expected:
        raise ValueError("attempt inputs changed")
    results = directory / "results"
    raw = results / "mindtrial.json"
    if sorted(p.name for p in results.iterdir()) != ["execution.log", "mindtrial.json"]:
        raise ValueError("unexpected or missing attempt artifacts")
    document = json.loads(raw.read_bytes())
    if sum(len(v) for v in document["Results"].values()) != 1:
        raise ValueError("expected one result")
    args = [manifest["mindtrial"], f"--input={raw}", "--group-by=provider,run,model",
            "--stats-format=json", "stats"]
    stats = json.loads(command(args, cwd=directory, env=worker_env(manifest)))
    parent = directory / "private-audits"
    bundles = list(parent.iterdir())
    if any(p.is_symlink() or not p.is_dir() or not re.fullmatch("mindtrial-service-[a-z0-9]+", p.name)
           for p in bundles):
        raise ValueError("unrecognized service export")
    volume = f"{parent}:/audits:ro"
    audits = {}
    if game == render.CONTROL:
        for bundle in bundles:
            report = container(manifest, "-v", volume, manifest["image"], "verify-audit",
                               "/audits/" + bundle.name, "--json")
            audits[bundle.name] = json.loads(report)
    elif bundles:
        audits = json.loads(container(manifest, "-v", volume, "--entrypoint", "python",
                                      manifest["image"], "-m", "nexus.evaluation.artifact_transfer",
                                      "audits", "/audits"))
    if set(audits) != {p.name for p in bundles}:
        raise ValueError("incomplete audit set")
    result = reconcile.read_attempt(directory, matrix, game, manifest["evaluation_seed"], audits, stats)
    # The original runner sealed the old uncertainty flag along with the result.
    # Recheck that exact seal, including the raw files, without rewriting evidence.
    sealed = dict(result, cost_unknown=original["cost_unknown"]) if original else result
    seal = {"result": ledger.digest(sealed), "audits": ledger.digest(audits),
            "stats": ledger.digest(stats), "json": checksum(raw),
            "log": checksum(results / "execution.log")}
    marker = directory / "complete.json"
    if (original or marker.exists()) and json.loads(marker.read_text()) != seal:
        raise ValueError("attempt changed after verification")
    if not original:
        ledger.save(directory / "stats.json", stats)
        ledger.save(directory / "verified.json", audits)
        ledger.save(marker, seal)
    return result


@contextmanager
def local_provider(model, *, interrupt=False):
    """Complete one real service round trip, checking a deliberate early submission."""
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if (self.path != "/v1/responses" or request["model"] != model
                    or self.headers.get("Authorization") != "Bearer offline-only"):
                return self.send_error(400)
            self.server.calls += 1
            number = self.server.calls
            if number == 1:
                step = dict(type="function_call", id="fc_1", call_id="call_1", name="nexus",
                            status="completed", arguments='{"request":{"operation":"manifest"}}')
            elif number == 2:
                answer = dict(title="NEXUS", explanation="Offline control", final_answer="NO_VICTORY")
                step = dict(type="message", id="msg_2", role="assistant", status="completed",
                            content=[dict(type="output_text", text=json.dumps(answer), annotations=[])])
            else:
                return self.send_error(400)
            usage = dict(input_tokens=1000, output_tokens=50, total_tokens=1050,
                         input_tokens_details=dict(cached_tokens=800, cache_write_tokens=100),
                         output_tokens_details=dict(reasoning_tokens=20))
            data = ledger.canonical(dict(id=f"resp_{number}", object="response", model=model,
                                         status="completed", output=[step], usage=usage))
            if interrupt and number == 2:
                data = ledger.canonical({"error": {"type": "server_error", "message": "Busy",
                                                    "code": "server_error", "param": None}})
                self.send_response(503)
            else:
                self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.calls = 0
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/v1"
            if server.calls != 2:
                raise ValueError("offline fixture did not receive the expected two turns")
        finally:
            server.shutdown()
            thread.join()


def preflight(root, matrix, manifest):
    report = json.loads(container(manifest, "-i", "--entrypoint", "python", manifest["image"], "-",
                                  data=(HERE / "check_worlds.py").read_bytes()))
    if report != {"verified_installations": 6, "orbit_pair_verified": True}:
        raise ValueError("offline installation checks failed")

    def check(i):
        directory = batch / str(i)
        prepare(directory, matrix, render.CONTROL, manifest)
        model = matrix["control"]["provider_config"]["runs"][0]["model"]
        interrupt = i == "interrupted"
        with local_provider(model, interrupt=interrupt) as url:
            env = worker_env(manifest)
            env.update(OPENAI_API_KEY="offline-only", OPENAI_BASE_URL=url, HOME=str(directory),
                       NO_PROXY="127.0.0.1", HTTP_PROXY="http://127.0.0.1:1",
                       HTTPS_PROXY="http://127.0.0.1:1")
            command(invocation(manifest, directory), env=env, cwd=directory)
        result = collect(directory, matrix, render.CONTROL, manifest)
        expected = ("Error", "active") if interrupt else ("Failed", "failed")
        if ((result["kind"], result["world"]) != expected
                or result["tool_count"] != 1 or result["cost_unknown"]
                or (interrupt and result["category"] != "transient")):
            raise ValueError("offline smoke failed to reproduce the expected stop")
        return result

    # Keep even failed probes for diagnosis on the operator's private filesystem.
    batch = root / "probes" / os.urandom(6).hex()
    batch.mkdir(parents=True)
    workers = manifest["workers"]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(check, range(workers)))
    results.append(check("interrupted"))
    for key in ("trace", "service"):
        if len({r[key] for r in results}) != len(results):
            raise ValueError("non-isolated preflight. Retry serially with --workers 1")
    return {**report, "local_sessions": len(results), "concurrent": workers}
