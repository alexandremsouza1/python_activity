pip freeze > requirements.txt

pip install -r requirements.txt

python3 -m venv venv

source venv/bin/activate

pyinstaller --onefile --noconsole main.py

<!-- Para sair -->
deactivate