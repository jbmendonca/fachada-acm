---
name: fachada-acm
description: Cria esboço 2D com cotas e apresentação 3D interativa de fachada em ACM, com letreiro, nas medidas reais, e estima as chapas. Use para fachada, ACM, letreiro, testeira ou projeto 3D de loja.
---

# Fachada em ACM

Esta skill gera **um arquivo HTML** com três abas, pronto para mostrar ao cliente final:

- **3D**: fachada nas medidas reais, com parede, calçada e uma pessoa de 1,70 m para dar escala. Gira com o dedo ou o mouse e tem modo dia e noite, cotas, vistas prontas e o botão "Baixar imagem".
- **Esboço 2D**: vista frontal e lateral com cotas (largura, módulos, alturas, letras, faixas) e carimbo.
- **Ficha técnica**: medidas, cores, paginação dos módulos, letreiro e estimativa de chapas por cor.

Você **não escreve código de desenho**. Você preenche um arquivo `dados.json` e roda o script `scripts/montar.py`, que fica na mesma pasta deste SKILL.md. O modelo visual é fixo e já foi testado; nunca edite `assets/template.html` nem o HTML gerado.

## Passo a passo

### 1. Coletar os dados

O único dado obrigatório é **largura e altura da fachada**. Se a pessoa já passou o suficiente, gere direto. Se faltar algo importante, pergunte **tudo numa única mensagem**, curta, com no máximo estes itens:

1. Largura e altura da fachada (a "caixa" de ACM), em metros.
2. Texto do letreiro e, se souber, a altura das letras.
3. Cor do ACM e acabamento (fosco, brilho, metálico, espelhado ou madeira).
4. O que fica embaixo (vitrine, porta de enrolar ou parede) e a altura do chão até a fachada.
5. Se tem logo (pode anexar a imagem), faixas de outra cor ou refletores.

O que não for informado recebe o padrão da tabela abaixo. **Sempre diga, na resposta, quais padrões você assumiu.**

Foto, croqui ou print com medidas: leia as medidas da imagem. Se uma medida estiver ilegível ou ambígua (por exemplo "600" sem unidade), pergunte em vez de chutar.

### 2. Escrever o dados.json

Crie o arquivo numa pasta de trabalho (por exemplo `/tmp/fachada/dados.json`). Todas as medidas vão **em metros** (`1.20`, não `120`). A lista completa de campos está em `references/campos.md`. Exemplo mínimo:

```json
{
  "projeto": "Fachada Ótica Visão",
  "cliente": "Ótica Visão",
  "empresa": "Nome da empresa que apresenta",
  "fachada": { "largura": 6.0, "altura": 1.0, "cor": { "nome": "Azul", "hex": "#0B4EA2", "acabamento": "brilho" } },
  "letreiros": [ { "texto": "ÓTICA VISÃO", "altura": 0.35, "cor": "#FFFFFF" } ]
}
```

Regras de posição: `x` e `y` contam a partir do **canto inferior esquerdo da fachada**. No letreiro e no logo, `x` e `y` marcam o **centro** (use `"x": "centro"` para centralizar). Nas faixas, `x` e `y` marcam o canto inferior esquerdo da faixa.

Logo anexado pelo usuário: ele fica em `/mnt/user-data/uploads/`. Use esse caminho em `logo.imagem` e informe a largura em metros.

### 3. Rodar o script

```bash
python3 <pasta desta skill>/scripts/montar.py /tmp/fachada/dados.json
```

- Com erro (código de saída 1), o script lista **todos** os problemas em português. Corrija o JSON e rode de novo.
- Com sucesso, ele salva `fachada-<nome>.html` em `/mnt/user-data/outputs/` (ou na pasta indicada em `--saida`) e imprime um resumo: medidas, paginação, chapas e avisos.
- Linhas `AVISO:` pedem atenção. Exemplo: o letreiro pode passar da fachada. Nesse caso, ajuste a altura da letra para o valor sugerido e rode de novo, a menos que a pessoa tenha pedido aquela medida exata. Aí entregue e explique o aviso.

### 4. Entregar

Entregue o arquivo HTML gerado (apresente o arquivo ao usuário, se houver ferramenta para isso) e responda com um resumo curto:

- medidas da fachada e do letreiro;
- paginação (quantos módulos e de que tamanho);
- chapas estimadas por cor;
- padrões que você assumiu e avisos do script;
- uma linha de uso: "Baixe o arquivo e abra no Chrome (computador ou celular). Use Noite, Medidas e Baixar imagem para gerar as fotos que vão para o cliente."

Prévia dentro do chat (opcional, só se a pessoa pedir para ver ali mesmo e **não houver logo**): rode de novo com `--cdn`. Isso gera `fachada-<nome>-previa.html`, uma versão leve que carrega a biblioteca 3D da internet. Publique esse conteúdo como artifact HTML **exatamente como está**, sem alterar nada. O arquivo completo (sem `--cdn`) continua sendo a entrega principal, porque funciona sem internet.

### 5. Ajustes

Pedidos como "letra maior", "troca o azul", "coloca uma faixa", "tira os refletores": edite o `dados.json` e rode o script de novo. Mantenha o mesmo `projeto` para o arquivo ser substituído. Ao entregar, diga só o que mudou.

## Padrões

| Campo | Padrão |
|---|---|
| Profundidade da caixa | 0,15 m |
| Altura do chão até a fachada | 2,80 m |
| Cor da fachada | Branco brilho (#F4F4F2) |
| Embaixo da fachada | vitrine |
| Chapa | 1,22 x 5,00 m, dobra 3 cm |
| Junta entre módulos | 1 cm |
| Paginação | automática (evita emenda horizontal, depois usa menos módulos) |
| Letreiro | letra caixa de 5 cm de espessura, Montserrat 800, centralizado, cor de contraste |
| Refletores | nenhum |

Para sugerir a altura da letra quando a pessoa não souber, use de 30% a 45% da altura da fachada, e veja a legibilidade em `references/acm.md`.

## Limites (diga com franqueza se pedirem)

- É um **esboço para aprovação**, não um render fotorrealista nem uma montagem sobre a foto da loja.
- A estimativa de chapas é aproximada e não inclui o letreiro, a estrutura nem a perda de corte. O plano de corte do fornecedor manda.
- Fontes vêm do Google Fonts. Sem internet, a página usa Arial Black no lugar.
- Medidas devem ser conferidas no local antes de produzir.

## Estilo das respostas

- Português do Brasil, direto, sem emoji.
- Não invente medidas que a pessoa não deu além dos padrões acima, e diga sempre quais padrões usou.
- Conhecimento técnico de ACM (chapas, acabamentos, letra caixa, iluminação, cores comuns): `references/acm.md`.

---
Skill criada pela TKR Tecnologia & Serviços (@tkr.tecnologia).
