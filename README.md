# optimly (Python)

Read-only client for the public [Optimly Brand Index](https://optimly.ai).

Status: **scaffold**. The HTTP client lands next; today the package only
exposes `hello()` and `BASE_URL` so the build and test pipeline is exercisable.

## Development

The host needs Docker and nothing else — no Python, no virtualenv. Each target
runs the toolchain inside the image:

```sh
make check          # 3.14 + 3.15 matrix: import the package and run pytest
make test           # the default Python (3.15) only
make shell          # interactive shell in the 3.15 image
```

The interpreter version is a single build argument (`PYTHON_VERSION`), so the
matrix and a local run share one Dockerfile.
