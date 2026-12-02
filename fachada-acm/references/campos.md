# Campos do dados.json

Todas as medidas vão em **metros**. O script também aceita `"450 cm"`, `"35mm"` e vírgula decimal (`"1,20"`), e converte sozinho. Campos marcados como **obrigatório** geram erro se faltarem; os outros recebem o padrão.

Origem das posições: o **canto inferior esquerdo da fachada**, com `x` para a direita e `y` para cima.

## Raiz

| Campo | Tipo | Padrão | Observação |
|---|---|---|---|
| `projeto` | texto (até 80) | "Fachada em ACM" | Título e nome do arquivo (`fachada-<projeto>.html`). |
| `cliente` | texto | "" | Dono da loja. Vai para o carimbo. |
| `empresa` | texto | "" | Quem apresenta (a comunicação visual). Vai para o cabeçalho e o carimbo. |
| `data` | texto | hoje (dd/mm/aaaa) | |
| `corDestaque` | hex | `#FF6B35` | Cor dos botões e das cotas no 3D. Pode ser a cor da empresa que apresenta. |
| `observacoes` | lista de textos | [] | Aparecem na ficha técnica e no carimbo do 2D. |

## fachada (obrigatório)

| Campo | Tipo | Padrão | Observação |
|---|---|---|---|
| `largura` | número | **obrigatório** | De 0,30 a 60 m. |
| `altura` | número | **obrigatório** | De 0,20 a 20 m. |
| `profundidade` | número | 0,15 | Avanço da caixa de ACM em relação à parede. |
| `alturaDoChao` | número | 2,80 | Do piso da calçada até a base da fachada. |
| `cor` | cor | Branco brilho `#F4F4F2` | Veja "Cor" abaixo. |

## Cor

Pode ser escrita de três jeitos:

- `"#0B4EA2"` (só o hexadecimal);
- `"azul"` (um nome da lista abaixo);
- `{ "nome": "Azul Royal", "hex": "#0B4EA2", "acabamento": "brilho" }`.

`acabamento`: `fosco`, `brilho` (padrão), `metalico`, `espelhado` ou `madeira`. No 3D, metálico e espelhado refletem o ambiente, e madeira ganha veios.

Nomes aceitos sem hex: branco, preto, grafite, cinza, prata, vermelho, azul, azul marinho, amarelo, laranja, verde, dourado, bronze, marrom, rosa, roxo, champagne, cobre, bege e vinho.

## paginacao

| Campo | Tipo | Padrão | Observação |
|---|---|---|---|
| `sentido` | `auto`, `vertical` ou `horizontal` | `auto` | `vertical`: módulos em pé, emendas verticais. `horizontal`: chapas deitadas. `auto` evita emenda horizontal (que corta o letreiro e acumula água) e, depois disso, escolhe o arranjo com menos módulos. |
| `junta` | número | 0,01 | Junta (frisos) entre módulos. |
| `colunas` / `linhas` | inteiros | automático | Só se a pessoa pedir um arranjo exato. Informe **os dois juntos**. |

## chapa

| Campo | Tipo | Padrão |
|---|---|---|
| `largura` | número | 1,22 |
| `comprimento` | número | 5,00 |
| `dobra` | número | 0,03 (aba dobrada de cada lado do módulo) |

O módulo útil é a chapa menos duas dobras. Exemplo: 1,22 − 2 × 0,03 = 1,16 m.

## faixas (lista, opcional)

Retângulos de outra cor sobre a fachada (frisos, barras, painéis de madeira).

| Campo | Tipo | Padrão | Observação |
|---|---|---|---|
| `nome` | texto | "Faixa 1" | |
| `cor` | cor | `#888888` | |
| `x`, `y` | número | 0, 0 | Canto **inferior esquerdo** da faixa. |
| `largura` | número | largura da fachada | |
| `altura` | número | **obrigatório** | |

Faixa que passa da borda da fachada gera erro.

## letreiros (lista, opcional)

Também aceita `letreiro` (no singular). Cada item:

| Campo | Tipo | Padrão | Observação |
|---|---|---|---|
| `texto` | texto (até 60) | **obrigatório** | Use maiúsculas se a marca for em maiúsculas. Para duas linhas, crie dois letreiros. |
| `altura` | número | **obrigatório** | Altura da letra **maiúscula**, que é a medida de produção. |
| `x` | número ou `"centro"` | `"centro"` | **Centro** do texto. |
| `y` | número | metade da fachada | **Centro** do texto. |
| `cor` | hex | contraste com a fachada | Cor da face da letra. |
| `tipo` | `letra-caixa` ou `adesivo` | `letra-caixa` | Adesivo fica rente, sem volume. |
| `espessura` | número | 0,05 | Profundidade da letra caixa. |
| `luz` | `nenhuma`, `frontal` ou `halo` | `nenhuma` | Frontal: a face acende. Halo: luz atrás da letra, contorno brilhando na fachada. Visível no modo Noite. |
| `fonte` | nome do Google Fonts | Montserrat | Só letras, números e espaço (ex.: "Playfair Display", "Bebas Neue", "Oswald"). |
| `peso` | 100 a 900 | 800 | Se a fonte não tiver esse peso, o navegador usa o mais próximo. |
| `corLateral` | hex | cor da face escurecida | Lateral da letra caixa. |

O script avisa quando o texto deve passar da largura da fachada e sugere uma altura de letra que cabe. A página mede a largura exata.

## logo (opcional)

| Campo | Tipo | Padrão | Observação |
|---|---|---|---|
| `imagem` | caminho do arquivo | **obrigatório** | PNG (de preferência com fundo transparente), JPG, WEBP, GIF ou SVG. Caminho relativo ao dados.json ou absoluto (ex.: `/mnt/user-data/uploads/logo.png`). Link da internet não é aceito. |
| `largura` | número | **obrigatório** | A altura segue a proporção da imagem. |
| `x`, `y` | número ou `"centro"` | centro da fachada | **Centro** do logo. |

A imagem vai embutida no HTML. Acima de 1,5 MB, o script avisa para reduzir.

## loja (opcional)

| Campo | Tipo | Padrão |
|---|---|---|
| `tipo` | `vitrine`, `porta-enrolar` ou `parede` | `vitrine` |
| `parede` | hex | `#D8D2C8` (cor da parede do prédio) |

## refletores (opcional)

| Campo | Tipo | Padrão |
|---|---|---|
| `quantidade` | inteiro de 0 a 40 | 0 |
| `temperatura` | `quente` ou `fria` | `quente` |

Ficam distribuídos no topo e iluminam a fachada de cima para baixo no modo Noite.

## Exemplo completo

Veja `exemplos/padaria.json`.
