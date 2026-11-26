PY ?= python3
.PHONY: film validate narration keyframes shots music assemble smoke radio clean
film: validate narration keyframes shots music assemble
	@echo "Done: outputs/final/film_vertical.mp4 and film_horizontal.mp4"
validate:
	$(PY) -m pipeline.validate
smoke:
	$(PY) -m pipeline.smoke_test
narration:
	$(PY) -m pipeline.narration
keyframes:
	$(PY) -m pipeline.keyframes
shots:
	$(PY) -m pipeline.shots
music:
	$(PY) -m pipeline.music
assemble:
	$(PY) -m pipeline.assemble
clean:
	rm -rf outputs/.work outputs/clips outputs/final
