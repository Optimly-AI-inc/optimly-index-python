# syntax=docker/dockerfile:1
#
# Build and test image for the Python client. The host needs only Docker.
#
# The Python version is a build argument so the same Dockerfile serves the
# whole support matrix: `make check` runs 3.14 and 3.15 against one definition.
ARG PYTHON_VERSION=3.15
FROM python:${PYTHON_VERSION}-slim

ARG PYTHON_VERSION

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /src

RUN pip install --upgrade pip

# Third-party dependencies are installed from their requirement strings alone,
# so this layer caches until the dependency set itself changes. The package
# cannot be installed before its sources are present: the version is dynamic and
# setuptools resolves it from `optimly.__version__`.
COPY pyproject.toml README.md ./
RUN pip install "httpx>=0.29" "pytest>=9.2"

COPY . .
RUN pip install --no-deps -e .

# The interpreter this image provides, reported by `make versions`. Failing here
# means the base image and the package metadata disagree.
RUN python -c "import optimly, sys; print('optimly', optimly.__version__, 'on', sys.version.split()[0])"

# Tests are NOT run at build time: the Makefile runs them, so a source edit
# re-runs the suite without rebuilding the image.
CMD ["pytest", "-q", "-p", "no:cacheprovider"]
