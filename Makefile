ifeq ($(OS),Windows_NT)
    PYTHON := py
else
    PYTHON := python3
endif

Makefile makefile GNUmakefile:: ;

.PHONY: FORCE
FORCE:

%: FORCE
	$(PYTHON) -m $@.$@