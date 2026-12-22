# UE5-ModularKit-12_2

Modularny kit w Unreal Engine 5.

## Temat projektu

**Cyberpunk Sci-Fi Slum Habitation Block**

## Zespół

- Dawid
- Maja
- Maria
- Zuza

## Referencje: checklista

- [x] Folder `References` (kategorie w prefiksach nazw plików)
- [x] Razem co najmniej 20 do 40 zdjęć `.jpg` / `.png` dobrej jakości (jest 48)
- [x] Całe budynki z zewnątrz: przód, bok, tył, narożniki (`exterior_*_front/side/back/corner`)
- [x] Okna, drzwi, dachy, obramowania, filary, schody, balkony, fundamenty
- [x] Materiały i zużycie: cegła, tynk, beton, rdza, brud, mech, zniszczenia
- [x] Screenshot folderu `References` z widocznymi zdjęciami ([`screenshots/References_folder.png`](screenshots/References_folder.png))
- [x] Plik `.txt` z kategoriami zdjęć i liczbą zdjęć w każdej (`References/kategorie.txt`)

## Pliki źródłowe

| Co | Gdzie |
|---|---|
| Referencje (zdjęcia + lista kategorii) | [`References/`](References), [`References/kategorie.txt`](References/kategorie.txt) |
| Plan modułów: board draw.io (źródło) | [`Modules plan/Modules_plan.drawio`](Modules%20plan/Modules_plan.drawio) |
| Eksport boardu: osobny PDF dla każdego modułu | [`Modules plan/moduly/`](Modules%20plan/moduly) |
| Przydział modułów | [`Modules plan/przydzial_modulow.txt`](Modules%20plan/przydzial_modulow.txt) |
| Blockouty w Blenderze (`.blend`, jeden plik na osobę) | [`blockout/`](blockout) |
| Modele do UE5 (`SM_<Moduł>.fbx`) | [`FBX/`](FBX) |

Pliki `.blend` i `.fbx` są w Git LFS: po klonie GitHub Desktop pobiera je sam (w konsoli: `git lfs pull`).
