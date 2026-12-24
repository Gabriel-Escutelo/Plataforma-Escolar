# Relatório de verificação da versão entregue

Data da verificação: 24/12/2026.

## Verificações executadas

- `python manage.py check`: concluído sem problemas.
- `python manage.py test escola.tests`: 15 testes aprovados.
- `python manage.py makemigrations --check --dry-run`: nenhuma alteração de modelo/migração detectada.
- Compilação sintáctica dos ficheiros Python: aprovada na auditoria inicial.

## Ambiente dos testes

Os testes automatizados foram executados com Python 3.13.x e uma base de dados SQLite em memória, usando Django 6.1.4 e psycopg 3.3.10 disponibilizados no ambiente de trabalho. O projecto de destino continua a exigir Python 3.12.3, conforme o ambiente definido pelo utilizador; a execução com Python 3.12.3 deve ser repetida na instalação local. O projecto continua configurado para PostgreSQL por omissão.

## Limitação importante

Não havia servidor PostgreSQL disponível em `localhost:5432` neste ambiente. Por isso, não foi possível executar migrações, testes de integração ou verificar a ligação à base de dados PostgreSQL 16. A verificação `makemigrations --check` informou que não conseguiu consultar o histórico de migrações no PostgreSQL, mas terminou com “No changes detected”. Antes da apresentação/produção, executar novamente os testes na máquina do projecto com PostgreSQL activo.

## Cobertura dos testes

- Integridade de matrícula única por aluno.
- Eliminação lógica do aluno e preservação da matrícula.
- Protecção contra eliminação do único encarregado activo.
- Registo de conta comum com `is_staff=True` e `is_superuser=False`.
- Acesso ao painel e permissões escolares do grupo.
- Bloqueio de acesso anónimo ao perfil.
- Edição do perfil da própria conta.
- Eliminação da própria conta com palavra-passe e preservação de dados escolares.
- Ignorar tentativas de enviar privilégios administrativos no formulário público.
- Validação de encarregado obrigatório e limite máximo de dois encarregados.
- Bloqueio de criação de turma B sem o mínimo definido.
- Criação da turma A juntamente com a matrícula.
