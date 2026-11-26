# aerial-pt.apk

Aerial 1.74 (https://github.com/pengchujin/aerial-tv, licença MIT em `LICENSE-Aerial.txt`), compilado com estas
mudanças:
- interface toda em português;
- papel de parede "Minhas Fotos" trocando a cada 15 minutos (no original, uma vez por dia);
- efeito de zoom ao abrir um app (a imagem do ícone cresce até virar o app) e ao voltar para a tela inicial.

Pacote `app.orchard.tv`, assinado com chave de depuração. Por isso a atualização automática do Aerial (que baixa a
versão oficial em inglês) falha: é esperado. Para remover: `adb uninstall app.orchard.tv`.
