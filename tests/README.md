Testy uruchom z katalogu projektu:

```bash
uv run pytest -v
```

Możesz też uruchomić jeden plik:

```bash
uv run pytest tests/test_local_storage.py -v
```

- `test_local_storage.py`: poprawna zawartość plików, osobne drużyny i składy,
  aktualizacja danych, bezpieczne nazwy i błędy zapisu.
- `test_competition_service.py`: pobieranie drużyn i tabel, parametry żądań,
  brak klucza API i kontynuowanie po błędzie jednej ligi.
- `test_competition_router.py`: walidacja danych, przekazanie ich do serwisu
  i limit jednego żądania na pięć minut dla każdego IP i endpointu.

Testy używają katalogów tymczasowych i symulowanych odpowiedzi API.
Próba prawdziwego połączenia z API powoduje niepowodzenie testu.
Fixture `mock_azure_storage` w `conftest.py` automatycznie zastępuje klienta Azure
mockiem w każdym teście. Nie tworzy prawdziwego klienta ani nie wysyła plików.
Nie potrzebujesz klucza w `.env`, logowania do Azure, działającego Uvicorna
ani czekania pięciu minut.

Żeby sprawdzić wywołanie uploadu, dodaj fixture jako argument testu:

```python
def test_upload(tmp_path, mock_azure_storage):
    storage = LocalStorage(tmp_path)
    storage.save_data({"teams": []}, "PL", 2026, type="teams")

    saved = tmp_path / "teams/PL/2026.json"
    mock_azure_storage.upload.assert_called_once_with(
        "teams/PL/2026.json", saved.read_bytes()
    )
```

`assert_called_once_with` sprawdza, czy metoda została wywołana dokładnie raz
z podaną ścieżką i bajtami. `side_effect` pozwala zasymulować błąd Azure —
przykład jest w `test_upload_failure_keeps_local_file_and_is_reported`.
