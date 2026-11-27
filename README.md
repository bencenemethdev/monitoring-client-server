# Számítógép-monitorozó kliens és szerver

Python-alapú, REST API-n kommunikáló monitorozó program. A kliens CPU-, memória-
és lemezhasználati adatokat gyűjt, a szerver pedig TinyDB fájlalapú NoSQL
adatbázisban tárolja és időintervallum szerint visszaadja azokat.

## Követelmények

- Python 3.12 vagy újabb
- Windows, macOS vagy Linux

Külön MongoDB- vagy Docker-telepítés nem kell. A TinyDB a szerver mellett,
`data/metrics.json` fájlban tárolja az adatokat.

## Telepítés Windows PowerShellben

A projekt gyökérmappájából futtasd:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Ha a PowerShell nem engedi aktiválni a környezetet, ugyanebben a terminálban
használhatod a venv Pythonját közvetlenül:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## A szerver indítása

A projekt gyökérmappájában:

```powershell
python -m uvicorn server.app:app --reload
```

Az API alapértelmezés szerint a `http://127.0.0.1:8000` címen érhető el.
Interaktív dokumentáció: `http://127.0.0.1:8000/docs`.

Az adatbázis alapértelmezett helye `data/metrics.json`. Más fájl is megadható
a `METRICS_DB_PATH` környezeti változóval.

## A kliens indítása

Új terminálban, szintén a projekt gyökérmappájából:

```powershell
python -m client.cli run
```

A kliens azonnal küld egy mérést, majd percenként ismétli azt. Leállítás:
`Ctrl+C`. Egyetlen mérés küldéséhez:

```powershell
python -m client.cli run --once
```

Másik szervercím és mérési időköz megadható például így:

```powershell
python -m client.cli run --server-url http://127.0.0.1:8000 --interval-seconds 60
```

## Korábbi adatok lekérdezése

Az időpontok ISO 8601 formátumúak, és időzónát kell tartalmazniuk:

```powershell
python -m client.cli query --start-time 2026-11-27T00:00:00+01:00 --end-time 2026-11-28T00:00:00+01:00
```

Az API végpontok:

- `GET /api/health` — állapotellenőrzés
- `POST /api/metrics` — egy mérési rekord fogadása
- `GET /api/metrics?start_time=...&end_time=...` — rekordok lekérdezése

Az API időintervallum-végpontja bármelyik határ nélkül is használható, ha csak
az egyik időbeli korlát szükséges. A kliens `query` parancsa mindkét határt kéri.

## Tesztek futtatása

```powershell
python -m pytest
```

## Jenkins CI

A projekt gyökerében található `Jenkinsfile` Jenkins Pipeline jobként futtatja a
teszteket. A Jenkins agentnek Python 3.12+ verzióval és interneteléréssel kell
rendelkeznie a függőségek telepítéséhez. Linux agenten `python3`, Windows
agenteen a `py -3.13` parancsot használja.

Jenkinsben hozz létre egy **Pipeline** jobot, válaszd a **Pipeline script from
SCM** lehetőséget, add meg a Git repository URL-jét
(`https://github.com/bencenemethdev/monitoring-client-server.git`), a `main`
branch-et és a `Jenkinsfile` script path-ot. Ezután a **Build Now** elindítja a
függőségek telepítését és a teszteket. A sikeres build eredményoldalán található
URL a job/build ellenőrzésére használható.

## GitHub

A `.gitignore` kizárja a virtuális környezetet, a helyi adatbázist, a gyorsítótárat
és a titkos `.env` fájlokat. A feltöltés előtt ellenőrizd a VS Code Source Control
nézetében, hogy csak a forráskód, a tesztek és a dokumentáció kerülnek a commitba.
