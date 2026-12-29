SHELL := /bin/bash
.SHELLFLAGS := -eo pipefail -c
export OPENBLAS_NUM_THREADS = 1
.PHONY: voices smoke experiment evaluate render check play bundle
voices:
	python ../voice_setup.py
	python english_setup.py
experiment:
	python -c "from gearbox import lock; print(lock())"
evaluate: experiment
	python gearbox.py
	python verify.py --data
smoke: evaluate
	python pilot2.py
	python screen.py pilot2
render: evaluate
	python cut.py
	python movie.py
	python posters.py
check:
	python verify.py
play:
	python screen.py
bundle: check
	python bundle.py "$${OUT:-build/package}"
