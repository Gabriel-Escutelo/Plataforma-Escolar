# Arquitectura e regras de negócio

## Tecnologias

- Python 3.12
- Django 6.1.4
- PostgreSQL 16
- django-unfold para a interface de administração
- Templates Django e CSS responsivo para autenticação/perfil

## Entidades

- `Utilizador`: identidade de autenticação Django.
- `Classe`: uma das nove classes escolares.
- `Turma`: letra A, B ou C dentro de uma classe; combinação classe/letra única.
- `Aluno`: dados pessoais e relação muitos-para-muitos com encarregados.
- `Encarregado`: dados pessoais, BI único e estado de eliminação lógica.
- `Matricula`: relação um-para-um com aluno e relação com turma.

## Integridade funcional

- Um aluno tem exactamente uma matrícula.
- Um aluno deve ter entre um e dois encarregados através dos formulários administrativos.
- Uma turma B exige pelo menos três alunos activos na turma A da mesma classe; turma C exige o mesmo na B.
- A criação da turma e gravação da matrícula decorrem numa transacção.
- A transferência actualiza a matrícula existente.
- Alunos e encarregados são eliminados logicamente; as relações históricas não são apagadas automaticamente.
- Uma conta de utilizador é independente dos registos escolares.

## Acesso

O registo atribui `is_staff=True`, mas `is_superuser=False`, e adiciona a conta ao grupo `Gestores Escolares`. O grupo recebe permissões dos modelos escolares e não recebe permissões de `Utilizador` nem `Group`. O modelo de utilizador não está exposto no Django Admin. A política funcional permite que qualquer pessoa que complete o registo tenha acesso aos dados escolares; isto é uma decisão explícita do projecto e deve ser considerada antes de uma publicação pública.

## Componentes

- `escola/models.py`: entidades e regras de eliminação.
- `escola/forms.py`: validação de alunos e matrículas.
- `escola/forms_auth.py`: formulários de registo, perfil e eliminação de conta.
- `escola/views_auth.py`: fluxos de autenticação e perfil.
- `escola/urls.py`: rotas públicas.
- `escola/admin.py`: painel de gestão escolar.
- `escola/signals.py`: criação de classes e permissões do grupo.
- `config/settings.py`: configuração, PostgreSQL, email e segurança.
