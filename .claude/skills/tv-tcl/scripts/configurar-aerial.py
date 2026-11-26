"""Configura o Aerial pela página que ele mesmo serve na rede (a mesma que o celular usa pelo QR code).

Não precisa da depuração ligada. O endereço aparece na TV em Central de Controle -> Personalizar, embaixo do QR code,
por exemplo http://192.168.0.20:8790/abcd1234

Uso:
  python -I configurar-aerial.py <endereço> --listar
      mostra os apps da tela inicial e das pastas (nome e pacote), para montar o layout
  python -I configurar-aerial.py <endereço> --layout layout.json
      cria as pastas pelo nome, põe os apps nelas e ordena a primeira fileira (ver layout-exemplo.json)
  python -I configurar-aerial.py <endereço> --fotos <pasta com .jpg> [--substituir]
      envia as fotos, usa-as como papel de parede (trocando sozinho) e como descanso de tela com hora;
      --substituir apaga antes as fotos que já estão na TV

Pode rodar de novo: pastas existentes são reaproveitadas pelo nome e fotos já enviadas não vão duas vezes.
"""
import argparse
import json
import mimetypes
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

UPLOAD_BATCH = 6
TIMEOUT_S = 60


class Aerial:
    def __init__(self, base: str):
        self.base = base.rstrip("/")

    def _send(self, req: urllib.request.Request) -> dict:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            return json.loads(r.read().decode("utf-8"))

    def state(self) -> dict:
        return self._send(urllib.request.Request(f"{self.base}/api/state"))

    def post(self, path: str, **fields: str) -> dict:
        data = urllib.parse.urlencode(fields).encode()
        return self._send(urllib.request.Request(f"{self.base}/api/{path}", data=data, method="POST"))

    def upload(self, photos: list) -> int:
        boundary = uuid.uuid4().hex
        body = bytearray()
        for i, p in enumerate(photos):
            mime = mimetypes.guess_type(p.name)[0] or "image/jpeg"
            body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo{i or ''}\"; "
                     f"filename=\"{p.name}\"\r\nContent-Type: {mime}\r\n\r\n").encode()
            body += p.read_bytes() + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(f"{self.base}/api/upload", data=bytes(body), method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        return int(self._send(req).get("added", 0))


def list_apps(api: Aerial) -> None:
    layout = api.state()["layout"]
    print("Tela inicial:")
    for tile in layout["home"]:
        kind = "pasta" if tile["kind"] == "folder" else "app"
        print(f"  [{kind}] {tile['label']}  ->  {tile['key']}")
    for folder_id, apps in layout["folders"].items():
        name = next((t["label"] for t in layout["home"] if t.get("id") == folder_id), folder_id)
        print(f"Pasta {name}:")
        for tile in apps:
            print(f"  {tile['label']}  ->  {tile['key']}")


def folder_by_name(layout: dict, name: str):
    for tile in layout["home"]:
        if tile["kind"] == "folder" and tile["label"] == name:
            return tile
    return None


def arrange_folder(api: Aerial, name: str, keys: list) -> str:
    layout = api.state()["layout"]
    present = {t["key"] for t in layout["home"]} | {t["key"] for apps in layout["folders"].values() for t in apps}
    keys = [k for k in keys if k in present]
    if not keys:
        print(f"  {name}: nenhum desses apps está nesta TV, pasta não criada")
        return ""
    folder = folder_by_name(layout, name)
    if folder is None:
        before = set(layout["folders"])
        layout = api.post("layout", op="folder", key=keys[0], folder="")["layout"]
        new_ids = set(layout["folders"]) - before
        if len(new_ids) != 1:
            raise SystemExit(f"não consegui criar a pasta {name}")
        folder_id = new_ids.pop()
        api.post("folder/name", id=folder_id, name=name)
    else:
        folder_id = folder["id"]
    inside = {t["key"] for t in api.state()["layout"]["folders"].get(folder_id, [])}
    for key in keys:
        if key not in inside:
            api.post("layout", op="folder", key=key, folder=folder_id)
    count = len(api.state()["layout"]["folders"].get(folder_id, []))
    print(f"  {name}: {count} apps")
    return folder_id


def order_home(api: Aerial, wanted: list) -> None:
    for i, key in enumerate(wanted):
        home = [t["key"] for t in api.state()["layout"]["home"]]
        if key not in home:
            continue
        if i < len(home) and home[i] != key:
            api.post("layout", op="move", key=key, target=home[i])


def apply_layout(api: Aerial, path: Path) -> None:
    spec = json.loads(path.read_text(encoding="utf-8"))
    top_row = spec.get("primeira_fileira", [])
    folders = spec.get("pastas", {})
    print("pastas:")
    folder_keys = []
    for name, keys in folders.items():
        folder_id = arrange_folder(api, name, keys)
        if folder_id:
            tile = next(t for t in api.state()["layout"]["home"] if t.get("id") == folder_id)
            folder_keys.append(tile["key"])
    order_home(api, top_row + folder_keys)
    print("Tela inicial:", " | ".join(t["label"] for t in api.state()["layout"]["home"]))


def photo_ids(state: dict) -> list:
    return [w["id"] for w in state.get("wallpapers", []) if str(w.get("id", "")).startswith("photo:")]


def send_photos(api: Aerial, folder: Path, replace: bool) -> None:
    photos = sorted(folder.glob("*.jpg"))
    if not photos:
        sys.exit(f"nenhum .jpg em {folder}")
    if replace:
        ids = photo_ids(api.state())
        for photo_id in ids:
            api.post("delete", id=photo_id)
        print(f"fotos apagadas da TV: {len(ids)}")
    on_tv = len(photo_ids(api.state()))
    print(f"fotos na TV: {on_tv}, aqui: {len(photos)}")
    if on_tv < len(photos):
        added = 0
        for start in range(0, len(photos), UPLOAD_BATCH):
            added += api.upload(photos[start:start + UPLOAD_BATCH])
            print(f"  enviadas {min(start + UPLOAD_BATCH, len(photos))}/{len(photos)}")
            time.sleep(0.5)
        print(f"fotos adicionadas: {added}")
    api.post("wallpaper", id="photos:rotate")
    api.post("screensaver", mode="photos")
    api.post("setting", key="screensaverClock", on="1")
    print("papel de parede: minhas fotos, trocando | descanso de tela: fotos com a hora")


def main() -> None:
    ap = argparse.ArgumentParser(description="Configura o Aerial pela rede.")
    ap.add_argument("endereco", help="endereço mostrado em Personalizar, ex. http://192.168.0.20:8790/abcd1234")
    ap.add_argument("--listar", action="store_true", help="mostra os apps e pastas")
    ap.add_argument("--layout", type=Path, help="arquivo JSON com primeira_fileira e pastas")
    ap.add_argument("--fotos", type=Path, help="pasta com as fotos .jpg do porta-retrato")
    ap.add_argument("--substituir", action="store_true", help="apaga as fotos da TV antes de enviar")
    args = ap.parse_args()
    if not (args.listar or args.layout or args.fotos):
        ap.error("escolha --listar, --layout ou --fotos")
    api = Aerial(args.endereco)
    if args.listar:
        list_apps(api)
    if args.fotos:
        send_photos(api, args.fotos, args.substituir)
    if args.layout:
        apply_layout(api, args.layout)


if __name__ == "__main__":
    main()
