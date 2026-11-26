# Página de configuração do Aerial (para quando o script não servir)

O Aerial serve, enquanto está aberto, uma página na rede: `http://<IP da TV>:8790/<código>/`. O código tem 8 letras,
fica só dentro do Aerial e aparece embaixo do QR code em Central de Controle → Personalizar. Tudo abaixo é relativo a
`http://<IP>:8790/<código>`. As respostas são JSON. Formulários: `application/x-www-form-urlencoded`.

| Método e caminho | Campos | O que faz |
|---|---|---|
| `GET /api/state` | | Estado: `layout.home` (blocos da tela inicial: `kind` app/folder, `key`, `label`, `id` nas pastas), `layout.folders` (id da pasta → lista de apps), `wallpapers` (as fotos têm `id` começando com `photo:`) |
| `POST /api/layout` | `op=folder`, `key=<app>`, `folder=<id>` | Põe o app na pasta. Com `folder=` vazio, cria uma pasta nova com ele (o id novo aparece em `layout.folders`) |
| `POST /api/layout` | `op=move`, `key=<app ou pasta>`, `target=<key>` | Move o bloco para a posição do `target` |
| `POST /api/folder/name` | `id`, `name` | Renomeia a pasta |
| `POST /api/upload` | multipart, campos `photo`, `photo1`, `photo2`... | Envia fotos (mande de 6 em 6). Responde `added` |
| `POST /api/delete` | `id=photo:...` | Apaga uma foto |
| `POST /api/wallpaper` | `id=photos:rotate` | Papel de parede: minhas fotos, trocando sozinho |
| `POST /api/screensaver` | `mode=photos` | Descanso de tela com as fotos |
| `POST /api/setting` | `key=screensaverClock`, `on=1` | Hora no descanso de tela |

## Pelo ADB (sem a página)

O Aerial aceita opções por broadcast, só do ADB:
```
adb shell am broadcast -a app.orchard.tv.CONFIG -n app.orchard.tv/.guard.ConfigReceiver --ez <opção> true
```
Opções úteis: `own_screensaver` (o Aerial fica como descanso de tela do sistema), `guard_off_in_standby` (para TVs
que não acordam com o Home Guard ligado), `keep_adb` (o Aerial religa a depuração quando a TV a desliga; só com o OK
do dono, porque deixa a TV aberta na rede), `one_row_home`, `large_clock`, `--ei home_columns 6`.

O código-fonte e a documentação original (em chinês, com notas por marca de TV em `docs/devices/` e o guia para
agentes em `site/agent.md`): https://github.com/pengchujin/aerial-tv
