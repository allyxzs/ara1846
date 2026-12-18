.PHONY: test demo grafico serve assets check clean
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1846 demo
grafico:
	./bin/ara1846 grafico assets/grafico.svg
serve:
	./bin/ara1846 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1846 grafico /tmp/ara1846-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1846-grafico-check.svg
	./bin/ara1846 demo > /dev/null
	./bin/ara1846 guide exemplo/lines.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
