YEAR ?= $(shell date -u +%Y)
.PHONY: collect test preview demo
collect:
	python3 collector/collect.py --year $(YEAR)
test:
	python3 -m unittest discover -s tests -v
	node --check site/app.js
	node --check site/poster.js
	node --check site/share.js
	node tests/test_share.js
	node tests/test_poster.js
demo:
	python3 tests/demo.py
preview:
	python3 -m http.server 8080 --directory site
