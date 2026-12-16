# Dokumentacja SLM

1. [Protokół podziału, izolacji i oceny](information/slm-protocol.md)
2. [Analiza pilota i hipotezy do sprawdzenia](analysis/slm-benchmark.md)
3. [Manifest dowodów Report](analysis/slm-benchmark.report.json)
4. [Reguły Policy DSL](../.governance/slm.policy) i [powiązania wersji](../.governance/slm.lock.json)
5. [Wyniki GitEv i sześciu refaktoryzacji](analysis/slm-field-trials.md) · [Manifest](analysis/slm-field-trials.report.json) · [Pomiary](analysis/slm-field-trials.json)

## Sprawdzenie pojedynczej próby

Z katalogu głównego zaufanego wydania, przy użyciu Pythona 3.11 lub nowszego, uruchom poniższe polecenia.

```sh
python3 -B -m unittest discover -s operations
python3 -B operations/slm.py operations/example.json
```

Drugi przykład celowo zwraca kod 1 i `BLOCKED`. Parser nie przeszedł
testu zachowania, a integracja nie została potwierdzona. Kod 0 oznacza
`REVIEW`. Kod 2 oznacza niepoprawne dane. Żaden wynik nie udziela uprawnień.
Próba obejmuje tylko metadane. Nie przekazuj tą drogą surowej rozmowy.

## Weryfikacja całego pakietu

Przygotuj niezależnie zaufane wersje czterech pakietów z pliku zależności.
`PACKS` wskazuje ich wspólny katalog. Checker Report wymaga
[jsonschema](../operations/requirements.txt). `PILOT` wskazuje plik
`semcod/gitev/docs/slm-hints.report.json` w przypiętej rewizji GitEv.

```sh
python3 -B operations/verify.py --packs "$PACKS" --benchmark "$PILOT"
```

Bez `--benchmark` pomijane jest wyłącznie przeliczenie prób. Jeśli lokalny
checkout Policy DSL jest inny, `--policy-parser` pozwala wskazać przygotowany
przez operatora plik `tests/policy_dsl_check.py` zgodny ze skrótem.
Weryfikator korzysta z oryginalnych narzędzi, bez pobierania zależności.
W pamięci odtwarza dwa syntetyczne zdarzenia Logs i sprawdza odrzucenie
czterech niepoprawnych wariantów. Nie są to zdarzenia produkcyjne.

Weryfikuj źródła i wersje narzędzi poza ocenianym PR-em. Skróty zapisane
w samym kandydacie służą do wykrywania rozbieżności. Raport opisuje lokalną
obserwację w chwili przygotowania. Status PR i wdrożenia ustala oddzielnie
kontroler publikacji.
