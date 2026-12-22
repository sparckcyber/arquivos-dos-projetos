# LS Studio 3D — Ambiente de testes

Este ambiente é isolado da versão principal e serve para validar alterações antes de qualquer publicação.

- Projeto Vercel: `ls-studio-3d-workbench`
- Branch: `test/ls-studio-3d-workbench`
- Aplicação: `index.html`
- Arquivo de origem: `LS_STUDIO_3D_v21_painel_colaboracao_limpo (1).html`

## Como testar

1. Abra a URL de preview do Vercel.
2. Teste em computador e celular, especialmente em orientação paisagem.
3. Abra e feche o painel de colaboração.
4. Abra e feche o espaço de trabalho do dispositivo.
5. Com um desses painéis aberto, abra outra ferramenta que use `closePanels()`; confirme que os painéis anteriores fecham e que os botões deixam de ficar destacados.
6. Repita a sequência em ordens diferentes e recarregue a página.
7. Verifique o console do navegador e anote qualquer erro.

## Correção aplicada nesta rodada

A função `closePanels()` agora também remove a classe `.open` dos painéis `.v14-panel` e remove o estado visual `.on` dos botões de colaboração e espaço de trabalho.

## Regra de segurança

Não publicar esta branch no domínio principal. Só promover alterações depois dos testes e de uma aprovação explícita.
