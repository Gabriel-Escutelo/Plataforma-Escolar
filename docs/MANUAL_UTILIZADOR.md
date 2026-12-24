# Manual de utilização — Carrossel

## 1. Criar uma conta

1. Abrir `/registar/`.
2. Preencher nome de utilizador, nome, apelido, e-mail e palavra-passe.
3. Confirmar a palavra-passe e submeter.
4. Após o registo, a sessão é iniciada e o perfil fica disponível.

Uma conta comum tem acesso à gestão escolar, mas não é superutilizador e não pode consultar nem gerir contas de terceiros.

## 2. Entrar e sair

- Entrar: `/entrar/`.
- Terminar sessão: botão no perfil ou formulário de saída.
- Esquecimento de palavra-passe: escolher “Esqueci-me da palavra-passe”. Em desenvolvimento, o link é apresentado no terminal do servidor; em produção, é enviado pelo serviço de email configurado.

## 3. Perfil

No menu “Meu Perfil” do painel ou em `/perfil/`, é possível consultar os dados pessoais, alterar nome/apelido/e-mail, alterar palavra-passe e eliminar a própria conta.

A eliminação exige a palavra-passe actual. A conta é eliminada, mas os dados escolares não são apagados.

## 4. Gestão escolar

No painel `/admin/` estão disponíveis Alunos, Classes, Turmas e Encarregados.

### Alunos

- Preencher dados pessoais e seleccionar um ou dois encarregados activos.
- Cada aluno deve ter pelo menos um encarregado.
- A matrícula é obrigatória e única por aluno.
- Para transferir, editar a matrícula existente e seleccionar classe/turma de destino.
- A eliminação é lógica: o aluno deixa de aparecer nas listagens activas, mas o registo e a matrícula são preservados.

### Encarregados

- O BI é obrigatório e único.
- Um encarregado pode estar associado a vários alunos.
- Não é possível eliminar um encarregado activo se algum aluno activo ficar sem encarregado activo.
- Quando um aluno é eliminado, os seus encarregados sem outros alunos activos são também marcados como eliminados.

### Classes e turmas

- As classes da 1.ª à 9.ª são criadas automaticamente após as migrações.
- A Turma A é criada na primeira matrícula nessa classe.
- A Turma B só pode ser criada quando A tiver pelo menos 3 alunos activos; C depende de B ter pelo menos 3 alunos activos.
- O mínimo de 3 é temporário para testes. Antes da utilização real, confirmar se deve passar para 10.
- Turmas existentes permanecem mesmo quando o número de alunos diminui.

## 5. Apoio e manutenção

Em caso de erro de acesso, confirmar se a conta está autenticada e se as migrações foram aplicadas. Para alterações de dados sensíveis, efectuar cópia de segurança da base de dados antes da operação.
