pip freeze > requirements.txt

pip install -r requirements.txt

python3 -m venv venv

source venv/bin/activate

<!-- se não tiver instalado -->
pip install pyinstaller

pyinstaller --onefile --noconsole main.py

<!-- Para sair -->
deactivate


instalar dependencias 

pip install pipreqs
pipreqs . --force