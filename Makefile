# Every target runs in Docker. The host needs Docker and nothing else — no
# Python, no virtualenv, no pip cache. That keeps the build reproducible and
# stops this repository from writing anything outside the checkout.
#
# The supported interpreters live in one place: PYTHON_VERSIONS. Add a version
# there and the matrix, the CI gate and `make check` all follow.
IMAGE           := optimly-index-python-dev
PYTHON_VERSIONS := 3.14 3.15
DEFAULT_PYTHON  := 3.15
DOCKER          := docker

.PHONY: help build build-all test test-all check shell clean

help: ## Show this help
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk -F':.*?## ' '{printf "  %-12s %s\n", $$1, $$2}'

build: ## Build the image for the default interpreter
	$(DOCKER) build --build-arg PYTHON_VERSION=$(DEFAULT_PYTHON) -t $(IMAGE):$(DEFAULT_PYTHON) .

build-all: ## Build an image per supported interpreter
	@for v in $(PYTHON_VERSIONS); do \
		$(DOCKER) build --build-arg PYTHON_VERSION=$$v -t $(IMAGE):$$v . || exit 1; \
	done

test: build ## Run the suite on the default interpreter
	$(DOCKER) run --rm -v "$(CURDIR)":/src -w /src $(IMAGE):$(DEFAULT_PYTHON) pytest -q -p no:cacheprovider

test-all: build-all ## Run the suite on every supported interpreter
	@for v in $(PYTHON_VERSIONS); do \
		echo "--- Python $$v"; \
		$(DOCKER) run --rm -v "$(CURDIR)":/src -w /src $(IMAGE):$$v pytest -q -p no:cacheprovider || exit 1; \
	done

check: test-all ## The full gate CI runs: the whole interpreter matrix

shell: build ## Interactive shell in the default interpreter image
	$(DOCKER) run --rm -it -v "$(CURDIR)":/src $(IMAGE):$(DEFAULT_PYTHON) bash

clean: ## Remove the local images
	-@for v in $(PYTHON_VERSIONS); do $(DOCKER) rmi $(IMAGE):$$v; done
