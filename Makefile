.PHONY: test demo serve report
test:
	python3 -m unittest discover -s tests -v
demo:
	PYTHONPATH=src python3 scripts/run_demo.py
serve:
	PYTHONPATH=src python3 -m jobtracker serve --port 8765
report:
	PYTHONPATH=src python3 -m jobtracker --db demo.db report --format html --output report.html
