Este projeto é um sistema simples de cadastro e gerenciamento de clientes para um hortifruti, desenvolvido em Python, utilizando PostgreSQL na nuvem via Supabase.

🚀 Tecnologias utilizadas:
Python 3
PostgreSQL
Supabase
psycopg2
python-dotenv
Git & GitHub

Pré-requisitos:
Antes de rodar o projeto, você precisa ter instalado:
Python 3.10 ou superior
pip
PostgreSQL (não precisa local, pois o banco está na nuvem)


🔗 Configuração do Banco de Dados (OBRIGATÓRIO)
Este projeto não funciona sem a variável de ambiente DB_URL.
Use este formato abaixo para se conectar ao banco:
DB_URL=postgresql://hortifruti_user.hceozetuvlurtwucfzyt:123456@aws-0-us-west-2.pooler.supabase.com:5432/postgres


Como configurar o projeto
1️⃣ Clone o repositório
git clone https://github.com/seu-usuario/seu-repositorio.git
cd desafio_hortifruti

2️⃣ Crie o arquivo .env
Na raiz do projeto, crie um arquivo chamado .env e cole:
DB_URL=postgresql://hortifruti_user.hceozetuvlurtwucfzyt:123456@aws-0-us-west-2.pooler.supabase.com:5432/postgres

⚠️ Nunca faça commit do arquivo .env

3️⃣ Instale as dependências
pip install psycopg2 python-dotenv

4️⃣ Execute o projeto
python main.py
(ou o nome do arquivo principal do sistema)

🔐 Boas práticas
Nunca suba .env para o GitHub
Use variáveis de ambiente
Separe lógica de banco da lógica de negócio
Feche sempre a conexão com conn.close()

📌 Observação final
Este projeto foi desenvolvido com foco em aprendizado, prática com banco em nuvem e versionamento, sendo ideal para portfólio de Python / Backend / Dados.
