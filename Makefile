.NOTPARALLEL:
.PHONY: all demo test survey baseline

all: demo test survey

demo:
	python3 -m optrecover

test:
	python3 -m unittest discover -s tests -v

survey:
	python3 -m optrecover.survey

baseline:
	python3 experiments/compare.py
