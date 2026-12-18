<p align="center"><img src="assets/demo.gif" alt="ARA 1846 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1846 logo" width="360"></p>

# ARA 1846 — Guia de Bondes e VLT

**Intervalos, linhas históricas e o tempo real porta a porta.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1846/actions/workflows/ci.yml/badge.svg)

## O que faz

Guia linhas de bonde e VLT que você descreve: paradas, intervalo, tempo de viagem, tarifa, caráter histórico e primeira/última partida viram espera média, tempo total, partidas por hora, amplitude do serviço e nota (0–100).

- Trilhos curvos com fio aéreo no topo
- Espera média = metade do intervalo, contada com honestidade
- Linhas históricas marcadas e alertas de última partida
- Trilingual interface EN (default) / PT / ES with saved preference
- CLI + local JSON API, deterministic offline demo, chart SVG from the code itself

## Interface

![ARA 1846](assets/print.png)

## Gráfico gerado pelo próprio código

![chart](assets/grafico.svg)

## Rodar localmente

Sem dependências externas. Só biblioteca padrão. (Python 3.10+, standard library only)

```bash
./bin/ara1846 demo
./bin/ara1846 guide exemplo/lines.json
./bin/ara1846 grafico assets/grafico.svg
./bin/ara1846 serve   # http://127.0.0.1:18460
make check
```

## Demo determinística

```text
ARA 1846 — Tram and Light Rail Guide (demo, 2026-12-18)
- University Tram           81.2  23 min door-to-door · wait 4 min · €1.50 Centro → Campus Norte · 11 stops · every 8 min (7.5/h) · ride 19 min · 05:45–23:45 (18.0 h span)
- Riverside Light Rail      80.1  27 min door-to-door · wait 3 min · €1.80 Porto Alto → Parque Sul · 14 stops · every 6 min (10.0/h) · ride 24 min · 05:30–00:15 (18.8 h span)
    ! last departure before 23:00 — plan the way back
- Airport Connector         71.2  32 min door-to-door · wait 5 min · €2.20 Centro → Aeroporto · 9 stops · every 10 min (6.0/h) · ride 27 min · 05:00–23:55 (18.9 h span)
- Line 28 Hill Climb        65.6  44 min door-to-door · wait 6 min · €3.00 Baixa Velha → Mirante Alto · 24 stops · every 12 min (5.0/h) · ride 38 min · 06:00–22:30 (16.5 h span)
    ! heritage line: ride it for the street, not only the destination
    ! last departure before 23:00 — plan the way back
- Old Town Heritage Loop    60.1  40 min door-to-door · wait 9 min · €3.50 Praça Sé → Castelo · 18 stops · every 18 min (3.3/h) · ride 31 min · 07:00–21:00 (14.0 h span)
    ! heritage line: ride it for the street, not only the destination
    ! headway over 15 min — check the timetable instead of just showing up
    ! last departure before 23:00 — plan the way back
5 tram lines guided · ride first: University Tram
```

## JSON de entrada

```json
{"lines":[{"name","from","to","stops","headwayMin","rideMin","fare","heritage","first":"05:30","last":"23:45"}]}
```

See `exemplo/lines.json` for a complete fictional example (reference date 2026-12-18).

## API JSON local

- `GET /api/health` → `{"ok":true,"agente":"ara1846","porta":18460}`
- `GET /api/demo` → the deterministic demo as JSON
- `POST /api/guide` (alias `POST /api/analyze`) with the input JSON above → ranked report

## Testes

`make check` roda os testes (cálculos do núcleo, dicionários i18n com chaves idênticas em EN/PT/ES, links dos READMEs, saúde do servidor), regenera o gráfico com diff byte a byte e roda a demo e o exemplo.

## Privacidade

Roda só em `127.0.0.1:18460`. Sem chamadas de rede, sem CDN, sem telemetria; seus números nunca saem da máquina.

## Limites honestos

Guia sobre números que você fornece — sem posições ao vivo, interrupções ou tarifas oficiais. O selo histórico é seu; confira a operadora para acessibilidade e mudanças.

## Licença

MIT © 2026 allyxzs
