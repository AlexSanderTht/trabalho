A1Ferramentas está sendo desenvolvido em python e atualmente contém as ferramentas A1Tip, A1Pro, A1Listas e A1Rev que são baseadas em programas já existentes que foram programados em VBA. Outras ferramentas como MatExport e SpecGenerator são de uso exclusivo do SEA.

Global Config
git config --global user.name "Luiz Gustavo Schitz da Rocha"
git config --global user.email "luiz.rocha@a1.ind.br"

Create a new repository
git clone http://git.a1.ind.br/luiz.rocha/a1ferramentas.git
cd a1ferramentas
touch README.md
git add README.md
git commit -m "add README"
git push -u origin master

Push an existing folder
cd existing_folder
git init
git remote add origin http://git.a1.ind.br/luiz.rocha/a1ferramentas.git
git add .
git commit -m "Initial commit"
git push -u origin master

Push an existing Git repository
cd existing_repo
git remote rename origin old-origin
git remote add origin http://git.a1.ind.br/luiz.rocha/a1ferramentas.git
git push -u origin --all
git push -u origin --tag