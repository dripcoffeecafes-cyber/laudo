"""Gera os dados da página de laudos a partir das fichas do ciclo do acervo.

Uso: python3 gerar.py CAMINHO_DO_ACERVO
(CAMINHO_DO_ACERVO = clone do blooming-criativo; lê 03-banco/ciclos/AAAA-MM.md)

Cada ciclo entra na página quando tem ficha conferida ou a conferir e os
arquivos laudos/AAAA-MM/<id>.pdf e .webp (a imagem sai do PDF: ver README).
"""
import datetime, json, os, re, sys
import yaml

AQUI = os.path.dirname(os.path.abspath(__file__))
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
ATRIB = [('aroma', 'Fragrância e aroma'), ('sabor', 'Sabor'), ('acidez', 'Acidez'),
         ('corpo', 'Corpo'), ('finalizacao', 'Finalização'), ('equilibrio', 'Equilíbrio'),
         ('geral', 'Geral')]
XICARA = [('uniformidade', 'Uniformidade'), ('xicara_limpa', 'Xícara limpa'), ('docura', 'Doçura')]


CORES = {}   # nota -> cor, de 00-marca/cores-notas.json do acervo (Adriano, 24/12: uma cor por nota)


def cor_nota(nota):
    if nota not in CORES:
        sys.exit('nota sem cor em 00-marca/cores-notas.json: %s' % nota)
    return CORES[nota]


def tinta(cor):
    """Preto ou branco: o que der mais contraste sobre a cor."""
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    f, p = lum(cor), lum('#1D1D1B')
    return '#1D1D1B' if (f + .05) / (p + .05) >= 1.05 / (f + .05) else '#FFFFFF'


def ler_ficha(caminho):
    texto = open(caminho, encoding='utf-8').read()
    return yaml.safe_load(texto.split('---')[1])


def cafe(cid, c, ciclo, drip=False):
    base = 'laudos/%s/%s' % (ciclo, c.get('laudo', cid))
    for ext in ('.pdf', '.webp'):
        if not os.path.exists(os.path.join(AQUI, base + ext)):
            sys.exit('falta %s%s' % (base, ext))
    total = sum(c[k] for k, _ in ATRIB) + sum(c[k] for k, _ in XICARA)
    if abs(total - float(c['pontos'])) > 0.01:
        sys.exit('%s/%s: soma %.2f diferente dos pontos %s' % (ciclo, cid, total, c['pontos']))
    data = str(c['laudo_data'])
    return {
        'id': cid, 'nome': c['nome'], 'cor': c['cor'].replace('cafe-', ''),
        'pontos': float(c['pontos']), 'produtor': c.get('produtor', ''),
        'sitio': c['sitio'], 'cidade': c['cidade'], 'uf': c['uf'], 'regiao': c.get('regiao', ''),
        'altitude': c['altitude'], 'processo': c['processo'], 'safra': c['safra'],
        'peneira': c['peneira'], 'torra': c['torra'], 'notas': c['notas'], 'final': c['final'],
        'descritores': c.get('descritores', {}),
        'atributos': [[rot, float(c[k])] for k, rot in ATRIB],
        'xicara': [[rot, float(c[k])] for k, rot in XICARA],
        'data': '%s/%s/%s' % (data[8:10], data[5:7], data[:4]),
        'pdf': base + '.pdf', 'img': base + '.webp', 'drip': drip,
        'principal': cor_nota(c.get('principal') or (c.get('destaque') or c['notas'])[0]),
        'cores': {n: [cor_nota(n), tinta(cor_nota(n))] for n in c['notas'] + [c['final']]},
        'destaque': c.get('destaque'), 'premio': c.get('premio'),
    }


NUM = {1: 'Um microlote', 2: 'Dois microlotes', 3: 'Três microlotes', 4: 'Quatro microlotes'}


def resumo(ciclo, cafes_fichas):
    """Ciclo resumido para a página do clube (www): lido por ela em clube.json."""
    cafes = []
    for c in cafes_fichas:
        if c['drip']:
            continue
        dest = c.get('destaque') or (c['notas'][-2:] + [c['final']])
        if len(dest) != 3:
            sys.exit('%s/%s: destaque precisa de 3 notas' % (ciclo, c['id']))
        pts = ('%g' % c['pontos']).replace('.', ',')
        alt = '{:,}'.format(int(c['altitude'])).replace(',', '.')
        cafes.append({'nome': c['nome'], 'cor': c['cor'], 'pontos': pts,
                      'origem': '%s · %s, %s · %s m' % (c['sitio'], c['cidade'], c['uf'], alt),
                      'notas': dest, 'principal': c['principal'],
                      'cores': [cor_nota(n) for n in dest], 'tintas': [tinta(cor_nota(n)) for n in dest]})
    cidades = {c['cidade'] for c in cafes_fichas if not c['drip']}
    onde = ('de ' + cidades.pop()) if len(cidades) == 1 else (
        'da Região Vulcânica' if all('Vulcânica' in c['regiao'] for c in cafes_fichas if not c['drip'])
        else 'do Sul de Minas')
    return {'ciclo': ciclo, 'mes': MESES[int(ciclo[5:]) - 1].capitalize(),
            'titulo': '%s %s,' % (NUM.get(len(cafes), '%d microlotes' % len(cafes)), onde),
            'titulo_2': 'com laudo de Q‑Grader.', 'cafes': cafes}


def para_clube(ciclos):
    """Lista do clube.json. Ciclo que começa a valer antes do mês dele (vale_desde na ficha):
    a página do www só mostra chave até o mês de hoje e ignora a chave já escrita nela. Por isso o
    ciclo antecipado entra também com a véspera do mês em que começou (vale_desde 2026-12-24 ->
    chave 2026-11-30) e o ciclo que ele substituiu sai do clube.json (segue no index.html)."""
    saida, fora = [], set()
    for c in ciclos:
        if c['ciclo'] in fora:
            continue
        r = resumo(c['ciclo'], c['cafes'])
        saida.append(r)
        desde = str(c.get('vale_desde') or '')
        if desde and desde[:7] < c['ciclo']:
            vespera = datetime.date(int(desde[:4]), int(desde[5:7]), 1) - datetime.timedelta(days=1)
            saida.append(dict(r, ciclo=vespera.isoformat()))
            fora.add(desde[:7])
    return {'ciclos': saida}


def main(acervo):
    pasta = os.path.join(acervo, '03-banco', 'ciclos')
    ciclos = []
    CORES.update(json.load(open(os.path.join(acervo, '00-marca', 'cores-notas.json'), encoding='utf-8')))
    for nome in sorted(os.listdir(pasta), reverse=True):
        if not re.match(r'\d{4}-\d{2}\.md$', nome):
            continue
        f = ler_ficha(os.path.join(pasta, nome))
        ciclo = nome[:7]
        cafes = sorted((cafe(cid, c, ciclo) for cid, c in f['cafes'].items()),
                       key=lambda x: -x['pontos'])
        # café só dos Drip Coffees (bloco drip: da ficha) vem depois dos cafés do ciclo
        cafes += [cafe(cid, c, ciclo, True) for cid, c in (f.get('drip') or {}).items()]
        ciclos.append({'ciclo': ciclo, 'mes': MESES[int(ciclo[5:]) - 1], 'ano': ciclo[:4],
                       'cafes': cafes, 'vale_desde': f.get('vale_desde')})
    # Drip Coffees (Adriano, 24/12): sem laudo novo (ficha sem o bloco drip:), segue o café do ciclo anterior.
    # Só vale para os Drip Coffees; os cafés do ciclo vêm sempre da ficha do mês.
    anterior = []
    for c in reversed(ciclos):
        drips = [x for x in c['cafes'] if x['drip']]
        if not drips and anterior:
            c['cafes'] = c['cafes'] + anterior
        anterior = drips or anterior
    dados = json.dumps({'ciclos': [{k: v for k, v in c.items() if k != 'vale_desde'} for c in ciclos]}, ensure_ascii=False, separators=(',', ':'))
    html_path = os.path.join(AQUI, 'index.html')
    html = open(html_path, encoding='utf-8').read()
    novo = re.sub(r'(<script id="dados" type="application/json">).*?(</script>)',
                  lambda m: m.group(1) + dados + m.group(2), html, flags=re.S)
    assert novo != html or dados in html
    open(html_path, 'w', encoding='utf-8').write(novo)
    # ciclo resumido para a página do clube no www (Adriano, 13/12): ela lê este arquivo, sem mexer na Betalabs
    clube = para_clube(ciclos)
    open(os.path.join(AQUI, 'clube.json'), 'w', encoding='utf-8').write(
        json.dumps(clube, ensure_ascii=False, indent=1) + '\n')
    print('%d ciclos: %s' % (len(ciclos), ', '.join(c['ciclo'] for c in ciclos)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '../blooming-criativo')
