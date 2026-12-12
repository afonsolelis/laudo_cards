---
name: adicionar-carta
description: Cadastrar novas cartas graduadas no acervo do Laudo Cards, preparando e validando os dados, enviando imagens quando necessário e acrescentando a carta em site/data/cards.json. Use quando o usuário pedir para adicionar, cadastrar ou incluir uma carta; não use para simples mudanças de layout.
---

# Adicionar carta ao Laudo Cards

O site é estático e não tem backend nem banco de dados: o acervo é o arquivo
`site/data/cards.json`, e `site/laudo.html?id=<id>` renderiza qualquer carta a
partir dele. Cadastrar uma carta é acrescentar um objeto a esse arquivo. Nunca
crie uma página HTML individual por carta.

## Antes de começar

Leia [references/card-schema.md](references/card-schema.md) antes de preparar o
payload. Se o formato de `cards.json` tiver mudado depois desta skill, o arquivo
atual é a fonte de verdade.

Use como evidência, nesta ordem:

1. dados e imagens fornecidos pelo usuário;
2. texto legível no rótulo da graduadora e na própria carta;
3. página pública do certificado e fontes de catálogo confiáveis, quando
   necessárias.

Não invente certificado, nota, subgrades, preço de aquisição, proveniência ou
URLs. Pesquise metadados públicos somente quando faltarem e deixe claro o que
foi inferido. Faça perguntas apenas sobre campos obrigatórios que não possam ser
obtidos com segurança das evidências disponíveis.

## Autorização

Um pedido explícito para "adicionar", "cadastrar" ou "incluir" uma carta
autoriza acrescentá-la ao `cards.json` e enviar as duas imagens necessárias. Um
pedido para apenas analisar, pesquisar, revisar ou preparar os dados autoriza
somente validação e preflight; não altere o arquivo.

Esta skill não autoriza editar ou excluir cartas existentes. Se o preflight
encontrar uma carta com a mesma graduadora e o mesmo certificado, pare e informe
o `id` existente. Só faça uma atualização após um pedido explícito do usuário.

## Fluxo

1. Reúna os campos obrigatórios do schema. Preserve exatamente números de carta
   e certificado, inclusive zeros, barras, hífens e letras.
2. Inspecione as fotos quando elas forem fornecidas. Frente e verso são
   obrigatórios para uma inclusão normal; aceite ausência somente se o usuário
   pedir explicitamente para cadastrar incompleto.
3. Reaproveite a grafia de raridade, tipo, idioma e graduadora que já aparece em
   `cards.json`, para o acervo não acumular variações do mesmo valor.
4. Crie um JSON temporário fora do repositório seguindo
   `references/card-schema.md`. Use `links: {}` quando não houver links e omita
   `id`, `added_date` e `created_at` para o utilitário preenchê-los.
5. Execute o preflight, que só lê:

   ```bash
   python3 .agents/skills/adicionar-carta/scripts/card_admin.py \
     preflight --input /tmp/carta.json
   ```

   O preflight valida o payload, confere se a graduadora já existe no acervo e
   procura duplicata por `grading_company + certificate_number`.
6. Mostre ao usuário um resumo conciso antes da gravação somente quando houver
   alguma escolha ou inferência material pendente. Se o pedido já contiver dados
   inequívocos e autorização para incluir, prossiga.
7. Cadastre usando URLs de imagem já existentes no payload ou arquivos locais:

   ```bash
   uv run --with cloudinary \
     python .agents/skills/adicionar-carta/scripts/card_admin.py \
     create --input /tmp/carta.json \
     --front-image /caminho/frente.jpg \
     --back-image /caminho/verso.jpg
   ```

   Omita `--front-image` ou `--back-image` quando o respectivo URL já estiver no
   JSON; sem arquivos locais, `python3` puro basta. O utilitário envia arquivos
   locais ao Cloudinary (pasta `laudo_cards/<graduadora>`) antes de gravar. Use
   `--allow-missing-images` somente quando o usuário tiver pedido explicitamente
   um cadastro incompleto, e `--allow-new-grader` somente para uma graduadora
   que ainda não tem nenhuma carta no acervo.
8. Verifique o resultado retornado pelo utilitário e o diff de
   `site/data/cards.json`. Informe o `id`, o nome da carta e o endereço
   `laudo.html?id=<id>`. Não exponha credenciais do Cloudinary nem outros
   segredos.
9. A carta só aparece no site depois do push para `main`, que dispara o deploy
   do GitHub Pages. Uma graduadora só é exibida se estiver em `ACTIVE_GRADERS`
   (`site/js/common.js`).

## Regras de integridade

- Considere `grading_company + certificate_number` a chave natural de uma
  carta graduada. O `id` é único e vira parte da URL do laudo.
- `added_date` deve ser a data de inclusão real em `YYYY-MM-DD`; quando omitida,
  o utilitário usa a data atual.
- Notas devem refletir o rótulo. Não calcule subgrades ausentes nem force a nota
  final a ser média dos componentes.
- Use `card_history` para proveniência/histórico exibido no laudo e
  `grader_notes_markdown` para observações técnicas. `history_markdown` é legado
  e fica `null` em novos cadastros.
- Preencha `tcgplayer` somente com o produto conferido no TCGplayer; use `null`
  quando não houver anúncio para aquela versão da carta.
- Não marque `available_for_trade` como verdadeiro sem instrução explícita.
- Não salve arquivos temporários, imagens fornecidas ou o `.env` no Git.
- Se upload ou gravação falhar, não anuncie sucesso. O utilitário tenta remover
  os uploads feitos durante a operação quando o arquivo não é gravado.

## Diagnóstico

Para listar as graduadoras do acervo e quantas cartas cada uma tem:

```bash
python3 .agents/skills/adicionar-carta/scripts/card_admin.py list-graders
```

O upload precisa das variáveis `CLOUDINARY_*` no `.env` da raiz do repositório
(veja `.env.example`). Se a rede do ambiente estiver bloqueada, solicite
autorização para o acesso; não contorne a restrição nem passe credenciais pela
linha de comando.
