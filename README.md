# Laudos do Clube Blooming

Página laudo.bloomingclub.com.br: os laudos do ciclo atual e o histórico, só para quem tem o link (noindex no HTML; não bloquear no robots.txt).

## Ciclo novo
1. Ficha do ciclo no acervo (blooming-criativo, 03-banco/ciclos/AAAA-MM.md) com os 10 atributos, produtor, região, descritores e `laudo: <id>`.
2. PDFs em `laudos/AAAA-MM/<id>.pdf` e a imagem da página:
   `pdftoppm -r 150 -png -singlefile laudos/AAAA-MM/<id>.pdf /tmp/x && python3 -c "from PIL import Image; Image.open('/tmp/x.png').convert('RGB').save('laudos/AAAA-MM/<id>.webp','WEBP',quality=82)"`
3. `python3 gerar.py CAMINHO_DO_ACERVO`: grava os dados no index.html e confere se a soma dos atributos bate com os pontos.
4. Commit no main (publica na hora pelo GitHub Pages).

## Voltar atrás
Reverter o commit; a versão anterior volta ao ar em poucos minutos.
