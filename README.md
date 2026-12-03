# fachada-acm

Skill para o Claude que transforma um pedido em texto em um **esboço 2D com cotas**, uma **apresentação 3D interativa** e uma **ficha técnica com estimativa de chapas** de fachadas em ACM, nas medidas reais.

Criado por **TKR Tecnologia & Serviços** · Instagram [@tkr.tecnologia](https://instagram.com/tkr.tecnologia)

![Apresentação 3D à noite](docs/img/3d-noite.jpg)

| Esboço 2D | Vista da calçada |
|---|---|
| ![Esboço 2D](docs/img/esboco-2d.jpg) | ![Vista da calçada](docs/img/3d-calcada.jpg) |

## O que gera

O resultado é um único arquivo HTML, que funciona sem internet e abre no Chrome do computador ou do celular. Ele tem três abas:

- **3D**: fachada com parede, calçada e uma pessoa para escala. Tem vistas prontas, modo dia e noite (letreiro aceso, halo e refletores), cotas e o botão "Baixar imagem".
- **Esboço 2D**: vista frontal e lateral com cotas de largura, módulos, alturas, letras e faixas, além do carimbo.
- **Ficha técnica**: medidas, cores e acabamentos, paginação dos módulos, letreiro e chapas estimadas por cor.

O Claude não desenha a fachada do zero. Ele preenche um `dados.json`, e o script `montar.py` valida os dados, calcula a paginação e as chapas e monta o HTML a partir de um modelo fixo. Por isso o resultado é sempre consistente.

## Guia do usuário

- [docs/guia-do-usuario.pdf](docs/guia-do-usuario.pdf): para enviar ao cliente.
- [docs/guia-do-usuario.html](docs/guia-do-usuario.html): a mesma versão, para abrir no navegador.

O guia cobre a instalação, o prompt pronto, a leitura do resultado, os ajustes, o envio ao cliente final e a solução de problemas.

## Instalação

### No claude.ai (site ou app)

1. Em **Configurações > Capacidades**, ative **Execução de código e criação de arquivos**.
2. Em **Personalizar > Skills** (ou **Configurações > Capacidades > Skills**), envie o `fachada-acm.zip`.

O ZIP está nas [Releases](../../releases). Para gerar o seu a partir do código:

```bash
python3 -c "import zipfile,os;z=zipfile.ZipFile('fachada-acm.zip','w',zipfile.ZIP_DEFLATED);[z.write(os.path.join(r,f)) for r,_,fs in os.walk('fachada-acm') if '__pycache__' not in r for f in fs];z.close()"
```

### No Claude Code

```bash
cp -r fachada-acm ~/.claude/skills/
```

## Estrutura

```
fachada-acm/                 a skill (é o conteúdo do ZIP)
  SKILL.md                   instruções para o Claude
  scripts/montar.py          valida o JSON, pagina, estima chapas e gera o HTML
  assets/template.html       modelo visual (3D, 2D e ficha)
  assets/three.min.js        Three.js r128, embutido no HTML final
  references/campos.md       todos os campos do dados.json
  references/acm.md          referência técnica de ACM e letreiros
  exemplos/padaria.json      exemplo completo (fictício)
docs/                        guia do usuário (HTML e PDF) e imagens
```

## Uso direto do script

```bash
python3 fachada-acm/scripts/montar.py fachada-acm/exemplos/padaria.json --saida /tmp
```

- Sem `--saida`, o arquivo vai para `/mnt/user-data/outputs` (no ambiente do claude.ai) ou para a pasta atual.
- `--cdn` gera uma versão leve, que carrega o Three.js da internet, para prévia em artifact.
- Códigos de saída: `0` ok, `1` erros nos dados (lista todos de uma vez, em português), `2` arquivo ou JSON inválido.

Requer só Python 3 (testado no 3.12), sem dependências.

## Limites

- É um esboço para aprovação, não um render fotorrealista.
- A estimativa de chapas não inclui o letreiro, a estrutura nem a perda de corte.
- As fontes vêm do Google Fonts. Sem internet, a página usa uma fonte reserva.

## Créditos

- Criado por **TKR Tecnologia & Serviços**.
- [Three.js](https://threejs.org) r128, licença MIT, Copyright 2010-2021 Three.js Authors.
- Fonte Montserrat, SIL Open Font License 1.1, usada no guia (licença em [docs/img/OFL-Montserrat.txt](docs/img/OFL-Montserrat.txt)).
