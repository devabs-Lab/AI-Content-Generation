.PHONY: film all clean

film:
	python run.py

all: film

clean:
	python -c "import shutil, pathlib; [shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('outputs').glob('*') if p.name != '.gitkeep']"
