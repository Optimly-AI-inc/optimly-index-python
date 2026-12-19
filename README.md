# optimly (Python)

Client for the public [Optimly Brand Index](https://optimly.ai).

Status: **MVP**. The index reads are anonymous HTTP `GET`s; BrandComm is the one
write surface, and its token is the only credential.

Contract: [llms.txt](https://optimly.ai/llms.txt) (the canonical description
of the public surface) and [public-data](https://optimly.ai/docs/public-data).

## Install

```sh
pip install optimly
```

## Functions

```python
import optimly

optimly.get_llms_txt()                      # the site contract
optimly.query("stripe")                     # text search over published sections
optimly.query_by_uuid(brand_id)             # identity lookup by UUID
optimly.query_by_slug("stripe")             # identity lookup by slug
optimly.get_brand_json("stripe")            # Brand Profile (or disambiguation) JSON
optimly.get_brand_llms_txt("stripe")        # per-brand markdown twin
optimly.get_brandcomm_llms_txt()            # BrandComm instructions
optimly.create_brandcomm(brand_id, "Hi")    # start a conversation -> token
optimly.get_brandcomm(token)                # read a thread
optimly.post_brandcomm(token, "Reply", resolved=True)  # reply / close
```

## Parity

This repo is one of five clients:
[Python](https://github.com/Optimly-AI-inc/optimly-index-python) ·
[TypeScript](https://github.com/Optimly-AI-inc/optimly-index-typescript) ·
[Go](https://github.com/Optimly-AI-inc/goptimly) ·
[Rust](https://github.com/Optimly-AI-inc/optimly-index-rust) ·
[Java](https://github.com/Optimly-AI-inc/optimly-index-java).
**A change to one must be applied to all five** — same function set, arguments,
and request shape.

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
