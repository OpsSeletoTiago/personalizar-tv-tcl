---
name: tv-tcl
description: Personaliza uma TV TCL com Google TV pelo PC, via ADB na rede de casa. Faz backup do estado original, deixa a TV mais leve desativando propaganda, rastreio e apps sem uso (reversível), troca o nome da TV e, se o dono quiser, instala uma tela inicial no estilo Apple TV em português (Aerial) com pastas, porta-retrato de fotos da família e descanso de tela. Use quando pedirem "personalizar minha TV", "limpar a TV TCL", "deixar a TV mais leve", "mudar a tela inicial da TV", "porta-retrato na TV" ou "tirar propaganda da TV".
---

# Personalizar uma TV TCL (Google TV) pelo PC

Você vai mexer na TV de outra pessoa, que provavelmente não é técnica. Fale com ela em português simples,
uma etapa por vez, e mostre o que vai fazer antes de fazer. Rode você mesmo os comandos no computador dela; ela só
precisa mexer na TV quando você pedir (ligar a depuração, aceitar o aviso, ler um endereço na tela) e escolher o que
quer.

## Roteiro da conversa (siga nesta ordem)

O dono não deve precisar pedir nada: você conduz. Ele participa só nos momentos abaixo; no resto, você trabalha
sozinho e dá notícias curtas (uma linha por etapa concluída). Quando a ferramenta de perguntas com opções existir
(AskUserQuestion), use-a para as escolhas.

1. **Abertura** (uma mensagem): diga em três linhas o que vai acontecer e que leva uns 30 a 40 minutos. Comece já a
   etapa 0 enquanto ele vai até a TV.
2. **Depuração** (etapa 1): mande o passo a passo numerado para a TV e peça só "me avise quando ligar". Ache o IP
   sozinho. Peça para ele aceitar o aviso "Permitir depuração?" marcando "Sempre permitir".
3. **Backup e raio-x** (etapas 2 e 3): sem perguntas.
4. **Cardápio**: todas as escolhas de uma vez, numa mensagem só:
   - **Limpeza**: lista numerada, em grupos, com a sua recomendação em cada item. "Responda **ok** para seguir a
     recomendação, ou diga os números que quer manter."
   - **Apps que ele instalou**: lista com os nomes; "quer remover algum?".
   - **Nome da TV** (sugira um, como "TV Sala").
   - **Tela inicial estilo Apple TV, em português?** Uma linha sobre o que muda; o Chromecast continua.
   - Se sim: **primeira fileira** (sugira os apps de streaming que ele vai manter) e **pastas** (sugira Streaming,
     Jogos e Ferramentas com os apps desta TV).
   - **Porta-retrato com fotos da família?** Se sim: "arraste para esta janela a pasta com as fotos" (arrastar uma
     pasta para o Claude Code cola o caminho). No Mac, fotos do app Fotos: selecionar, depois Arquivo → Exportar
     para uma pasta.
5. **Execução** (etapas 4 a 7): faça tudo sem parar. Só interrompa se:
   - não conseguir ler sozinho o endereço do Aerial (etapa 6): aí peça para ele abrir Central de Controle →
     Personalizar;
   - achar prints com texto entre as fotos (etapa 7): mostre quais e pergunte numa pergunta só "recorto ou tiro?".
6. **Reinício e conferência** (etapa 8): peça o OK para reiniciar e para ele dizer o que aparece na TV.
7. **Fechamento**: resumo curto do que mudou e de como desfazer, e o pedido para desligar a depuração.

## Regras que valem o tempo todo

1. **Backup antes de mudar qualquer coisa** (etapa 2). Sem backup, não continue.
2. **Desativar, nunca desinstalar** apps do sistema: `pm disable-user` volta com `pm enable`. Desinstalar um app que o
   dono instalou só com o "pode remover" dele, citando o nome do app, porque não tem volta (só baixando de novo).
3. **Nunca desative** (a TV perde Chromecast, Wi-Fi, entradas HDMI ou atualizações):
   - `com.google.android.tungsten.setupwraith` e `com.google.android.apps.tv.launcherx`: nas TCL, as credenciais do
     Chromecast e às vezes uma rede Wi-Fi salva ficam dentro do setupwraith. A tela do Google TV fica, mesmo com outra
     tela inicial na frente.
   - `com.google.android.apps.mediashell` (Chromecast), a não ser que o dono diga que não usa.
   - `com.android.vending` (Play Store), `com.android.tv.settings`, `com.android.systemui`, qualquer `com.android.*`
     ou `android`.
   - Entradas de TV e HDMI: `com.tcl.tv`, `com.tcl.tvinput`, `com.mediatek.wwtv.tvcenter`, `com.mediatek.tvinput`,
     `com.mediatek.tv.service`, `com.realtek.*`, `com.tvos`.
   - `com.tcl.ttvs` (atualização do sistema da TCL), `com.tcl.suspension`, `com.tcl.systemserver`, `com.tcl.initsetup`,
     `com.tcl.providers.config`, `com.tcl.factory.view`, `com.tcl.keyhelp`, `com.tcl.globalkeyoverlay`,
     `com.tcl.inputmethod.international` (teclado), `com.tcl.android.webview`.
4. **Pergunte antes de reiniciar a TV.** Muitas TCL desligam a depuração pela rede a cada reinício: depois disso só
   volta com alguém religando na TV.
5. **Não diga que funcionou sem ver.** Confira cada passo com o comando de verificação e, quando fizer sentido, com
   uma captura de tela (`adb exec-out screencap -p > tela.png`, e abra a imagem).
6. Tudo o que fizer fica registrado na pasta de trabalho (etapa 0), para dar para desfazer.

## Etapa 0: preparar o computador (Mac ou Windows)

Chamada aqui de `<skill>`: a pasta onde está este SKILL.md (tem `scripts/`, `apk/` e `referencias/`). Não edite nada
dentro dela; copie para a pasta de trabalho o que for mudar.

- **Pasta de trabalho**: `~/TV-TCL` no Mac, `%USERPROFILE%\TV-TCL` no Windows. Backups, listas aplicadas e o LEIAME
  final ficam ali.
- **ADB**: se `adb version` não funcionar, baixe o pacote oficial do Google e extraia na pasta de trabalho:
  - Mac: `https://dl.google.com/android/repository/platform-tools-latest-darwin.zip` (ou `brew install
    android-platform-tools`, se o Homebrew já existir). Use `~/TV-TCL/platform-tools/adb` pelo caminho completo.
  - Windows: `https://dl.google.com/android/repository/platform-tools-latest-windows.zip`, depois
    `%USERPROFILE%\TV-TCL\platform-tools\adb.exe`.
  Abaixo, `adb` quer dizer esse caminho.
- **Python** (só para as etapas 6 e 7): crie um ambiente na pasta de trabalho e instale o Pillow nele:
  - Mac: `python3 -m venv ~/TV-TCL/venv && ~/TV-TCL/venv/bin/pip install pillow`. Se o Mac pedir para instalar as
    "ferramentas de linha de comando", aceite e repita.
  - Windows: `python -m venv %USERPROFILE%\TV-TCL\venv` e `%USERPROFILE%\TV-TCL\venv\Scripts\pip install pillow`.
  Abaixo, `<python>` quer dizer o Python desse ambiente (`~/TV-TCL/venv/bin/python` no Mac).

## Etapa 1: ligar a depuração e conectar

Quem estiver na frente da TV faz isto (o amigo que mandou esta skill costuma ajudar por telefone):
1. Configurações → Sistema → Sobre → descer até **Build do sistema operacional Android TV** e apertar OK **7 vezes**
   (aparece "Agora você é um desenvolvedor").
2. Voltar → Sistema → **Opções do desenvolvedor** → ligar **Depuração USB** (em algumas TCL o nome é "Depuração ADB"
   ou "Depuração pela rede").
3. O computador precisa estar no mesmo Wi-Fi da TV.

Ache a TV sozinho com `python3 -I <skill>/scripts/achar-tv.py` (no Windows, `python`). Ele varre a rede do
computador e mostra cada TV com o **nome** dela (pelo Chromecast, porta 8008, que responde mesmo antes da depuração)
e se a depuração (porta 5555) já está aberta. Rode-o logo no começo para saber qual é a TV, e depois com
`--esperar` enquanto o dono liga a depuração: ele volta quando a porta abrir. Isso só testa portas e não faz
aparecer aviso em TV nenhuma. Mais de uma TV: pergunte ao dono qual nome é a dele. Sem Python ou sem resultado:
varra a porta 5555 com as ferramentas do sistema (Mac: `nc -z -G 1 <ip> 5555` em paralelo) ou peça o IP
(Configurações → Rede e Internet → a rede conectada → Endereço IP).

Conecte: `adb connect <IP>:5555`. Na TV aparece **"Permitir depuração?"**: peça para marcar **"Sempre permitir deste
computador"** e apertar **OK**. Confira com `adb devices` (tem que aparecer `device`, não `unauthorized`).

Se `adb connect` recusar a conexão e as Opções do desenvolvedor tiverem **Depuração sem fio**: ligue-a, entre em
"Parear dispositivo com código", e rode `adb pair <IP>:<porta do pareamento> <código>` e depois
`adb connect <IP>:<porta mostrada na tela principal da Depuração sem fio>`. Pareado uma vez, não precisa de novo.

Saiba (e avise o dono):
- Muitas TCL **desligam a depuração a cada reinício**. Para mexer de novo, alguém religa na TV.
- O Android **esquece a autorização depois de 7 dias sem uso**: a TV volta a perguntar "Permitir depuração?".
- Toda vez que você conecta numa TV não autorizada, o aviso aparece na tela dela. Não fique tentando conectar sem
  avisar quem está na frente da TV.

## Etapa 2: backup do estado original

Crie `backup/AAAA-MM-DD_HHMM/` na pasta de trabalho e salve, cada um num arquivo:
```
adb shell getprop                                  > getprop.txt
adb shell pm list packages -f                      > pacotes-todos.txt
adb shell pm list packages -d                      > pacotes-desativados.txt
adb shell pm list packages -3                      > pacotes-instalados-pelo-dono.txt
adb shell settings list global                     > settings-global.txt
adb shell settings list secure                     > settings-secure.txt
adb shell settings list system                     > settings-system.txt
adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME > tela-inicial.txt
adb exec-out screencap -p                          > tela.png
```
Confira que os arquivos não estão vazios. Anote no LEIAME o caminho do backup.

## Etapa 3: conhecer a TV e combinar com o dono

- Modelo e sistema: `getprop ro.product.model`, `ro.build.version.release`, `ro.product.board`; memória:
  `cat /proc/meminfo | head -1`. TVs com 1 a 2 GB ganham mais com a limpeza.
- Apps que o dono instalou: `pm list packages -3`. Para mostrar nomes, não pacotes, use o rótulo
  (`cmd package dump <pacote> | grep -m1 label` ou procure o pacote).
- Cruze os pacotes da TV com o catálogo `<skill>/referencias/debloat-tcl.txt`. Só entram os que existem nesta TV.

Mostre ao dono uma lista curta, em grupos, com o que cada coisa é:
- **Propaganda e rastreio da TCL e do Google**: recomende desativar.
- **Modo loja, manual, "limpador" e extras da TCL**: recomende desativar.
- **Streaming e jogos que vieram na TV**: pergunte quais ele usa. Desative só os que ele disser que não usa.
- **Assistente de voz** (`com.google.android.katniss`): pergunte se usa o botão de microfone do controle.
- **Apps que ele instalou**: só liste; remova só os que ele pedir pelo nome.

Isso tudo vai no **Cardápio** do roteiro. Espere as respostas antes da etapa 4.

## Etapa 4: aplicar a limpeza

1. Escreva a lista combinada em `aplicado-AAAA-MM-DD.txt` (um pacote por linha, `#` para comentários).
2. Para cada pacote: `adb shell pm disable-user --user 0 <pacote>`. Anote os que falharem.
3. Confira com `adb shell pm list packages -d` que todos estão lá.
4. Abra a tela inicial (`adb shell input keyevent KEYCODE_HOME`), tire uma captura e confira que a TV está normal.

Desfazer um: `adb shell pm enable <pacote>`. Desfazer tudo: o mesmo para cada linha do arquivo aplicado.

## Etapa 5: nome da TV (opcional)

O nome aparece no Chromecast, no Bluetooth e na rede:
```
adb shell "settings put global device_name 'TV Sala'; settings put secure bluetooth_name 'TV Sala'"
```
O Bluetooth só mostra o nome novo depois de reiniciar.

## Etapa 6: tela inicial no estilo Apple TV (opcional)

O que é: o Aerial (código aberto, MIT), traduzido para o português nesta versão (`<skill>/apk/aerial-pt.apk`, ver
`<skill>/apk/SOBRE.md`). Tem pastas, fileira de apps favoritos, papel de parede com fotos que troca a cada 15 minutos, efeito
de zoom ao abrir e fechar apps e descanso de tela com fotos e hora. A tela do Google TV continua instalada por baixo
(o Chromecast depende dela). Mostre isso ao dono e pergunte se ele quer antes de instalar.

Instalar:
```
adb install -r <skill>/apk/aerial-pt.apk
adb shell pm grant app.orchard.tv android.permission.WRITE_SECURE_SETTINGS
adb shell cmd notification allow_listener app.orchard.tv/app.orchard.tv.guard.RevivalListener
adb shell appops set app.orchard.tv SYSTEM_ALERT_WINDOW allow
adb shell am start -n app.orchard.tv/.MainActivity
adb shell cmd package compile -m speed -f app.orchard.tv
```
Verificar:
- `adb shell settings get secure enabled_accessibility_services` deve conter
  `app.orchard.tv/app.orchard.tv.guard.HomeGuardService` (é ele que leva o botão Home para o Aerial). Se não tiver,
  acrescente **mantendo o que já estava**, separado por `:`, e rode `settings put secure accessibility_enabled 1`.
- Aperte Home (`adb shell input keyevent KEYCODE_HOME`), espere 2 s e confira
  `adb shell "dumpsys window | grep mCurrentFocus"`: tem que aparecer `app.orchard.tv`. Tire uma captura.

Organizar pastas e a primeira fileira, pela página do próprio Aerial (funciona mesmo com a depuração desligada):
1. Pegue o endereço da página, `http://<IP>:8790/<código>`, que aparece embaixo do QR code em Central de Controle →
   **Personalizar**. O código só existe dentro do Aerial, então leia da tela:
   - Home (`input keyevent KEYCODE_HOME`), espere 2 s, `input keyevent KEYCODE_DPAD_UP` (vai para a pílula de status
     no topo) e `input keyevent KEYCODE_MENU` (abre a Central de Controle).
   - `uiautomator dump /sdcard/ui.xml` e `cat`: ache o texto "Personalizar", toque no centro dele
     (`input tap x y`), espere 2 s e faça outro dump. O endereço é o texto com `:8790/`. Se não estiver no dump, tire
     uma captura de tela e leia a imagem.
   - Não deu em duas tentativas: peça para o dono abrir Central de Controle → Personalizar e leia você a captura.
   - No fim, `input keyevent KEYCODE_BACK` até voltar à tela inicial.
2. Veja os apps que existem: `<python> -I <skill>/scripts/configurar-aerial.py <endereço> --listar`.
3. Monte um `layout.json` na pasta de trabalho a partir de `<skill>/referencias/layout-exemplo.json`, só com os apps
   desta TV e na ordem que o dono quiser.
4. Rode `<python> -I <skill>/scripts/configurar-aerial.py <endereço> --layout layout.json`. Pode rodar de novo: ele
   reaproveita as pastas pelo nome.

Desfazer: `adb uninstall app.orchard.tv` (a tela do Google TV volta na hora).
Atualização: a atualização automática do Aerial baixaria a versão oficial em inglês e falharia, porque a assinatura
desta é outra. Isso é esperado; não há o que consertar.

## Etapa 7: porta-retrato com fotos da família (opcional, precisa da etapa 6)

1. O dono põe as fotos numa pasta (por exemplo, `~/TV-TCL/fotos`).
2. Antes de enviar, abra e olhe você mesmo cada foto (se forem muitas, gere miniaturas antes). Prints de Instagram
   ou WhatsApp com legenda, figurinha ou nome de usuário: mostre quais são e pergunte, numa pergunta só, se recorta
   ou tira. Nunca copie as fotos para fora do computador dele, a não ser para a TV. Para recortar, copie `<skill>/scripts/gerar-porta-retrato.py` para a pasta de trabalho e
   preencha a tabela `CROPS` (frações de 0 a 1: esquerda, topo, direita, base).
3. Gere as versões 1920x1080 (foto em pé vira um quadro sobre o fundo desfocado, sem cortar ninguém):
   `<python> -I <skill>/scripts/gerar-porta-retrato.py <pasta das fotos> <pasta de saída>` (ou a cópia com recortes). Abra uma ou duas para conferir.
4. Envie e ligue o papel de parede e o descanso de tela:
   `<python> -I <skill>/scripts/configurar-aerial.py <endereço> --fotos <pasta de saída>`.
   Para trocar todas as fotos depois: acrescente `--substituir`.

## Etapa 8: conferir e encerrar

1. Com o OK do dono, reinicie (`adb reboot`) e peça para ele dizer o que aparece. A TV tem que voltar na tela inicial
   escolhida, com os apps que ele usa funcionando e o Chromecast aparecendo no celular.
2. Escreva `LEIAME.md` na pasta de trabalho: modelo da TV, data, caminho do backup, o que foi desativado (arquivo
   aplicado), o que foi instalado, o endereço da página do Aerial e a tabela "Desfazer" abaixo.
3. Peça para o dono **desligar a Depuração USB** no fim (Opções do desenvolvedor). Com ela ligada, qualquer aparelho
   da rede pode tentar se conectar à TV.

## Quando algo não sair como está escrito

Os comandos desta skill funcionaram numa TCL G15 (Realtek) e em quatro TCL 40S5K (MediaTek), a partir de um PC com
Windows. A TV e o computador do dono podem ser diferentes. Trate cada etapa como **objetivo + conferência**: o jeito de
chegar lá você pode mudar; o objetivo, a conferência e as "Regras que valem o tempo todo" não.

| Etapa | Objetivo | Como conferir |
|---|---|---|
| 0 | `adb` e `<python>` funcionando | `adb version`; `<python> -c "import PIL"` |
| 1 | conexão autorizada com a TV | `adb devices` mostra `device` |
| 2 | estado original guardado | arquivos do backup não vazios |
| 4 | apps combinados desativados, TV normal | `pm list packages -d` + captura da tela inicial |
| 6 | Home leva ao Aerial | `dumpsys window | grep mCurrentFocus` mostra `app.orchard.tv` |
| 7 | fotos no papel de parede e no descanso | `GET /api/state` lista as fotos; captura da tela |
| 8 | TV volta bem depois de reiniciar | o dono confirma; Chromecast aparece no celular |

Como adaptar:
1. Leia a mensagem de erro inteira antes de mudar de caminho. Uma coisa por vez; confira depois de cada mudança.
2. Procure a causa, não um atalho: menu com outro nome, comando que não existe nessa versão, pacote com outro nome.
   Use `adb shell cmd package list packages`, `dumpsys`, `uiautomator dump` e capturas de tela para ver o que a TV
   realmente tem.
3. Pode escrever seus próprios scripts na pasta de trabalho (nunca dentro de `<skill>`). Para o Aerial,
   `<skill>/referencias/aerial-api.md` tem a página de configuração e as opções pelo ADB.
4. Para a limpeza: um pacote que não está no catálogo só entra se você souber o que ele faz (nome, `dumpsys package`,
   o que aparece na tela) e o dono concordar. Aplique em grupos e confira a TV entre um grupo e outro; se algo
   quebrar, reative o último grupo inteiro (`pm enable`) e vá achando o culpado.
5. Duas tentativas sem avanço na mesma coisa: pare, explique ao dono em uma frase e proponha uma alternativa
   (pular aquela parte, ou ele fazer um passo na TV), em vez de insistir.
6. Anote cada adaptação em `melhorias-para-a-skill.md` na pasta de trabalho: o que falhou, a mensagem de erro, o
   modelo da TV, o sistema do computador e o que resolveu. Ao terminar, diga ao dono que ele pode mandar esse arquivo
   para quem passou a skill, para ela ficar melhor.

Coisas já conhecidas:
- **Mac**: o primeiro `python3` ou `git` pode abrir o pedido de instalar as "ferramentas de linha de comando": aceite
  e repita. O Python do sistema (Homebrew) recusa `pip install` fora de um ambiente: use o venv da etapa 0.
  `platform-tools` baixado pelo navegador pode ser bloqueado pelo Gatekeeper:
  `xattr -dr com.apple.quarantine ~/TV-TCL/platform-tools` (baixado com `curl` não é).
- **Windows**: no PowerShell, um `$` dentro de texto entre aspas duplas vira variável; use aspas simples.
- **Nome do menu** na TV: "Depuração USB", "Depuração ADB", "Depuração pela rede" ou só "Depuração sem fio" (pareamento
  com código, etapa 1). Sem nenhuma dessas, algumas TCL só liberam com um cabo USB-A/USB-A ligado ao computador uma
  vez, seguido de `adb tcpip 5555`. Notas por modelo: `docs/devices/` em https://github.com/pengchujin/aerial-tv
- **Pacotes**: os nomes mudam entre modelos (Realtek usa `com.realtek.*` e `com.tcl.ui_mediaCenter`; MediaTek usa
  `com.mediatek.*`). Algumas ferramentas confundem o player USB da MediaTek (`com.mediatek.wwtv.mediaplayer`) com
  entrada de TV; ele não é.
- **Página do Aerial** não responde: o Aerial precisa estar aberto (aperte Home) e a TV e o computador na mesma rede.
  O IP da TV pode mudar quando ela reinicia: rode `achar-tv.py` de novo.

## Desfazer

| O quê | Como |
|---|---|
| Um app desativado | `adb shell pm enable <pacote>` |
| Toda a limpeza | `pm enable` para cada linha de `aplicado-*.txt` |
| Tela inicial Aerial | `adb uninstall app.orchard.tv` |
| Nome da TV | `settings put global device_name '<nome antigo do backup>'` |
| Apps removidos | baixar de novo pela Play Store |

## Problemas conhecidos

| Sintoma | Causa e saída |
|---|---|
| `adb connect` recusado depois de um reinício | A TCL desligou a depuração. Religar na TV (etapa 1). |
| `unauthorized` | O aviso "Permitir depuração?" está na tela esperando, ou a autorização venceu (7 dias). |
| `failed to authenticate` | Mesmo caso: aceitar o aviso na TV, com "Sempre permitir". |
| `INSTALL_FAILED_USER_RESTRICTED` | `adb shell settings put global verifier_verify_adb_installs 0` e instalar de novo. |
| Chromecast sumiu | Alguém desativou setupwraith ou mediashell: `pm enable` neles. |
| Home volta para o Google TV | O serviço HomeGuardService saiu da lista de acessibilidade: ver etapa 6. |
| Um app sumiu da tela inicial | Foi desativado na limpeza: `pm enable` no pacote dele. |
