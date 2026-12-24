#!bin/bash/
touch requirements.txt run.py .env .gitignore
echo ".env" > .gitignore
echo "init.sh" >> .gitignore
echo ".log" >> .gitignore
mkdir src
cd src
touch main.py __init__.py config.py
mkdir routers services schemas models repositories
cd routers && touch __init__.py && cd ..
cd services && touch __init__.py && cd ..
cd schemas && touch __init__.py && cd ..
cd models && touch __init__.py && cd ..
cd repositories && touch __init__.py && cd ..
cd ..
