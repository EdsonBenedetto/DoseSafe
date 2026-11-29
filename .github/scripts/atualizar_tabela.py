
import csv
import json
import os
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TOKEN = os.environ["GITHUB_TOKEN"]
REPOSITORY = os.environ["GITHUB_REPOSITORY"]
EVENT_PATH = os.environ["GITHUB_EVENT_PATH"]

CSV_PATH = Path("docs/gc/tabela_mudancas.csv")

# Não alterar a estrutura da tabela existente.
COLUNAS = [
    "Data",
    "Autor",
    "Mensagem",
    "Hash",
    "Link",
    "Arquivo alterado",
    "Tipo de alteração",
]

TIPOS = {
    "added": "Criação",
    "modified": "Modificação",
    "removed": "Exclusão",
    "renamed": "Renomeação",
}


def consultar_commit(hash_commit):
    url = (
        f"https://api.github.com/repos/"
        f"{REPOSITORY}/commits/{hash_commit}"
    )

    requisicao = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )

    with urllib.request.urlopen(requisicao) as resposta:
        return json.loads(resposta.read())


def formatar_data(data_original):
    data = datetime.fromisoformat(
        data_original.replace("Z", "+00:00")
    )

    data = data.astimezone(ZoneInfo("America/Manaus"))

    return data.strftime("%Y-%m-%d %H:%M:%S %z")


def carregar_hashes_existentes():
    if not CSV_PATH.exists() or CSV_PATH.stat().st_size == 0:
        return set()

    with open(CSV_PATH, "r", newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo)

        # Impede que o script trabalhe com uma tabela de estrutura diferente.
        if leitor.fieldnames != COLUNAS:
            raise ValueError(
                "A estrutura do CSV não corresponde às sete colunas esperadas. "
                "Nenhuma alteração foi realizada."
            )

        return {
            linha["Hash"]
            for linha in leitor
            if linha.get("Hash")
        }


def processar_commit(hash_commit):
    commit = consultar_commit(hash_commit)

    dados = commit["commit"]

    data = formatar_data(dados["author"]["date"])
    autor = dados["author"]["name"]
    mensagem = dados["message"].replace("\n", " ").strip()
    link = commit["html_url"]

    arquivos = commit.get("files", [])

    registros = []

    if not arquivos:
        registros.append({
            "Data": data,
            "Autor": autor,
            "Mensagem": mensagem,
            "Hash": hash_commit,
            "Link": link,
            "Arquivo alterado": "(nenhum arquivo listado pela API)",
            "Tipo de alteração": "Sem arquivos listados",
        })

        return registros

    for arquivo in arquivos:
        status = arquivo["status"]

        if status == "renamed":
            caminho = (
                f'{arquivo["previous_filename"]} '
                f'→ {arquivo["filename"]}'
            )
        else:
            caminho = arquivo["filename"]

        registros.append({
            "Data": data,
            "Autor": autor,
            "Mensagem": mensagem,
            "Hash": hash_commit,
            "Link": link,
            "Arquivo alterado": caminho,
            "Tipo de alteração": TIPOS.get(status, status),
        })

    return registros


def main():
    with open(EVENT_PATH, "r", encoding="utf-8") as arquivo:
        evento = json.load(arquivo)

    commits = evento.get("commits", [])

    hashes = [commit["id"] for commit in commits]

    if not hashes:
        hashes = [os.environ["GITHUB_SHA"]]

    hashes_existentes = carregar_hashes_existentes()

    novos_registros = []

    for hash_commit in hashes:
        if hash_commit in hashes_existentes:
            print(f"Commit já registrado: {hash_commit}")
            continue

        registros = processar_commit(hash_commit)
        novos_registros.extend(registros)

        # Evita duplicação dentro do mesmo push.
        hashes_existentes.add(hash_commit)

    if not novos_registros:
        print("Nenhum commit novo para registrar.")
        return

    # Ordena os novos registros cronologicamente.
    novos_registros.sort(
        key=lambda registro: datetime.strptime(
            registro["Data"],
            "%Y-%m-%d %H:%M:%S %z"
        )
    )

    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

    arquivo_vazio = (
        not CSV_PATH.exists() or CSV_PATH.stat().st_size == 0
    )

    # Abre em modo append: não apaga nem reescreve os dados existentes.
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=COLUNAS
        )

        if arquivo_vazio:
            escritor.writeheader()

        escritor.writerows(novos_registros)

    print(
        f"{len(novos_registros)} novas linhas adicionadas. "
        "As colunas e os registros anteriores foram preservados."
    )


if __name__ == "__main__":
    main()
