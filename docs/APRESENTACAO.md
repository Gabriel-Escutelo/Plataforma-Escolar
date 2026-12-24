# Roteiro de apresentação do projecto

## Slide 1 — Plataforma de Gestão Escolar Carrossel
Sistema web para organizar os principais registos escolares de uma escola do ensino primário e I ciclo.

## Slide 2 — Problema
A gestão manual de alunos, encarregados e turmas dificulta a consulta, actualização e consistência dos registos.

## Slide 3 — Objectivo
Centralizar a informação escolar numa aplicação web com regras de validação e controlo de acesso.

## Slide 4 — Tecnologias
Python 3.12, Django 6.1.4, PostgreSQL 16, django-unfold, HTML e CSS.

## Slide 5 — Módulos
Autenticação e perfil; alunos; encarregados; classes; turmas; matrículas.

## Slide 6 — Regras importantes
Uma matrícula por aluno; um a dois encarregados; turmas A/B/C com limites de criação; eliminação lógica de alunos e encarregados.

## Slide 7 — Segurança
Palavras-passe geridas pelo Django; CSRF; contas comuns sem superutilizador; perfil limitado à própria conta; eliminação de conta com confirmação da palavra-passe.

## Slide 8 — Demonstração
Criar conta, entrar, abrir painel, registar encarregado, registar aluno com matrícula, consultar turma, editar perfil e terminar sessão.

## Slide 9 — Testes e limitações
Apresentar os testes automatizados executados, indicar o ambiente utilizado e demonstrar que o teste PostgreSQL deve ser repetido na instalação final.

## Slide 10 — Conclusão e evolução
A aplicação organiza os registos escolares essenciais. Melhorias futuras podem incluir aprovação de contas, backups automáticos, auditoria de alterações e relatórios, mediante aprovação do âmbito.
