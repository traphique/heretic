# Maintaining this fork

[traphique/heretic](https://github.com/traphique/heretic) maintains Heretic after
[p-e-w/heretic](https://github.com/p-e-w/heretic) was archived on 2026-11-28.
The license stays AGPL-3.0-or-later. Copyright and credit for the original
project stay with Philipp Emanuel Weidmann (`pew@worldwidemann.com`) and the
other contributors in the git history. See `NOTICE`.

The install name is still `heretic-llm`. The command is still `heretic`.
Do not rename either until the fork's maintainers decide to. Do not publish
this tree to PyPI, Docker Hub, or any other registry. See
[Releases](#releases).

## Setup

Development uses [uv](https://docs.astral.sh/uv/). The lockfile installs CPU
builds of PyTorch so tests and CI do not need a GPU.

```sh
uv python install 3.12
uv sync --frozen --all-extras
```

`.python-version` pins 3.12, which is also the interpreter used for the
reproducibility hashes. The package still declares `requires-python >= 3.10`.
Torch 2.15 and transformers 5.24 require Python 3.11 or newer, so a
Python 3.10 environment cannot install that production stack.

## Tests

Unit tests:

```sh
uv run python -m unittest discover -s tests -p 'test_*.py'
```

Lint, format, and types, matching CI:

```sh
uv run ruff format --check .
uv run ruff check --extend-select I .
uv run ty check --error-on-warning .
```

Reproducibility tests live under `tests/<model>/`. Each one runs `heretic` on
a tiny Hugging Face model and compares the saved weights with the hashes in
`SHA256SUMS.*`. How to add a case is documented in `tests/README.md`.

```sh
uv run tests/run_tests.py
```

These tests download only the tiny fixtures named in each `config.toml`
(models under `tiny-random/` and the small prompt datasets already pinned by
commit). Do not point CI at a full-size model.

PyTorch does not promise bitwise-identical weights across Python versions,
CPU vendors, or library versions. The committed `SHA256SUMS.ci*` files were
produced on the locked CPU stack with Python 3.12. CI runs the hash tests
only on that interpreter. Other supported Pythons run the unit tests.

### Production stack

The machines this fork is used on run torch 2.15.0 (CUDA 13.2 wheels,
`cu132`) and transformers 5.24.1. CI checks that combination on CPU, because
the CUDA wheel is large and these runners have no GPU. It does not replace
the locked stack, and it does not re-run the hash tests (those hashes belong
to torch 2.14.1+cpu and transformers 5.18.0).

```sh
uv sync --frozen --all-extras --python 3.12
uv pip install --python .venv "torch==2.15.0" \
  --index-url https://download.pytorch.org/whl/cpu \
  --index-strategy unsafe-best-match
uv pip install --python .venv "transformers[kernels]==5.24.1"
uv run python -m unittest discover -s tests -p 'test_*.py'
```

On a Blackwell GPU, install torch from the `cu132` index instead of `cpu`:

```sh
uv pip install --python .venv "torch==2.15.0" \
  --index-url https://download.pytorch.org/whl/cu132 \
  --index-strategy unsafe-best-match
```

There is no matching torchvision 0.30 wheel yet. torchvision 0.29.1+cpu
imports beside torch 2.15.0+cpu. Heretic only records the torchvision version
in its system report. It does not import torchvision on the abliteration path.

bitsandbytes 0.50.2 imports on that CPU stack. Quantized (`bnb_4bit`) runs
still need a CUDA build of bitsandbytes on the machine that loads the model.

## Dependency updates

`uv.lock` is the CI stack. Update it deliberately.

- Security fixes in libraries that do not participate in the forward pass
  (for example certifi, filelock, pyasn1, nltk) can be locked with
  `uv lock --upgrade-package <name>` and do not require new weight hashes.
- Python 3.15 has no source-build toolchain in CI. If a locked package has no
  cp315 wheel, upgrade that package, or a Python-version split of it, until
  `uv sync --frozen --python 3.15` installs from wheels.
- Do not bump torch, transformers, numpy, or bitsandbytes inside `uv.lock`
  unless you are ready to regenerate `SHA256SUMS.ci*` from a GitHub Actions
  run of `tests/run_tests.py` and to keep the production-stack job in sync.
  A lockfile bump changes the bytes of a "reproducible" model.
- The production pair (torch 2.15.0, transformers 5.24.1) is an overlay on
  top of the lock, covered by the `production-stack` CI job. When that pair
  moves, change the job and this document together.
- `[tool.uv] exclude-newer = "7 days"` keeps a brand-new upload out of a
  resolution for a week. Leave it in place.
- Do not add telemetry, phone-home checks, or uploads of models or datasets.

## Continuous integration

`.github/workflows/ci.yml` runs on pull requests and pushes to `master`.
It is CPU-only. `UV_PYTHON` is set from the matrix so each job really uses
the Python version in its name. `uv` would otherwise follow `.python-version`
and run every job on 3.12.

The workflow has `permissions: contents: read`. It does not publish anywhere
and it does not use upstream secrets.

## Releases

Release automation is disabled. `.github/workflows/release.yml` is a stub
that cannot run (`if: false`). Do not replace it with a publisher until both
of these are decided:

1. The distribution name. `heretic-llm` on PyPI belongs to the archived
   upstream project. Publishing this fork under that name needs a transfer
   from the current owner. Until then, a new name is required if anything
   is uploaded at all. The import package and the `heretic` command can stay
   as they are even if the distribution name changes. Candidates to decide
   among, not a decision: keep waiting on a transfer of `heretic-llm`, or
   publish as something like `traphic-heretic`.
2. The trusted publisher. A future workflow must use a trusted publisher on
   *this* repository only. Do not copy an upstream PyPI token, an upstream
   environment, or an upstream workflow secret. Do not push images to a
   registry under the upstream author's account.

There is no Docker publish path in this tree. Do not add one that tags
images as the upstream author.

Version numbers in `pyproject.toml` stay on `2.2.0.dev0` until a release is
actually cut. Tags `v2.0.0` and `v2.1.0` are the upstream releases and should
not be moved.

## Pulling fixes from other trees

Upstream left a queue of open pull requests when the repository was archived.
Two community trees have kept moving:

- [Vinay-Umrethe/heretic](https://github.com/Vinay-Umrethe/heretic). Same
  package name. The former community has been treating this as a place to
  continue discussion. Philipp did not name a successor.
- [Oathbreaker-AI/oathburn](https://github.com/Oathbreaker-AI/oathburn).
  Rebranded fork (`oathburn` on PyPI). It merged much of the stranded
  upstream pull-request queue and then added its own features. Useful as a
  source of patches. Do not take the rename.

To port a fix:

```sh
git remote add upstream https://github.com/p-e-w/heretic.git
git remote add vinay https://github.com/Vinay-Umrethe/heretic.git
git remote add oathburn https://github.com/Oathbreaker-AI/oathburn.git
git fetch upstream vinay oathburn
```

Read the diff. Port the change by hand when the other tree has renamed
modules or mixed the fix with unrelated edits. Keep the AGPL header and the
original copyright line. Afterward run the unit tests and, if the change can
affect weights, `uv run tests/run_tests.py` on Python 3.12. Update
`SHA256SUMS.*` only when the weight change is intentional. Prefer a new
`SHA256SUMS.ci*` file from the GitHub runner over overwriting a hash that
still matches an older release.

Refuse patches that add network telemetry, that upload model weights
somewhere other than the destination the user chose, or that embed
credentials.
