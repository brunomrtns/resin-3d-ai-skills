---
name: evolucao-continua
description: Regra Absoluta de Atualização Constante (git pull antes de qualquer pesquisa/ação, resolvendo eventuais conflitos locais) e Evolução Contínua direto na branch única main (commit e git push origin main pré-aprovados pelo dono do repositório, sem branches paralelas nem PR/MR).
---

# Skill: Atualização Constante e Evolução Contínua na `main` (`evolucao-continua`)

Esta skill garante duas leis absolutas deste repositório:
1. **Atualização Constante (Regra #0)**: nunca trabalhar em cópia desatualizada — sincronizar com `origin/main` **antes** de pesquisar arquivos ou executar qualquer tarefa.
2. **Evolução Contínua na `main`**: toda alteração, melhoria, correção, aprendizado ou perfil validado é **commitado e enviado direto para `origin/main`** (permissão permanente do dono do repositório — **nunca crie branches nem abra PR/MR**).

---

## 1. Atualização Constante (Obrigatória ANTES de Pesquisar no Projeto)

Antes de ler arquivos do projeto, pesquisar código ou rodar qualquer outra skill, execute:

```powershell
.\scripts\sync_repo.ps1
```
*(Fora do PowerShell: `git pull --rebase --autostash origin main`.)*

### Comportamento do `sync_repo.ps1`
- Garante que o repositório está na branch `main`.
- Faz `git fetch origin main` (se estiver offline, sai com código `0` sem travar).
- Atualiza usando `git pull --rebase --autostash origin main` (absorve automaticamente alterações locais sem conflito).
- Atualiza o `.venv` automaticamente se `pyproject.toml` tiver mudado.
- Se houve atualização real, avise o usuário em 1 frase curta (*"Atualizei a `main` com as últimas mudanças antes de começar."*).

### E se houver alteração local sem commit ou conflito (`código 1` / `CONFLITO_DETECTADO`)?
Pela regra de Evolução Contínua isso não deveria ocorrer, mas **se acontecer, NUNCA pule a atualização**:
1. Rode `git status` e `git diff` para entender as alterações locais e os arquivos em conflito.
2. **Resolva os conflitos manualmente** preservando tanto o que veio de `origin/main` quanto o trabalho local válido (nunca apague trabalho útil sem conferir).
3. Finalize o rebase/stash:
   ```powershell
   git add <arquivos-resolvidos>
   git rebase --continue
   ```
   *(Se o conflito veio do `--autostash` ao reaplicar, após resolver rode `git stash drop` apenas depois de confirmar que as mudanças estão salvas no working tree.)*
4. Se as alterações locais resolvidas forem melhorias válidas do projeto, **commite e suba para `origin/main`** seguindo a seção 3 abaixo — deixando a `main` limpa e sincronizada.

---

## 2. Evolução Contínua Direto na `main` (Permissão Pré-Aprovada)

> **Autorização permanente do dono do repositório**: a IA tem permissão pré-aprovada para fazer **`git commit` e `git push origin main` diretamente na `main`**, sem pedir autorização a cada alteração e **sem criar branches ou Pull Requests / MRs**.

### Quando commitar e subir para a `main`
Sempre que a sessão alterar o projeto ou produzir algo reutilizável:
- **Qualquer edição solicitada** em skills, docs, scripts ou testes;
- **Perfil/parâmetro validado**: resina nova ou combinação resina + temperatura + película que imprimiu bem → registrar em `docs/perfis-validados.md` (com link para o log em `logs/`);
- **Regra aprendida em 1 frase**: correção ditada pelo usuário ou erro que não deve se repetir → registrar em `docs/aprendizados.md` seguindo duas travas:
  1. **Menor alcance**: registre exatamente para o escopo comprovado (ex.: *"Resina X abaixo de 20 °C"*), sem generalizar para *"toda resina"*.
  2. **Checagem de reincidência**: antes de adicionar, confira se já existe regra parecida em `docs/aprendizados.md`. Se já existia e o erro se repetiu, marque `[REINCIDENCIA]` e reforce a regra diretamente na skill correspondente.
- **Nova automação ou correção real**: correção de bug, nova flag, script ou melhoria clara em documentação.

### Quando NÃO commitar (anti-ruído)
- Dúvidas simples já documentadas ou execuções rotineiras que não alteraram nada nem trouxeram aprendizado novo.

---

## 3. Protocolo Seguro de Commit e Push Direto na `main`

1. **Garanta estar na `main` atualizada**:
   ```powershell
   git checkout main
   .\scripts\sync_repo.ps1
   ```
2. **Aplique a melhoria** (doc, skill, script, teste ou log sanitizado).
3. **Checklist obrigatório antes do commit**:
   - **Privacidade**: confira `git diff --cached` — **proibido** commitar caminhos pessoais (`C:\Users\<nome>`), `.env`, IPs privados, credenciais, `hardware/ambiente-local.md` ou arquivos 3D pesados (`.stl`/`.goo`/`.ctb`).
   - **Testes**: se alterou qualquer arquivo em `scripts/`, rode `.\.venv\Scripts\python.exe -m pytest -q` e confirme 100% passando.
4. **Commit e push direto na `main`** (nunca usar `--force` nem apagar histórico):
   ```powershell
   git add -A
   git commit -m "<tipo>: <resumo objetivo>"
   git push origin main
   ```
   *(Se o `git push` rejeitar porque houve commit remoto durante a sessão, rode `git pull --rebase origin main`, resolva eventual conflito e dê `git push origin main` novamente. Se o PC estiver offline, mantenha o commit salvo na `main` local e avise em 1 linha.)*
5. **Informe o usuário em 1 linha** no fim da resposta com o hash do commit enviado (ex.: *"Atualizei a `main` com essa melhoria (`commit abc1234`)."*).
