#!/usr/bin/env python3
"""Atualiza updates/<pasta>/latest.json a partir dos .geode da pasta.

E isso que faz o mod se atualizar sozinho nos jogadores: o GeoBR le o
latest.json uma vez por sessao e so baixa o .geode quando a versao listada e
maior que a instalada e o SHA-256 bate com o arquivo baixado.

Para cada .geode da pasta: le o mod.json de dentro (id, nome, versao, versao
do GD), calcula o SHA-256 e escreve tudo no latest.json. Se existir
<pasta>/notas.txt, o texto dele vira as notas da atualizacao.

Uso (na raiz do repositorio): python3 tools/atualizar_latest.py updates/gd2209
                              python3 tools/atualizar_latest.py updates
"""
import hashlib
import json
import os
import pathlib
import sys
import zipfile

# Repositorio publico de atualizacoes (no GitHub Actions: o proprio repositorio,
# entao continua certo se ele for renomeado).
REPO = os.environ.get("GITHUB_REPOSITORY") or "LZDLabs/GeoBR-updates-"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/"
# Versao do GD de cada pasta: um .geode de outra versao nunca entra na lista.
EXPECTED_GD = {"gd2209": "2.2091", "updates": "2.2081"}
PLATFORMS = {"android64": ".android64.so", "win": ".dll"}


def fail(message):
    print("ERRO:", message)
    sys.exit(1)


def main():
    folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "updates/gd2209")
    if not folder.is_dir():
        fail(f"pasta {folder} nao existe")
    rel = pathlib.Path(os.path.relpath(folder.resolve(), pathlib.Path.cwd().resolve()))
    manifest_path = folder / "latest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"format": 1, "notes": "", "packages": []}
    packages = manifest.setdefault("packages", [])
    by_id = {p.get("id"): p for p in packages}
    expected_gd = EXPECTED_GD.get(folder.name)

    for geode in sorted(folder.glob("*.geode")):
        with zipfile.ZipFile(geode) as z:
            info = json.loads(z.read("mod.json"))
            names = z.namelist()
        mod_id = info.get("id")
        version = str(info.get("version", "")).lstrip("v")
        if not mod_id or not version:
            fail(f"{geode.name}: mod.json sem id ou versao")
        gd = info.get("gd", {})
        if expected_gd:
            for platform in ("android", "win"):
                value = gd.get(platform) if isinstance(gd, dict) else gd
                if value and value != expected_gd:
                    fail(f"{geode.name} e para o GD {value}, mas {folder.name} e do GD {expected_gd}")
        sha = hashlib.sha256(geode.read_bytes()).hexdigest()
        url = RAW + (rel / geode.name).as_posix()
        files = {key: {"url": url, "sha256": sha} for key, suffix in PLATFORMS.items() if any(n.endswith(suffix) for n in names)}
        if not files:
            fail(f"{geode.name}: nenhum binario (.so / .dll) dentro do .geode")
        package = by_id.get(mod_id)
        if package is None:
            package = {"id": mod_id, "name": info.get("name", mod_id)}
            packages.append(package)
            by_id[mod_id] = package
        old = package.get("version")
        package["version"] = version
        package["files"] = files
        print(f"{mod_id}: {old} -> {version} ({', '.join(files)}) sha256 {sha}")

    notes = folder / "notas.txt"
    if notes.exists() and notes.read_text(encoding="utf-8").strip():
        manifest["notes"] = notes.read_text(encoding="utf-8").strip()
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
