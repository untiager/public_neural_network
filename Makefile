##
## EPITECH PROJECT, 2025
## Neural Network
## File description:
## The Makefile of the Neural Network project.
##

PYTHON	=	venv/bin/python

.PHONY: all build setup lint reformat clean fclean re unit_tests tests_run

all:
	@echo -e "\033[32m\033[1mUse 'make setup' to set up the project environment.\033[0m"
	@echo -e "\033[32m\033[1mThen use 'make build' to compile the project.\033[0m"

build: setup
	@$(PYTHON) -m py_compile my_torch_generator src/*.py
	@$(PYTHON) -m py_compile my_torch_analyzer src/*.py
	@chmod +x my_torch_generator my_torch_analyzer
	@echo -e "\033[32m\033[1mProject compiled with 0 errors.\033[0m"

setup:
	@python -m venv venv
	@$(PYTHON) -m pip install --upgrade pip setuptools || true
	@venv/bin/pip install -r requirements.txt
	@git config core.hooksPath .github/hooks
	@echo -e "\033[32m\033[1mPlease use 'source venv/bin/activate' to activate the virtual environment.\033[0m"
	@echo -e "\033[32m\033[1mProject setup completed.\033[0m"

lint:
	@pylint src/*.py tests/*.py
	@echo -e "\033[32m\033[1mLinting completed.\033[0m"

reformat:
	@black src/ tests/ tools/
	@echo -e "\033[32m\033[1mCode reformatted with Black.\033[0m"

clean:
	@rm -rf *.pyc
	@rm -rf __pycache__
	@rm -rf .coverage
	@echo -e "\033[31mProject cleaned.\033[0m"

fclean: clean
	@rm -rf docs/coverage
	@rm -rf venv
	@echo -e "\033[31mFull clean completed.\033[0m"

re: fclean all

unit_tests:
	@$(PYTHON) -m unittest tests/*.py
	@echo -e "\033[32m\033[1mUnit tests passed.\033[0m"

tests_run: clean
	@coverage run -m unittest tests/*.py
	@coverage report -m
	@coverage html -d docs/coverage
	@echo -e "\033[32m\033[1mTests ran successfully.\033[0m"
	@echo -e "\033[34m\033[1mCoverage report generated in docs/coverage/index.html\033[0m"
