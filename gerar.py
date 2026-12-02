"""Gera os dados da página de laudos a partir das fichas do ciclo do acervo.

Uso: python3 gerar.py CAMINHO_DO_ACERVO
(CAMINHO_DO_ACERVO = clone do blooming-criativo; lê 03-banco/ciclos/AAAA-MM.md)

Cada ciclo entra na página quando tem ficha conferida ou a conferir e os
arquivos laudos/AAAA-MM/<id>.pdf e .webp (a imagem sai do PDF: ver README).
"""
import json, os, re, sys
import yaml

AQUI = os.path.dirname(os.path.abspath(__file__))
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
ATRIB = [('aroma', 'Fragrância e aroma'), ('sabor', 'Sabor'), ('acidez', 'Acidez'),
         ('corpo', 'Corpo'), ('finalizacao', 'Finalização'), ('equilibrio', 'Equilíbrio'),
         ('geral', 'Geral')]
XICARA = [('uniformidade', 'Uniformidade'), ('xicara_limpa', 'Xícara limpa'), ('docura', 'Doçura')]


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
    }


def main(acervo):
    pasta = os.path.join(acervo, '03-banco', 'ciclos')
    ciclos = []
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
                       'cafes': cafes})
    dados = json.dumps({'ciclos': ciclos}, ensure_ascii=False, separators=(',', ':'))
    html_path = os.path.join(AQUI, 'index.html')
    html = open(html_path, encoding='utf-8').read()
    novo = re.sub(r'(<script id="dados" type="application/json">).*?(</script>)',
                  lambda m: m.group(1) + dados + m.group(2), html, flags=re.S)
    assert novo != html or dados in html
    open(html_path, 'w', encoding='utf-8').write(novo)
    print('%d ciclos: %s' % (len(ciclos), ', '.join(c['ciclo'] for c in ciclos)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '../blooming-criativo')
