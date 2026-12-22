# Modules plan

Plan kitu modułowego **Cyberpunk Sci-Fi Slum Habitation Block**: siatka, lista 24 modułów i reference board.

Pliki:

- [`moduly/`](moduly): eksport boardu, **osobny PDF dla każdego modułu** (`NN_Nazwa.pdf`).
- [`Modules_plan.drawio`](Modules_plan.drawio): źródło boardu (draw.io / diagrams.net).
- `NN_Nazwa.png`: screenshot blockoutu z Blendera z refami, osobno dla każdego modułu.
- [`przydzial_modulow.txt`](przydzial_modulow.txt): kto robi które moduły. Każdy edytuje swoją sekcję sam.

Przy każdym module: wymiary, materiały, osoba, opis, zdjęcia referencyjne z czerwonymi ramkami (numer ramki = pozycja w legendzie pod zdjęciem).

## Siatka

| Parametr | Wartość |
|---|---|
| Krok siatki | 0,5 m (snapping UE5: 0,5; detale 0,1) |
| Moduł ściany | 2 m szer. x 3 m wys. |
| Kondygnacja | 3 m (2,8 m w świetle + 0,2 m stropu) |
| Pół-moduł | 1 m |
| Grubość ściany i stropu | 0,2 m (snapping 0,1) |
| Wysokości kondygnacji | 0, 3, 6, 9 m |
| Pivot | dolny lewy narożnik od strony fasady |
| Blender | Scale grid 0,5, eksport w metrach (Unit Scale 1.0) |

## Konwencje

- Nazwa meshu w UE5: `SM_<Moduł>`, np. `SM_Wall_Window`.
- Obrys modułu musi się zgadzać z wymiarami z tabeli, żeby moduły łączyły się na siatce bez szczelin.
- Elementy, które będą miały inny materiał (szkło, neon emissive), od razu jako osobna część meshu.

## Moduły

Trudne moduły oznaczone `*`. Kto robi który moduł: [przydzial_modulow.txt](przydzial_modulow.txt).

| # | Moduł | Wymiary (m) | Materiały |
|---|---|---|---|
| 01 | Wall_Solid | 2 x 0,2 x 3 | beton z plamami, tynk |
| 03 | Wall_Window* | 2 x 0,2 x 3, okno 1 x 1,5 | beton, rama metalowa, szkło |
| 04 | Wall_Door* | 2 x 0,2 x 3, drzwi 1 x 2,2 | beton, blacha drzwi, naklejki |
| 05 | Wall_Shopfront* | 2 x 0,5 x 3 | metal, szkło, roleta |
| 07 | Floor_Slab | 2 x 2 x 0,2 | beton |
| 08 | Floor_Ledge | 2 x 0,5 x 0,2 | beton z odpryskami |
| 09 | Foundation_Plinth | 2 x 0,5 x 0,5 | beton, brud |
| 10 | Roof_Parapet | 2 x 0,2 x 1 | beton, blacha |
| 11 | Roof_Corrugated* | 2 x 2, spadek 0,5 | blacha falista, rdza |
| 12 | Awning* | 2 x 1 | blacha falista, wsporniki |
| 13 | Balcony* | 2 x 1 x 1 | beton, barierka stalowa |
| 14 | Railing | 2 x 0,1 x 1 | stal, rdza |
| 15 | Stairs_Metal* | 1 x 3 x 3 | stal, kratka |
| 16 | Addon_Box* | 2 x 2 x 3 | blacha, deski, panele |
| 17 | Rooftop_Equipment* | 1 x 1 x 1,5 | blacha, rdza |
| 18 | Utility_Pole* | 0,5 x 0,5 x 8 | beton, transformator, kable |
| 19 | Neon_Vertical* | 0,5 x 0,2 x 2 | metal, neon (emissive) |
| 20 | Neon_Horizontal | 2 x 0,2 x 0,5 | metal, neon (emissive) |
| 21 | AC_Unit | 0,5 x 0,5 x 0,5 | blacha, kratka |
| 22 | Cables_Pipes | 2 x 0,2 x 3 | guma, metal |
| 23 | Vending_Machine* | 1 x 0,5 x 2 | metal, plastik, emissive |
| 24 | Props_Barrels | 0,5 x 0,5 x 1 | metal, plastik, rdza |
| 25 | Wall_Window_Small | 2 x 0,2 x 3, okno 0,4 x 0,6 | beton, rama metalowa, szkło |
| 26 | Wall_Window_Wide | 4 x 0,2 x 3, trzy okna 0,9 x 1,65 | beton, rama metalowa, szkło |

## Referencje dla każdego modułu

Moduły 01 do 24 mają na boardzie co najmniej jedno zdjęcie referencyjne z zaznaczonymi elementami do wymodelowania. Dozbierane 01.12: schody metalowe (15 Stairs_Metal) i cokół (09 Foundation_Plinth), pliki `detail_stairs_*` i `detail_foundation_*` w [`References`](../References).

## Co robi każda osoba

1. Blockout swoich modułów w Blenderze na siatce 0,5 m, obrys zgodny z tabelą.
2. Screenshot każdego modułu z Blendera (blockout + refy), zapisz jako `NN_Nazwa.png` (np. `07_Floor_Slab.png`) w folderze `Modules plan` i wypchnij.
3. Zapisz swój plik jako `blockout/Blockout_<Imię>.blend` (obiekty nazwane `SM_<Moduł>`, pivot w dolnym lewym narożniku fasady) i wypchnij go razem ze screenami.
4. Eksport każdego modułu do `FBX/SM_<Moduł>.fbx` według [`FBX/README.md`](../FBX/README.md).
5. Daj znać Dawidowi: wklei screeny w board i wyeksportuje PDF-y od nowa.
