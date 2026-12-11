.PHONY: test vector clean

test:
	python -m unittest discover -s tests -v

vector:
	mkdir -p build
	python src/assembler.py examples/not_vector9.csv build/not_vector9.bin
	python src/interpreter.py build/not_vector9.bin \
		build/not_vector9-memory.csv 420 428

clean:
	rm -rf build __pycache__ src/__pycache__ tests/__pycache__
