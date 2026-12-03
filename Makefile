.PHONY: docker-build docker-run build clean

VERSION := $(shell git rev-parse --short HEAD 2>/dev/null || echo "latest")
CURDIR := $(CURDIR)

NAME = viewo
IMAGE := $(NAME):$(VERSION)
IMAGE_NAME_PROD := ghcr.io/anaticulae/$(IMAGE)
IMAGE_NAME_TEST := ghcr.io/anaticulae/$(IMAGE)-test

docker-build:
	docker build -t $(IMAGE_NAME_TEST) -f env/test/Dockerfile .

docker-build-prod:
	docker build -t $(IMAGE_NAME_PROD) -f Dockerfile .

docker-upload:
	docker push $(IMAGE_NAME_TEST)

docker-upload-prod:
	docker push $(IMAGE_NAME_PROD)

docker-doctest: docker-decrypt
	docker run\
		-v $(CURDIR):/var/workdir \
		$(IMAGE_NAME_TEST) \
		"baw test docs"

docker-fasttest: docker-decrypt
	docker run\
		-v $(CURDIR):/var/workdir \
		$(IMAGE_NAME_TEST) \
		"baw test fast"

docker-longtest: docker-decrypt
	docker run\
		-v $(CURDIR):/var/workdir \
		$(IMAGE_NAME_TEST) \
		"baw test generate && baw test long"

docker-alltest: docker-decrypt
	docker run\
		-v $(CURDIR):/var/workdir \
		$(IMAGE_NAME_TEST) \
		"baw test generate && baw test all"

docker-selenium: docker-build
	docker compose -f env/selenium/selenium.yml up \
		--abort-on-container-exit \
		--exit-code-from tests

docker-lint: docker-build
	docker run\
		-v $(CURDIR):/var/workdir \
		$(IMAGE_NAME_TEST) \
		"baw lint all"

docker-run-prod: docker-build-prod
	docker run \
		-p 0.0.0.0:8080:8080 \
		$(IMAGE_NAME_PROD)

docker-decrypt: docker-build
	docker run\
		-v $(CURDIR):/var/workdir \
		-e HOVERPOWER_STORE=/var/workdir/hoverpower/repo \
		-e HOVERPOWER_SECRET \
		$(IMAGE_NAME_TEST) \
		"powerdownload && powerdecrypt"

docker-release: docker-build
	@if git describe --exact-match --tags HEAD >/dev/null 2>&1; then\
		echo "Current commit is already tagged. Skipping release."; \
	else \
		docker run \
			-v $(CURDIR):/var/workdir \
			-e GH_TOKEN \
			$(IMAGE_NAME_TEST) \
			"baw release --no_test --no_linter"; \
	fi
