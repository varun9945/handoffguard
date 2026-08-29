.PHONY: test evaluate demo clean

test:
	python3 -m unittest discover -v

evaluate:
	python3 -m src.baseline --input data/cases.jsonl --output runs/baseline.jsonl
	python3 -m src.workflow --input data/cases.jsonl --output runs/agent.jsonl --traces
	python3 -m src.evaluate --cases data/cases.jsonl --baseline runs/baseline.jsonl --agent runs/agent.jsonl --output runs/results.json

demo:
	python3 run_demo.py

clean:
	rm -f runs/baseline.jsonl runs/agent.jsonl runs/results.json
