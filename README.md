# Personalizar TV TCL com o Claude Code

Deixa uma TV **TCL com Google TV** mais leve e do seu jeito, pelo computador (Mac ou Windows), só conversando com o
[Claude Code](https://claude.com/claude-code). Você escolhe; ele faz.

## Como usar

Abra o Claude Code e cole esta mensagem:

> Baixe https://github.com/OpsSeletoTiago/personalizar-tv-tcl e siga a skill tv-tcl de lá para personalizar minha TV TCL.

Daí em diante é conversa. Ele vai pedir para você:
- deixar o computador e a TV **no mesmo Wi-Fi**;
- ligar a **depuração** na TV e aceitar um aviso na tela (ele explica onde fica, passo a passo);
- **escolher** os apps que quer manter ou tirar, e se quer uma tela inicial nova.

## O que dá para fazer

- **Backup** completo da TV antes de qualquer mudança.
- **Deixar a TV leve**: desativar propaganda, rastreio e apps que vieram na TV e você não usa. É reversível.
- **Remover apps** que você instalou e não quer mais (só os que você disser).
- **Trocar o nome** da TV (aparece no Chromecast e no Bluetooth).
- **Tela inicial no estilo Apple TV, em português**: pastas, fileira de favoritos e efeito de zoom ao abrir apps.
- **Porta-retrato**: fotos da família como papel de parede (trocando a cada 15 minutos) e descanso de tela com a hora.

## Segurança

- Nada é apagado do sistema: os apps da TV são **desativados** e voltam com um comando.
- O que mantém **Chromecast, Wi-Fi, HDMI e atualizações** nunca é tocado.
- Ele pergunta antes de remover um app seu ou de reiniciar a TV.
- No fim, ele pede para você **desligar a depuração** na TV.

---

## Para o Claude Code

Se o usuário te mandou este link:
1. Clone o repositório (`git clone https://github.com/OpsSeletoTiago/personalizar-tv-tcl.git`) dentro da pasta de
   trabalho `~/TV-TCL` (Mac) ou `%USERPROFILE%\TV-TCL` (Windows). Sem git: baixe
   `https://github.com/OpsSeletoTiago/personalizar-tv-tcl/archive/refs/heads/main.zip` e extraia.
2. Leia `.claude/skills/tv-tcl/SKILL.md` e siga-o desde a etapa 0. A pasta da skill (`<skill>` no texto) é
   `<repositório>/.claude/skills/tv-tcl`.

Aberto o Claude Code dentro da pasta do repositório, a skill aparece sozinha como `tv-tcl`.

## Créditos

A tela inicial é o [Aerial](https://github.com/pengchujin/aerial-tv) (licença MIT), traduzido para o português e
com ajustes descritos em `.claude/skills/tv-tcl/apk/SOBRE.md`.
