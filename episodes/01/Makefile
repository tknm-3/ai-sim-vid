SHELL := /bin/bash
.SHELLFLAGS := -eo pipefail -c
export OPENBLAS_NUM_THREADS = 1
.PHONY: smoke experiment evaluate render check test
step.so: step.c
	$(CC) -Wall -O3 -shared -fPIC $< -o $@
test: step.so
	python -m unittest -v test_lab
smoke: test
	mkdir -p logs
	python search.py pilot | tee logs/pilot-run.txt
	python pilot.py
experiment: step.so
	mkdir -p logs
	python -u search.py experiment | tee logs/experiment-run.txt
evaluate: step.so
	python evaluate.py
	python diagnose.py
render:
	python narrate.py
	python edit.py
	python thumbs.py
check: test
	python verify.py
