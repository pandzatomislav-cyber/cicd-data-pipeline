# Security Audit — cicd-data-pipeline

**Scope:** entire repository at commit `ea5b2d4` (application code, Dockerfile, GitHub Actions workflow, dependency manifest).
**Method:** manual source review. No automated scanner was used, and no third-party service was contacted.
**Date:** 2026-09-05

---

## Severity framing (read this first)

None of the findings below are remotely exploitable by an unauthenticated
attacker, and **none of them would be paid on a public bug bounty programme.**
This repository has no network listener, no authentication, no user-supplied
input, and no secrets. Its data source is a seeded random number generator.

They are real **supply-chain and build-hardening** defects: they widen the blast
radius of a compromise that starts elsewhere. That distinction — *"exploitable
today"* vs *"makes the next incident worse"* — is the one that decides whether a
report gets triaged or closed as informative.

Severity below is CVSS-style reasoning applied to this repo's actual threat
model, not a scanner's default rating.

---

## F-01 — Data-quality gate silently disabled under `python -O` · Medium

**Files:** `pipeline/transform.py:16-18`, `main.py:29` (pre-fix)
**Class:** CWE-617 (Reachable Assertion) / improper validation control flow

`transform()` enforced its three data-quality invariants with bare `assert`
statements. CPython removes every `assert` when run with `-O` or with
`PYTHONOPTIMIZE=1` — a flag routinely set in production container images to
shave startup and memory. The gate therefore evaporates in exactly the
environment it exists to protect.

### Proof of concept

A frame violating **two** invariants at once (`high < low`, `volume == 0`):

```
$ python    poc_assert.py    →  gate REJECTED corrupt data -> High must be >= low
$ python -O poc_assert.py    →  gate PASSED corrupt data -> 2 rows written downstream
```

Under `-O` the corrupt frame flows through enrichment and is committed to
`market_data.db` and `market_data.csv`. The same applies to
`assert validate_output()` in `main.py`: with `-O`, a pipeline that produced an
empty database still exits `0` and reports `PIPELINE COMPLETE`.

**Impact:** silent data corruption with a green build. The failure mode is worse
than a crash because nothing downstream knows the data is untrusted.

**Fix applied:** invariants now raise `DataQualityError` (a `ValueError`
subclass); `main.py` raises `RuntimeError`. Three regression tests assert the
rejection, and the suite passes under both `pytest` and `python -O -m pytest`.

> **Rule of thumb:** `assert` is for statements about your program that you
> believe cannot be false. Anything validating *data* must raise.

---

## F-02 — Unpinned dependencies · Medium (supply chain)

**File:** `requirements.txt`
**Class:** CWE-1104 (Use of Unmaintained/Unverified Third-Party Components)

`pandas`, `numpy`, `pytest`, `pytest-cov` were declared with no version
constraint. Every CI run resolved to whatever was newest on PyPI at that moment,
so the artefact built today is not the artefact built yesterday, and a malicious
or compromised release enters the build with no human decision. This is the
`event-stream` / `ua-parser-js` pattern; it remains one of the highest-yield
real-world attack paths.

`pandas` and `numpy` between them pull a substantial transitive tree, so the
trusted set is far larger than four names.

**Fix applied:** exact pins (`pandas==3.0.5`, `numpy==2.4.6`, `pytest==9.1.1`,
`pytest-cov==7.1.0`), each verified installable with the full suite green.

**Residual risk (not fixed here):** pins are not hashes. `--require-hashes` with
a compiled lockfile (`pip-compile --generate-hashes`, or `uv lock`) also defeats
a registry that serves different bytes for the same version. Runtime and test
dependencies are also still merged into one file, so `pytest` ships in the
production image; splitting `requirements-dev.txt` would shrink it further.

---

## F-03 — GitHub Actions pinned to mutable tags · Medium (supply chain)

**File:** `.github/workflows/ci.yml`
**Class:** CWE-829 (Inclusion of Functionality from Untrusted Control Sphere)

`actions/checkout@v4` and `actions/setup-python@v5` reference **tags**, which are
mutable git refs. Anyone able to move the `v4` ref in the upstream repository —
via a maintainer account compromise, as in the `tj-actions/changed-files`
incident — instantly executes their code inside every workflow that trusts the
tag, retroactively, with that workflow's token and secrets.

**Fix applied:** both pinned to the commit SHA the tag resolved to at audit time,
with the version in a trailing comment:

```yaml
uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262      # v4.4.0
uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0
```

This is behaviourally identical today and immune to a tag being moved tomorrow.
Dependabot understands the comment and will still offer upgrades.

---

## F-04 — `GITHUB_TOKEN` granted default permissions · Low

**File:** `.github/workflows/ci.yml`
**Class:** CWE-250 (Execution with Unnecessary Privileges)

No `permissions:` block was declared, so `GITHUB_TOKEN` inherited the repository
or organisation default. On older repositories that default is
**read/write on all scopes**. Neither job needs anything beyond reading the
checkout. Combined with F-03, a compromised action would have received a token
able to push code and mutate releases.

**Fix applied:** `permissions: contents: read` at workflow level.

> The `pull_request` trigger is used, **not** `pull_request_target` — so fork PRs
> run without repository secrets and cannot read the token. That is already
> correct and was deliberately left alone. Had this been `pull_request_target`
> with a checkout of `github.event.pull_request.head.sha`, it would be a
> critical finding: arbitrary fork code executing with full secret access.

---

## F-05 — Container runs as root · Low

**File:** `Dockerfile`
**Class:** CWE-250

The runtime stage declared no `USER`, so `main.py` executed as uid 0. Container
root is still uid 0 to the host kernel; a container-escape primitive (a kernel
bug, a careless bind-mount, a misconfigured socket) starts from a far stronger
position than an unprivileged process would.

**Fix applied:** dedicated `appuser` (uid 10001), owns `/app`, `USER appuser`
before `CMD`.

---

## F-06 — Unfiltered build context copied into the image · Low

**File:** `Dockerfile` (`COPY . .`), absence of `.dockerignore`
**Class:** CWE-538 (Insertion of Sensitive Information into Externally-Accessible File)

With no `.dockerignore`, `COPY . .` copied the **entire** working tree into the
image — including `.git`, and therefore full history. Where a secret was ever
committed and later removed, it remains in `.git` and ships in the image, from
which anyone with pull access can recover it. Nothing sensitive is in this
repository's history today; the defect is that the pattern provides no guard if
one ever lands.

**Fix applied:** `.dockerignore` excluding `.git`, `.github`, `tests/`,
`output/`, caches, and common secret extensions.

---

## Reviewed and found NOT vulnerable

Recording what you cleared is as important as what you found — it shows coverage
and stops the same ground being re-walked.

| Area | Assessment |
|---|---|
| `pipeline/load.py` SQL | `to_sql` is parameterised by pandas; the `CREATE VIEW` is a static literal. No concatenation of untrusted input anywhere. **No SQL injection.** |
| `ticker` parameter | Reaches a pandas column value and `print()` only. Never interpolated into SQL, a shell, or a path. **Not injectable.** |
| `${{ github.sha }}` in `run:` | The classic GitHub Actions script-injection sink, but `github.sha` is a 40-char hex value controlled by GitHub, not by an attacker. **Not exploitable.** Moved to an `env:` variable regardless, because that is the pattern that stays safe when someone later swaps in an attacker-controlled context like `github.event.pull_request.title`. |
| Path handling in `load.py` | `DB_PATH` / `CSV_PATH` are module constants; no user input reaches a filesystem path. **No traversal.** |
| Deserialisation | No `pickle`, `yaml.load`, `eval`, or `exec` in the codebase. |
| Secrets | No credentials, tokens, or keys in tree or in `git log -p`. The workflow consumes no secrets. |

---

## Verification

```
pytest tests/ -q                 →  17 passed
python -O -m pytest tests/ -q    →  17 passed   (F-01 regression)
coverage, pipeline/transform.py  →  100%
```
