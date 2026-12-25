"""Fill in the template's inputs, run its job in a shell the way GitLab does, and check the reports."""
import json, os, pathlib, re, subprocess, sys, tempfile, urllib.request
import jsonschema, yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA = "https://gitlab.com/gitlab-org/security-products/security-report-schemas/-/raw/v15.2.1/dist/sast-report-format.json"
SOURCE = "import { exec } from 'child_process';\nexport function run(args) {\n  exec(args.cmd);\n}\n"
header, job_text = (ROOT / "templates/scan.yml").read_text().split("\n---\n")
inputs = yaml.safe_load(header)["spec"]["inputs"]


def run(**values):
    unknown = set(values) - set(inputs)
    assert not unknown, unknown
    show = lambda v: str(v).lower() if isinstance(v, bool) else str(v)
    text = re.sub(r"\$\[\[ inputs\.([\w-]+) \]\]", lambda m: show(values.get(m[1], inputs[m[1]]["default"])), job_text)
    job = yaml.safe_load(text)["litmiq-security-scan"]
    work = pathlib.Path(tempfile.mkdtemp())
    (work / "pkg/src").mkdir(parents=True)
    (work / "pkg/src/server.ts").write_text(SOURCE)
    env = {**os.environ, **{k: str(v) for k, v in job["variables"].items()}, "CI_PROJECT_DIR": str(work)}
    script = "set -e\n" + "\n".join(job["before_script"] + job["script"])
    result = subprocess.run(["sh", "-c", script], cwd=work, env=env, text=True, capture_output=True)
    print(result.stdout, result.stderr, sep="\n")
    return result.returncode, work, job


code, work, job = run(path="pkg")
assert code == 0
for path in job["artifacts"]["paths"] + list(job["artifacts"]["reports"].values()):
    assert (work / path).exists(), path
quality = json.loads((work / "gl-code-quality-report.json").read_text())
assert quality and quality[0]["location"]["path"] == "pkg/src/server.ts", quality
with urllib.request.urlopen(SCHEMA) as response:
    jsonschema.validate(json.loads((work / "gl-sast-report.json").read_text()), json.load(response))
assert run(path="pkg", threshold=100)[0] == 1
print("template OK")
