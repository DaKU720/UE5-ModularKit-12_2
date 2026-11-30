# FBX pod Unreal Engine 5

Jeden plik = jeden moduł, nazwa `SM_<Moduł>.fbx`.

## Eksport z Blendera (File > Export > FBX)
- Limit to: **Selected Objects**, Object Types: tylko **Mesh** (bez kamer, świateł, empty)
- Scale **1.0**, Apply Scalings: **FBX All**, Apply Unit: włączone (Blender w metrach, Unit Scale 1.0)
- Forward **-Z**, Up **Y** (domyślne, UE samo przelicza osie)
- Geometry > Smoothing: **Face**, Apply Modifiers: włączone
- Armature: Add Leaf Bones **wyłączone**, Bake Animation **wyłączone**
- Path Mode: Strip (bez tekstur w pliku)
- Przed eksportem: obiekt w (0, 0, 0), Apply Rotation & Scale (Ctrl+A), skala 1, pivot w dolnym lewym narożniku fasady

## Import w UE5
- Import Uniform Scale **1.0** (1 m w Blenderze = 100 cm w UE)
- Normal Import Method: Import Normals
- Snapping w viewporcie: **50** (siatka 0,5 m), detale 10
