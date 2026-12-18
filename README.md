# GeoBR - atualizacoes

Aqui ficam so os pacotes `.geode` do GeoBR e as listas que o mod le para se
atualizar sozinho. O codigo-fonte e privado.

| Pasta | Versao do GD | Lista |
|---|---|---|
| `updates/gd2209/` | 2.2091 (Geode 6) | `updates/gd2209/latest.json` |
| `updates/` | 2.2081 | `updates/latest.json` |

## Publicar uma versao nova

1. Suba o `.geode` novo na pasta certa (mesmo nome: `geobr.geobrmod.geode`).
   A versao no `mod.json` precisa ser maior que a anterior.
2. Opcional: escreva o texto da atualizacao em `notas.txt` na mesma pasta.
3. O GitHub Actions le a versao de dentro do `.geode`, calcula o SHA-256 e
   atualiza o `latest.json`. Os jogadores recebem a atualizacao na proxima vez
   que abrirem o jogo (o mod so instala se o SHA-256 bater).

D-Link (opcional): com os secrets `SUPABASE_URL` e `SUPABASE_SERVICE_KEY` em
Settings > Secrets and variables > Actions, o `.geode` do GD 2.2091 tambem vai
para o Supabase. Nenhuma chave fica nos arquivos.
