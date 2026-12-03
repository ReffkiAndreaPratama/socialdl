VENV ?= .venv
PY ?= $(VENV)/bin/python
PIP ?= $(VENV)/bin/pip

.PHONY: install venv run test doctor serve clean

venv:
	python3 -m venv $(VENV)

install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -e .
	$(PIP) install yt-dlp gallery-dl
	@command -v ffmpeg >/dev/null 2>&1 || echo "WARNING: ffmpeg not found. Install: apt install ffmpeg | brew install ffmpeg"
	@echo "Run: $(MAKE) doctor"

test:
	$(PIP) install pytest
	$(VENV)/bin/python -m pytest -q

doctor:
	$(VENV)/bin/socialdl --doctor

run:
	$(VENV)/bin/socialdl $(URL) -o downloads

serve:
	$(PIP) install -e ".[server]"
	$(VENV)/bin/python -m socialdl.server

clean:
	rm -rf $(VENV) *.egg-info __pycache__ downloads
