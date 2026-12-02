#!/usr/bin/env python3
"""Monta a apresentação de uma fachada em ACM (3D, esboço 2D com cotas e ficha técnica).

Uso:
    python3 scripts/montar.py dados.json [--saida PASTA_OU_ARQUIVO.html] [--cdn]

--cdn  gera uma versão leve, que carrega o three.js da internet (para prévia em artifact).
Sem --cdn o three.js vai embutido e o arquivo abre sem internet.
Parte da skill fachada-acm, criada pela TKR Tecnologia & Serviços.
"""
import argparse
import base64
import datetime
import json
import math
import os
import re
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(AQUI, '..', 'assets'))
TAG_CDN = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
MARCA = '/*__DADOS__*/null'
SAIDA_CLAUDE = '/mnt/user-data/outputs'
ACABAMENTOS = ('fosco', 'brilho', 'metalico', 'espelhado', 'madeira')
CORES = {
    'branco': '#F4F4F2', 'preto': '#151515', 'grafite': '#3B3E42', 'cinza': '#8A8D91',
    'prata': '#B9BCBF', 'vermelho': '#C8102E', 'azul': '#0B4EA2', 'azul marinho': '#1B2A4A',
    'amarelo': '#F2C200', 'laranja': '#F26B1D', 'verde': '#1E8B3A', 'dourado': '#C9A54A',
    'bronze': '#8C6A43', 'marrom': '#5B3A29', 'rosa': '#E64A8B', 'roxo': '#5E2B7E',
    'champagne': '#CDBB9A', 'cobre': '#B06A3B', 'bege': '#D9C7A7', 'vinho': '#6D1A2A',
}
TIPOS_IMG = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.svg': 'image/svg+xml'}
TOL = 0.005


def sem_acento(s):
    s = unicodedata.normalize('NFKD', str(s))
    return ''.join(c for c in s if not unicodedata.combining(c))


def chave(s):
    return re.sub(r'[\s_-]+', ' ', sem_acento(s).strip().lower())


def fmt(v):
    return f'{round(v * 100)} cm' if abs(v) < 1 else f'{v:.2f} m'.replace('.', ',')


class Dados:
    """Valida o JSON e junta todos os erros numa lista, para corrigir tudo de uma vez."""

    def __init__(self, base):
        self.base = base
        self.erros = []
        self.avisos = []

    def num(self, v, campo, padrao=None, mn=None, mx=None, obrig=False):
        if v is None or v == '':
            if obrig:
                self.erros.append(f'{campo}: obrigatório (número em metros, ex.: 6.0).')
            return padrao
        if isinstance(v, bool):
            self.erros.append(f'{campo}: deveria ser um número, veio {v!r}.')
            return padrao
        if isinstance(v, str):
            m = re.fullmatch(r'\s*(-?\d+(?:[.,]\d+)?)\s*(mm|cm|m)?\s*', v.lower())
            if not m:
                self.erros.append(f'{campo}: "{v}" não é uma medida. Use metros, ex.: 1.20.')
                return padrao
            v = float(m.group(1).replace(',', '.')) / {'mm': 1000, 'cm': 100}.get(m.group(2), 1)
        if not isinstance(v, (int, float)) or math.isnan(v):
            self.erros.append(f'{campo}: deveria ser um número, veio {v!r}.')
            return padrao
        v = float(v)
        if (mn is not None and v < mn) or (mx is not None and v > mx):
            dica = ' Parece estar em centímetros; use metros.' if mx and mx < v <= mx * 100 else ''
            self.erros.append(f'{campo}: {v:g} fora do intervalo aceito ({mn:g} a {mx:g} m).{dica}')
            return padrao
        return v

    def inteiro(self, v, campo, padrao, mn, mx):
        if v is None:
            return padrao
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v != int(v) or not mn <= v <= mx:
            self.erros.append(f'{campo}: use um número inteiro de {mn} a {mx}.')
            return padrao
        return int(v)

    def texto(self, v, campo, padrao='', maximo=140):
        if v is None:
            return padrao
        if not isinstance(v, (str, int, float)) or isinstance(v, bool):
            self.erros.append(f'{campo}: deveria ser um texto.')
            return padrao
        v = str(v).strip()
        if len(v) > maximo:
            self.erros.append(f'{campo}: texto longo demais (máximo {maximo} caracteres).')
            return v[:maximo]
        return v

    def escolha(self, v, campo, opcoes, padrao):
        if v is None or v == '':
            return padrao
        k = chave(v).replace(' ', '-')
        if k not in opcoes:
            self.erros.append(f'{campo}: "{v}" não é aceito. Opções: {", ".join(opcoes)}.')
            return padrao
        return k

    def hexa(self, v, campo, padrao=None):
        if v is None or v == '':
            return padrao
        if isinstance(v, str):
            s = v.strip().lstrip('#')
            if re.fullmatch(r'[0-9a-fA-F]{6}', s):
                return '#' + s.upper()
            if re.fullmatch(r'[0-9a-fA-F]{3}', s):
                return '#' + ''.join(c * 2 for c in s).upper()
            if chave(v) in CORES:
                return CORES[chave(v)]
        self.erros.append(f'{campo}: cor inválida ({v!r}). Use hexadecimal, ex.: "#C8102E".')
        return padrao

    def cor(self, v, campo, padrao):
        """Aceita "#hex", um nome comum ("vermelho") ou {"nome","hex","acabamento"}."""
        if v is None:
            v = padrao
        if isinstance(v, str):
            v = {'hex': v}
        if not isinstance(v, dict):
            self.erros.append(f'{campo}: use {{"nome": "...", "hex": "#RRGGBB", "acabamento": "brilho"}}.')
            v = padrao
        nome = self.texto(v.get('nome'), campo + '.nome', '', 40)
        bruto = v.get('hex')
        if not bruto and chave(nome) in CORES:
            bruto = CORES[chave(nome)]
        if not bruto:
            self.erros.append(f'{campo}: falta o "hex" da cor.')
            bruto = '#888888'
        hx = self.hexa(bruto, campo + '.hex', '#888888')
        if not nome:
            nome = bruto.strip().capitalize() if chave(bruto) in CORES else hx
        acab = self.escolha(v.get('acabamento'), campo + '.acabamento', ACABAMENTOS, 'brilho')
        return {'nome': nome, 'hex': hx, 'acabamento': acab}

    def imagem(self, caminho, campo):
        if not isinstance(caminho, str) or not caminho.strip():
            self.erros.append(f'{campo}: informe o caminho do arquivo do logo.')
            return None
        caminho = caminho.strip()
        if caminho.startswith('data:image/'):
            return caminho
        if re.match(r'https?://', caminho):
            self.erros.append(f'{campo}: baixe o logo e use o caminho do arquivo; link da internet não é aceito.')
            return None
        p = caminho if os.path.isabs(caminho) else os.path.join(self.base, caminho)
        if not os.path.isfile(p):
            self.erros.append(f'{campo}: arquivo não encontrado: {caminho}')
            return None
        ext = os.path.splitext(p)[1].lower()
        if ext not in TIPOS_IMG:
            self.erros.append(f'{campo}: formato {ext or "desconhecido"} não aceito. Use PNG, JPG, WEBP ou SVG.')
            return None
        with open(p, 'rb') as f:
            dado = f.read()
        if len(dado) > 1.5 * 1024 * 1024:
            self.avisos.append(f'O logo tem {len(dado) / 1048576:.1f} MB e deixa o arquivo pesado. Prefira um PNG menor que 1 MB.')
        return f'data:{TIPOS_IMG[ext]};base64,' + base64.b64encode(dado).decode('ascii')


def luminancia(hx):
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def largura_estimada(texto, altura, peso):
    """Largura aproximada do texto (calibrada com Montserrat). A página mede a largura exata."""
    w = 1 + (peso - 700) * 0.0008
    k = sum(0.4 if c.isspace() else w * (0.55 if c in 'IJL1il!|.,:;\'' else 1.35 if c in 'MW' else 1.15 if c in 'OQGCD'
                                         else 1.0 if c.isupper() or c.isdigit() else 0.8) for c in sem_acento(texto))
    return k * altura


def escurecer(hx, f=0.55):
    return '#' + ''.join(f'{int(int(hx[i:i + 2], 16) * f):02X}' for i in (1, 3, 5))


def validar(d, base):
    V = Dados(base)
    if not isinstance(d, dict):
        V.erros.append('O arquivo precisa ser um objeto JSON: { "fachada": { ... } }.')
        return None, V
    F = d.get('fachada')
    if not isinstance(F, dict):
        V.erros.append('Falta o bloco "fachada" com "largura" e "altura" em metros.')
        return None, V
    W = V.num(F.get('largura'), 'fachada.largura', None, 0.3, 60, True)
    H = V.num(F.get('altura'), 'fachada.altura', None, 0.2, 20, True)
    ok = W is not None and H is not None
    W, H = W or 60, H or 20  # provisório, só para seguir validando o resto
    fach = {
        'largura': W, 'altura': H,
        'profundidade': V.num(F.get('profundidade'), 'fachada.profundidade', 0.15, 0, 1),
        'alturaDoChao': V.num(F.get('alturaDoChao'), 'fachada.alturaDoChao', 2.8, 0, 30),
        'cor': V.cor(F.get('cor'), 'fachada.cor', {'nome': 'Branco', 'hex': '#F4F4F2', 'acabamento': 'brilho'}),
    }
    ch = d.get('chapa') or {}
    chapa = {
        'largura': V.num(ch.get('largura'), 'chapa.largura', 1.22, 0.5, 2.5),
        'comprimento': V.num(ch.get('comprimento'), 'chapa.comprimento', 5.0, 1, 8),
        'dobra': V.num(ch.get('dobra'), 'chapa.dobra', 0.03, 0, 0.15),
    }
    if chapa['largura'] > chapa['comprimento']:
        chapa['largura'], chapa['comprimento'] = chapa['comprimento'], chapa['largura']
    pg = d.get('paginacao') or {}
    pag = {
        'sentido': V.escolha(pg.get('sentido'), 'paginacao.sentido', ('auto', 'horizontal', 'vertical'), 'auto'),
        'junta': V.num(pg.get('junta'), 'paginacao.junta', 0.01, 0, 0.05),
        'colunas': V.inteiro(pg.get('colunas'), 'paginacao.colunas', None, 1, 80),
        'linhas': V.inteiro(pg.get('linhas'), 'paginacao.linhas', None, 1, 40),
    }

    faixas = []
    lista = d.get('faixas') or []
    for i, f in enumerate(lista if isinstance(lista, list) else [lista]):
        c = f'faixas[{i}]'
        if not isinstance(f, dict):
            V.erros.append(f'{c}: cada faixa é um objeto com largura, altura, x, y e cor.')
            continue
        fx = {'nome': V.texto(f.get('nome'), c + '.nome', f'Faixa {i + 1}', 40),
              'cor': V.cor(f.get('cor'), c + '.cor', '#888888'),
              'largura': V.num(f.get('largura'), c + '.largura', W, 0.01, 60),
              'altura': V.num(f.get('altura'), c + '.altura', None, 0.01, 20, True),
              'x': V.num(f.get('x'), c + '.x', 0, 0, 60),
              'y': V.num(f.get('y'), c + '.y', 0, 0, 20)}
        if fx['altura'] is None:
            continue
        if fx['x'] + fx['largura'] > W + TOL or fx['y'] + fx['altura'] > H + TOL:
            V.erros.append(f'{c} ("{fx["nome"]}"): passa da fachada. x + largura deve ser no máximo {fmt(W)} '
                           f'e y + altura no máximo {fmt(H)} (x e y contam do canto inferior esquerdo).')
        faixas.append(fx)

    letreiros = []
    lista = d.get('letreiros', d.get('letreiro')) or []
    for i, l in enumerate(lista if isinstance(lista, list) else [lista]):
        c = f'letreiros[{i}]'
        if not isinstance(l, dict):
            V.erros.append(f'{c}: cada letreiro é um objeto com texto e altura.')
            continue
        txt = V.texto(l.get('texto'), c + '.texto', '', 60)
        alt = V.num(l.get('altura'), c + '.altura', None, 0.03, 5, True)
        if not txt:
            V.erros.append(f'{c}: falta o "texto".')
        if not txt or alt is None:
            continue
        if alt > H + TOL:
            V.erros.append(f'{c}: letra de {fmt(alt)} é maior que a fachada ({fmt(H)}).')
        x = l.get('x')
        x = W / 2 if x is None or (isinstance(x, str) and chave(x) in ('centro', 'center', 'meio')) \
            else V.num(x, c + '.x', W / 2, 0, W + TOL)
        y = V.num(l.get('y'), c + '.y', H / 2, 0, H + TOL)
        fonte = V.texto(l.get('fonte'), c + '.fonte', 'Montserrat', 40)
        if not re.fullmatch(r'[A-Za-z0-9 ]{2,40}', fonte):
            V.erros.append(f'{c}.fonte: use o nome de uma fonte do Google Fonts, só letras e números (ex.: "Montserrat").')
            fonte = 'Montserrat'
        peso = V.inteiro(l.get('peso'), c + '.peso', 800, 100, 900)
        padrao_cor = '#1A1A1A' if luminancia(fach['cor']['hex']) > 0.55 else '#FFFFFF'
        cor = V.hexa(l.get('cor'), c + '.cor', padrao_cor)
        letreiros.append({
            'texto': txt, 'altura': alt, 'x': x, 'y': y, 'cor': cor,
            'tipo': V.escolha(l.get('tipo'), c + '.tipo', ('letra-caixa', 'adesivo'), 'letra-caixa'),
            'espessura': V.num(l.get('espessura'), c + '.espessura', 0.05, 0.005, 0.3),
            'luz': V.escolha(l.get('luz'), c + '.luz', ('nenhuma', 'frontal', 'halo'), 'nenhuma'),
            'fonte': fonte, 'peso': round(peso / 100) * 100,
            'corLateral': V.hexa(l.get('corLateral'), c + '.corLateral', escurecer(cor)),
        })
        est, livre = largura_estimada(txt, alt, peso), 2 * min(x, W - x)
        if est > livre * (0.97 if fonte == 'Montserrat' else 1.1):
            V.avisos.append(f'O letreiro "{txt}" deve ficar com cerca de {fmt(est)} de largura e pode passar da fachada '
                            f'(espaço de {fmt(livre)} nessa posição). Letra de até uns {fmt(alt * livre * 0.92 / est)} deve caber.')

    logo = None
    lg = d.get('logo')
    if isinstance(lg, dict) and lg:
        img = V.imagem(lg.get('imagem'), 'logo.imagem')
        larg = V.num(lg.get('largura'), 'logo.largura', None, 0.05, W + TOL, True)
        x = lg.get('x')
        x = W / 2 if x is None or (isinstance(x, str) and chave(x) in ('centro', 'center', 'meio')) \
            else V.num(x, 'logo.x', W / 2, 0, W + TOL)
        if img and larg:
            logo = {'imagem': img, 'largura': larg, 'x': x, 'y': V.num(lg.get('y'), 'logo.y', H / 2, 0, H + TOL)}
    elif lg:
        V.erros.append('logo: use {"imagem": "caminho/do/logo.png", "largura": 0.8}.')

    lj = d.get('loja') or {}
    rf = d.get('refletores') or {}
    obs = d.get('observacoes') or []
    dados = {
        'projeto': V.texto(d.get('projeto'), 'projeto', 'Fachada em ACM', 80) or 'Fachada em ACM',
        'cliente': V.texto(d.get('cliente'), 'cliente', '', 80),
        'empresa': V.texto(d.get('empresa'), 'empresa', '', 80),
        'data': V.texto(d.get('data'), 'data', datetime.date.today().strftime('%d/%m/%Y'), 20),
        'corDestaque': V.hexa(d.get('corDestaque'), 'corDestaque', '#FF6B35'),
        'fachada': fach, 'chapa': chapa, 'paginacao': pag, 'faixas': faixas,
        'letreiros': letreiros, 'logo': logo,
        'loja': {'tipo': V.escolha(lj.get('tipo'), 'loja.tipo', ('vitrine', 'porta-enrolar', 'parede'), 'vitrine'),
                 'parede': V.hexa(lj.get('parede'), 'loja.parede', '#D8D2C8')},
        'refletores': {'quantidade': V.inteiro(rf.get('quantidade'), 'refletores.quantidade', 0, 0, 40),
                       'temperatura': V.escolha(rf.get('temperatura'), 'refletores.temperatura', ('quente', 'fria'), 'quente')},
        'observacoes': [V.texto(o, f'observacoes[{i}]', '', 300) for i, o in enumerate(obs if isinstance(obs, list) else [obs])],
    }
    dados['observacoes'] = [o for o in dados['observacoes'] if o]
    return (dados if ok else None), V


def paginar(dados, V):
    F, ch, pg = dados['fachada'], dados['chapa'], dados['paginacao']
    W, H, d = F['largura'], F['altura'], ch['dobra']
    uw, ul = ch['largura'] - 2 * d, ch['comprimento'] - 2 * d
    util = {'vertical': (uw, ul), 'horizontal': (ul, uw)}

    def conta(s):
        mw, mh = util[s]
        return math.ceil(W / mw - 1e-9), math.ceil(H / mh - 1e-9)

    if pg['colunas'] or pg['linhas']:
        if not (pg['colunas'] and pg['linhas']):
            V.erros.append('paginacao: informe "colunas" e "linhas" juntos, ou nenhum dos dois.')
            return
        cols, lins = pg['colunas'], pg['linhas']
        mw, mh = W / cols, H / lins
        cabe = [s for s in ('vertical', 'horizontal') if mw <= util[s][0] + 1e-9 and mh <= util[s][1] + 1e-9]
        if pg['sentido'] != 'auto' and pg['sentido'] in cabe:
            sentido = pg['sentido']
        elif cabe:
            sentido = cabe[0]
        else:
            sentido = 'vertical'
            V.avisos.append(f'Cada módulo ficou com {fmt(mw)} x {fmt(mh)}, maior que a chapa com dobra. '
                            'Aumente colunas ou linhas; a estimativa de chapas considera emenda.')
    else:
        sentido = pg['sentido']
        if sentido == 'auto':
            # menos emendas horizontais primeiro (cortam o letreiro e acumulam água), depois menos módulos
            v, h = conta('vertical'), conta('horizontal')
            sentido = 'horizontal' if (h[1], h[0] * h[1]) < (v[1], v[0] * v[1]) else 'vertical'
        cols, lins = conta(sentido)
    pg.update({'sentido': sentido, 'colunas': cols, 'linhas': lins})


def dividir(a, b, SW, SL):
    c, l = sorted((a, b))
    if c <= SW + 1e-9 and l <= SL + 1e-9:
        return [(c, l)]
    nc, nl = math.ceil(c / SW - 1e-9), math.ceil(l / SL - 1e-9)
    return [(c / nc, l / nl)] * (nc * nl)


def empacotar(pecas, SW, SL):
    """Primeiro encaixe decrescente em faixas ao longo do comprimento da chapa (estimativa)."""
    itens = []
    for a, b in pecas:
        c, l = sorted((a, b))
        itens.append((l, c) if l <= SW + 1e-9 else (c, l))
    itens.sort(reverse=True)
    chapas = []
    for tr, lo in itens:
        for chp in chapas:
            f = next((f for f in chp['faixas'] if f[0] >= tr - 1e-9 and f[1] + lo <= SL + 1e-9), None)
            if f:
                f[1] += lo
                break
            if chp['livre'] >= tr - 1e-9:
                chp['faixas'].append([tr, lo])
                chp['livre'] -= tr
                break
        else:
            chapas.append({'livre': SW - tr, 'faixas': [[tr, lo]]})
    return len(chapas)


def calcular(dados):
    F, ch, pg = dados['fachada'], dados['chapa'], dados['paginacao']
    W, H, P, d = F['largura'], F['altura'], F['profundidade'], ch['dobra']
    SW, SL = ch['largura'], ch['comprimento']
    grupos = {}

    def add(cor, pecas):
        k = (cor['hex'], cor['acabamento'])
        g = grupos.setdefault(k, {'nome': f"{cor['nome']} ({cor['acabamento']})", 'hex': cor['hex'], 'lista': []})
        for a, b in pecas:
            g['lista'] += dividir(a, b, SW, SL)

    add(F['cor'], [(W / pg['colunas'] + 2 * d, H / pg['linhas'] + 2 * d)] * (pg['colunas'] * pg['linhas']))
    if P > 0:
        add(F['cor'], [(P + 2 * d, H)] * 2 + [(P + 2 * d, W)] * 2)
    for f in dados['faixas']:
        add(f['cor'], [(f['largura'], f['altura'])])
    cores = []
    for g in grupos.values():
        n = empacotar(g['lista'], SW, SL)
        area = sum(a * b for a, b in g['lista'])
        cores.append({'nome': g['nome'], 'hex': g['hex'], 'pecas': len(g['lista']), 'chapas': n,
                      'aproveitamento': round(area / (n * SW * SL), 3)})
    dados['calculo'] = {'cores': cores, 'totalChapas': sum(c['chapas'] for c in cores)}


def slug(t):
    s = re.sub(r'[^a-z0-9]+', '-', sem_acento(t).lower()).strip('-')
    return s[:50].strip('-') or 'fachada'


def gerar_html(dados, cdn):
    with open(os.path.join(ASSETS, 'template.html'), encoding='utf-8') as f:
        html = f.read()
    if MARCA not in html or TAG_CDN not in html:
        raise SystemExit('ERRO: assets/template.html está alterado; reinstale a skill.')
    js = json.dumps(dados, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    html = html.replace(MARCA, js, 1)
    if not cdn:
        with open(os.path.join(ASSETS, 'three.min.js'), encoding='utf-8') as f:
            three = f.read()
        if '</script' in three.lower():
            raise SystemExit('ERRO: assets/three.min.js inesperado; reinstale a skill.')
        html = html.replace(TAG_CDN, '<script>\n' + three + '\n</script>', 1)
    return html


def caminho_saida(arg, nome):
    if arg and arg.lower().endswith('.html'):
        pasta = os.path.dirname(os.path.abspath(arg))
        os.makedirs(pasta, exist_ok=True)
        return os.path.abspath(arg)
    pasta = arg or (SAIDA_CLAUDE if os.path.isdir(SAIDA_CLAUDE) else os.getcwd())
    os.makedirs(pasta, exist_ok=True)
    return os.path.join(os.path.abspath(pasta), nome)


def main():
    ap = argparse.ArgumentParser(description='Gera a apresentação 3D + esboço 2D de uma fachada em ACM.')
    ap.add_argument('dados', help='arquivo JSON com os dados da fachada')
    ap.add_argument('--saida', help='pasta ou arquivo .html de saída')
    ap.add_argument('--cdn', action='store_true', help='versão leve, carrega o three.js da internet')
    a = ap.parse_args()
    try:
        with open(a.dados, encoding='utf-8-sig') as f:
            bruto = json.load(f)
    except FileNotFoundError:
        print(f'ERRO: arquivo não encontrado: {a.dados}')
        return 2
    except json.JSONDecodeError as e:
        print(f'ERRO: JSON inválido na linha {e.lineno}, coluna {e.colno}: {e.msg}')
        return 2
    dados, V = validar(bruto, os.path.dirname(os.path.abspath(a.dados)))
    if dados is not None and not V.erros:
        paginar(dados, V)
    if V.erros:
        print('ERROS nos dados (corrija o JSON e rode de novo):')
        for e in V.erros:
            print(' -', e)
        return 1
    calcular(dados)
    dados['slug'] = slug(dados['projeto'])
    dados['avisos'] = V.avisos
    nome = dados['slug'] if dados['slug'].startswith('fachada') else 'fachada-' + dados['slug']
    destino = caminho_saida(a.saida, f"{nome}{'-previa' if a.cdn else ''}.html")
    html = gerar_html(dados, a.cdn)
    with open(destino, 'w', encoding='utf-8') as f:
        f.write(html)

    F, pg, ch, c = dados['fachada'], dados['paginacao'], dados['chapa'], dados['calculo']
    W, H = F['largura'], F['altura']
    print(f'OK: {destino} ({len(html.encode("utf-8")) / 1024:.0f} KB)')
    print(f"Fachada: {fmt(W)} x {fmt(H)}, profundidade {fmt(F['profundidade'])}, "
          f"{fmt(F['alturaDoChao'])} do chão, área {W * H:.2f} m²".replace('.', ','))
    print(f"ACM: {F['cor']['nome']} {F['cor']['hex']} ({F['cor']['acabamento']})")
    print(f"Paginação: {pg['sentido']}, {pg['colunas']} coluna(s) x {pg['linhas']} linha(s) = "
          f"{pg['colunas'] * pg['linhas']} módulo(s) de {fmt(W / pg['colunas'])} x {fmt(H / pg['linhas'])}")
    print(f"Chapas estimadas ({fmt(ch['largura'])} x {fmt(ch['comprimento'])}): "
          + '; '.join(f"{k['nome']}: {k['chapas']}" for k in c['cores']) + f"; total {c['totalChapas']}")
    for l in dados['letreiros']:
        print(f"Letreiro: \"{l['texto']}\", letra {fmt(l['altura'])}, {l['tipo']}, luz {l['luz']}")
    for av in V.avisos:
        print('AVISO:', av)
    print('Largura do letreiro e encaixe na fachada são conferidos ao abrir a página (aba Ficha técnica).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
