# Carrossel — Plataforma de Gestão Escolar

Aplicação de gestão escolar construída com Django 6.1.4, PostgreSQL 16 e Python 3.12.

## Funcionalidades

- Gestão de alunos, encarregados, classes, turmas e matrículas através do Django Admin com django-unfold.
- Classes da 1.ª à 9.ª criadas automaticamente após as migrações.
- Um registo de matrícula por aluno; transferência actualiza a turma da matrícula existente.
- Associação de um a dois encarregados por aluno e regras de eliminação lógica.
- Registo público, autenticação, perfil, edição de perfil, alteração e recuperação de palavra-passe.
- Cada conta registada recebe acesso normal ao painel escolar, sem ser superutilizador e sem permissão para gerir contas de terceiros.
- Eliminação de conta exige a palavra-passe actual e não elimina dados escolares.

## Requisitos

- Python 3.12+
- PostgreSQL 16+
- Dependências de `requirements.txt`

## Configuração local

1. Criar e activar um ambiente virtual.
2. Instalar dependências: `pip install -r requirements.txt`.
3. Criar uma base de dados PostgreSQL e um utilizador com permissões sobre ela.
4. Criar `.env` na raiz (não versionar):

```env
DJANGO_SECRET_KEY=coloca-uma-chave-secreta-forte
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_NAME=plataforma_escolar
DATABASE_USER=gestor_escolar
DATABASE_PASSWORD=a-tua-palavra-passe
DATABASE_HOST=localhost
DATABASE_PORT=5432
```

5. Executar `python manage.py migrate`.
6. Criar um superutilizador inicial: `python manage.py createsuperuser`.
7. Iniciar: `python manage.py runserver`.
8. Abrir `/entrar/` para autenticação e `/admin/` para a gestão escolar.

## Email e recuperação de palavra-passe

Por omissão, o Django usa o backend de consola: o link de recuperação aparece no terminal do servidor. Para produção, configurar `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` e `DEFAULT_FROM_EMAIL` no ambiente.

## Produção

Definir `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY` forte, `DJANGO_ALLOWED_HOSTS` com os domínios reais, configurar HTTPS e email, executar `python manage.py collectstatic` e aplicar as migrações. Não publicar `.env`, a base de dados, `.venv` ou credenciais.

## Testes

Executar `python manage.py check` e `python manage.py test`. Os testes usam a base de dados de teste configurada pelo Django; o utilizador PostgreSQL precisa de permissão para criar a base de dados de teste ou deve ser configurada uma base de testes adequada.

## Decisões de acesso

O registo público foi implementado conforme o requisito funcional: qualquer conta nova recebe acesso às operações escolares. A conta não é superutilizador, não pode gerir contas de outros utilizadores e não recebe permissões sobre o modelo de utilizador. Esta política significa que qualquer pessoa que consiga registar-se pode alterar dados escolares; proteger o registo com convite ou aprovação seria uma alteração de requisito.
