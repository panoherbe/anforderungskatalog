PYTHON ?= python3
CHROME ?= /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
HEUTE := $(shell TZ=Europe/Berlin date +%F)

.PHONY: pruefen test bilder

# Alles in einem Schritt: Tests, Prüfung, Exporte, Bericht, Muster -> ergebnisse/<Datum>/
pruefen:
	$(PYTHON) -m anforderungskatalog alles

test:
	$(PYTHON) -m unittest discover -s tests -t . -v

# Bildschirmfotos der beiden Berichte für die README (headless Chrome)
bilder:
	"$(CHROME)" --headless --hide-scrollbars --screenshot="$(CURDIR)/medien/bericht-katalog.png" --window-size=1400,1000 "file://$(CURDIR)/ergebnisse/$(HEUTE)/bericht.html"
	"$(CHROME)" --headless --hide-scrollbars --screenshot="$(CURDIR)/medien/bericht-fehler.png" --window-size=1400,1000 "file://$(CURDIR)/ergebnisse/$(HEUTE)/mit_fehlern/bericht.html"
