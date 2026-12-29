SHELL := /bin/bash
.SHELLFLAGS := -eo pipefail -c
export OPENBLAS_NUM_THREADS = 1
.PHONY: voices smoke experiment evaluate render check play bundle
voices:
	python ../voice_setup.py
	python english_setup.py
experiment:
	python summit.py --train
	python traction.py --fit
evaluate: experiment
	python summit.py
	python traction.py
	python verify.py --data
smoke: evaluate
	python pilot.py
	python screen.py pilot3
render: evaluate
	python photos.py
	python cut.py
	python movie.py
	python posters.py
check:
	python verify.py
play:
	python screen.py
bundle: check
	python bundle.py "$${OUT:-build/package}"
