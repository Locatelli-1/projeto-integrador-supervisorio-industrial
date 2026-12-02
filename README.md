# Sistema Supervisório Industrial — Projeto Integrador

Aplicação acadêmica em Python/Streamlit para supervisão de uma célula industrial simulada no Open Industry Project. O OIP/PLC é mantido como projeto independente; este repositório contém o supervisório e suas integrações.

## Processo supervisionado

- Cinco esteiras, dois robôs e três sensores de presença (Sensor1, Sensor2 e SensorEntrada).
- Leitura das variáveis publicadas pelo PLC por OPC UA.
- Comandos do supervisório limitados a `Start` e `Reset`, conforme a implementação atual.
- Histórico das variáveis e transições operacionais armazenado no MySQL.

## Tecnologias

Python, Streamlit, Pandas, Plotly, MySQL, SQLAlchemy, OPC UA, Boto3/AWS CloudWatch, Git e GitHub.

## Funcionalidades

### Login e controle de acesso
- Autenticação no MySQL com hash bcrypt.
- Verificação do status da conta.
- Perfis `admin`, `engenheiro` e `operador`, com menus e permissões distintos.
- Registro de logins, logouts e tentativas inválidas.

### Banco de dados MySQL

Banco: `teste_professor`. Tabelas utilizadas: `usuarios`, `eventos` e `leituras_sensores`.

- `usuarios`: contas, hash de senha, perfil e status.
- `eventos`: eventos operacionais e de segurança, com equipamento, usuário e nível.
- `leituras_sensores`: amostras de tags OPC UA, com equipamento, variável, valor e unidade.
- A tela Banco de Dados permite consultar eventos; a tela Gráficos consulta as leituras e apresenta amostras brutas.

O código utiliza as tabelas existentes e não executa migração destrutiva nem apaga registros.

### Gráficos e análise
- Séries temporais interativas de velocidade das cinco esteiras.
- Estados de motores e feedbacks de funcionamento.
- Sensores de presença, incluindo SensorEntrada.
- Etapas e execução dos dois robôs.
- Acionamentos observados e estimativa de tempo ligado com critério de lacuna máxima.
- Eventos operacionais agregados por dia.

### Monitoramento de segurança
- Logs locais, persistência de eventos no MySQL e envio/consulta no AWS CloudWatch.
- Filtros por período, nível e usuário.
- Indicador de tentativas inválidas de autenticação.

## Configuração

Crie um ambiente virtual e instale as dependências:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install streamlit pandas plotly mysql-connector-python sqlalchemy pymysql bcrypt boto3 opcua
```

Configure `.env` localmente (não versionar):

```dotenv
DB_HOST=localhost
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
DB_PORT=3306
DB_NAME=teste_professor
OPC_UA_URL=opc.tcp://10.211.55.3:4843
OPC_NAMESPACE_INDEX=1
OPC_NODE_PREFIX=Main
```

As credenciais AWS devem ser fornecidas pelo ambiente seguro da sessão AWS; não inserir chaves no código ou no Git.

## Criar usuário inicial

Execute `python criar_usuarios.py`. O script solicita usuário, perfil e senha no terminal, exige senha com no mínimo 12 caracteres e não contém credenciais padrão.

## Executar

```bash
streamlit run app.py --server.port 8502
```

Acesse `http://localhost:8502`. O servidor OPC UA e o MySQL precisam estar disponíveis para monitoramento e persistência.

## Arquivos principais

- `app.py`: inicialização, sessão e navegação por perfil.
- `telas.py`: login, processo, consultas MySQL, gráficos, monitoramento e cadastro.
- `autenticacao.py`: autenticação e logout.
- `conexao_banco.py`: conexão MySQL Connector e SQLAlchemy.
- `classe_gerenciador.py`: logs locais, MySQL e CloudWatch.
- `Classe_OPC.py`: cliente OPC UA.
- `criar_usuarios.py`: cadastro inicial seguro.

## Repositório

https://github.com/Locatelli-1/projeto-integrador-supervisorio-industrial
