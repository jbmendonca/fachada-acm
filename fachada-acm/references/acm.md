# Referência técnica: ACM em fachadas

Use para orientar escolhas e responder dúvidas. Os valores são os usuais do mercado brasileiro; quando a pessoa informar os do fornecedor dela, use os dela.

## Chapa

- **ACM** (Aluminium Composite Material): duas lâminas de alumínio com miolo de polietileno ou mineral (antichama).
- Formatos comuns: **1,22 x 5,00 m** (o mais usado), 1,50 x 5,00 m e 1,22 x 6,00 m. Algumas marcas têm outros comprimentos sob encomenda.
- Espessura: 3 mm (fachada de loja, comunicação visual) e 4 mm (revestimento de prédio, vãos maiores). Lâmina de 0,21 a 0,50 mm.
- **Dobra**: o módulo é fresado e dobrado em bandeja. Uma aba de 2 a 4 cm em cada lado. Módulo útil = chapa − 2 × dobra.
- **Junta**: frisos de 0,5 a 2 cm entre módulos, ou junta seca. Emenda horizontal acumula água e corta o letreiro, por isso a paginação vertical é preferida.
- Estrutura: metalon (30x30 ou 40x40) fixado na parede, com os módulos rebitados ou encaixados.

## Acabamentos

| Acabamento | No campo `acabamento` | Uso |
|---|---|---|
| Sólido fosco | `fosco` | Cores institucionais, visual sóbrio. |
| Sólido brilho | `brilho` | O mais comum. Cores vivas. |
| Metálico | `metalico` | Prata, grafite, champagne, bronze. |
| Espelhado | `espelhado` | Dourado, prata e cobre espelhados. Detalhes e frisos. |
| Madeirado | `madeira` | Painéis, ripados, cafés e lojas de moda. |

## Cores comuns (hex aproximado)

Branco `#F4F4F2` · Preto `#151515` · Grafite `#3B3E42` · Prata `#B9BCBF` · Vermelho `#C8102E` · Azul royal `#0B4EA2` · Azul marinho `#1B2A4A` · Amarelo `#F2C200` · Laranja `#F26B1D` · Verde `#1E8B3A` · Dourado `#C9A54A` · Champagne `#CDBB9A` · Bronze `#8C6A43` · Cobre `#B06A3B` · Vinho `#6D1A2A`.

A cor exata depende da marca do ACM. Se a pessoa tiver a cor da marca da loja (hex, Pantone, foto do logo), use essa.

## Letreiro

- **Letra caixa**: letra em volume, de ACM, PVC, acrílico ou aço. Profundidade de 3 a 10 cm (5 cm é o mais comum).
- **Iluminação**:
  - **frontal**: face em acrílico leitoso com LED dentro. A letra inteira acende.
  - **halo** (backlight): LED atrás da letra, que fica afastada da fachada. Contorno de luz, visual elegante.
  - **refletores**: projetores de LED no topo, apontados para a fachada.
- **Adesivo**: vinil recortado aplicado direto no ACM. É mais barato e não tem volume.
- **Legibilidade**, regra prática de bolso:

| Altura da letra | Leitura confortável até |
|---|---|
| 10 cm | uns 10 m |
| 20 cm | uns 20 m |
| 30 cm | uns 30 a 40 m |
| 50 cm | uns 60 m |

  Para quem passa de carro, considere letras de 30 cm ou mais.
- **Proporção**: a letra principal costuma ocupar de 30% a 45% da altura da fachada. Deixe pelo menos meia altura de letra de margem nas laterais.
- **Fontes que funcionam bem em fachada**: Montserrat, Bebas Neue, Oswald, Poppins e Archivo Black (impacto), e Playfair Display ou Cinzel (elegante, moda, joalheria). Evite fontes muito finas em letra caixa pequena.

## Alturas típicas

- Base da fachada: de 2,60 a 3,20 m do chão em loja de rua. Confira a altura da porta de enrolar ou da vitrine.
- Fachada de loja térrea: de 0,80 a 1,50 m de altura. Fachadas maiores cobrem o prédio inteiro.
- Refletores: um a cada 1,5 a 2 m de largura.

## Estimativa de chapas (como o script calcula)

Ele monta as peças de cada cor e as encaixa nas chapas, em faixas ao longo do comprimento:

- frente: os módulos, já com a dobra;
- retornos: topo, base e laterais, com a profundidade da caixa mais as dobras;
- faixas, cada uma na sua cor.

O resultado é um número de chapas por cor e o aproveitamento. **Não entram** o letreiro, a perda de corte real nem a reserva. O plano de corte do fornecedor é que vale.
