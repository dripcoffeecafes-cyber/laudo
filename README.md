# Laudos do Clube Blooming

Página laudo.bloomingclub.com.br: os laudos do ciclo atual e o histórico, só para quem tem o link (noindex no HTML; não bloquear no robots.txt).

## Ciclo novo
1. Ficha do ciclo no acervo (blooming-criativo, 03-banco/ciclos/AAAA-MM.md) com os 10 atributos, produtor, região, descritores e `laudo: <id>`.
2. PDFs em `laudos/AAAA-MM/<id>.pdf` e a imagem da página:
   `pdftoppm -r 150 -png -singlefile laudos/AAAA-MM/<id>.pdf /tmp/x && python3 -c "from PIL import Image; Image.open('/tmp/x.png').convert('RGB').save('laudos/AAAA-MM/<id>.webp','WEBP',quality=82)"`
3. `python3 gerar.py CAMINHO_DO_ACERVO`: grava os dados no index.html, confere se a soma dos atributos bate com os pontos e gera o `clube.json`.
   O `clube.json` alimenta a seção do ciclo da página do clube (www.bloomingclub.com.br): mês, título, pílulas e um cartão por café (pontos, sítio e 3 notas). Ela mostra o ciclo mais recente que não seja de mês futuro; por isso o ciclo novo pode subir antes do mês começar. As 3 notas vêm do campo `destaque:` da ficha (sem ele: as duas últimas notas e o final).
   Ciclo que começa antes do mês dele: `vale_desde: AAAA-MM-DD` na ficha. O gerador põe o ciclo novo no www na hora (explicação em `para_clube`, no gerar.py).
   Drip Coffees: o café vai no bloco `drip:` da ficha. Sem laudo novo, não pôr o bloco: o gerador repete sozinho o do ciclo anterior.
   Cores: uma por nota de sabor, em `00-marca/cores-notas.json` do acervo (nota nova: pôr a cor lá, senão o gerador para e avisa); `principal:` na ficha é a nota que dá a cor do número. O campo `cor` do clube.json é só para a página do www até a versão 18.
   Café premiado: `premio:` na ficha (texto completo, com categoria e concurso); aparece no cartão da página de laudos.
4. Commit no main (publica na hora pelo GitHub Pages).

## Voltar atrás
Reverter o commit; a versão anterior volta ao ar em poucos minutos.
