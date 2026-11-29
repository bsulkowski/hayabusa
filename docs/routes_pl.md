# Hayabusa – przykładowe trasy

*[English version](routes.md)*

Przykładowe trasy w [modelu referencyjnym](board_pl.md#model-referencyjny), sprawdzone i narysowane [skryptem](../tools/README_pl.md). Na rysunkach linia przerywana to ruch po orbicie, strzałka – ruch własny, różowa smuga – wylot plazmy z dysz przy zmianie prędkości (przeciwnie do zmiany), zielone kółko – statek na koniec rundy, a jasnoniebieskie – Ziemia w kolejnych rundach. Narożniki pierścienia 2 wypadają na nieparzystych godzinach tarczy zegara, więc położenie Ziemi podaje się jako godzinę. Pola pasa nazywa się jak przy losowaniu: 11/5 to sektor 11, pole 5. Hamowanie to zmiana prędkości o 1 przeciwnie do ruchu.

## Z Ziemi do pasa

Statek stoi na polu stacji Ziemi, a Ziemia jest w tej rundzie na godzinie 1. Cel: pole 11/5.

![Trasa z Ziemi do pola 11/5](images/route-earth-belt_pl.png)

| Runda | Początek tury | Przed ruchem | Ruch | Po ruchu | Paliwo |
|-------|---------------|--------------|------|----------|--------|
| 1 | powrót na pole Ziemi | +1 od Słońca | na pierścień 3 | – | 1 |
| 2 | ruch po orbicie o 1 pole | – | na pole 12/1 | – | 1 |
| 3 | – | – | na pole 11/5 | hamowanie, statek zadokowany | 2 |

Jedna zmiana prędkości na starcie i jedna na końcu: 3 rundy, 2 jednostki paliwa. Gdy Ziemia jest na godzinie 11, ten sam lot w tym samym czasie kosztuje 3, na godzinie 3 – 4, a przy pozostałych położeniach Ziemi trwa dłużej. Korzystne położenie wraca co 6 rund.

## Z Ziemi do pasa, szybciej

Ten sam start, ale cel dalej: pole 11/6, na zewnętrznym pierścieniu pasa. Z prędkością 1 lot trwa 4 rundy za 2 jednostki paliwa, z prędkością 2 – 3 rundy za 4.

![Trasa z Ziemi do pola 11/6 z prędkością 2](images/route-earth-belt-fast_pl.png)

| Runda | Początek tury | Przed ruchem | Ruch | Po ruchu | Paliwo |
|-------|---------------|--------------|------|----------|--------|
| 1 | powrót na pole Ziemi | +1 od Słońca | na pierścień 3 | – | 1 |
| 2 | ruch po orbicie o 1 pole | +1 od Słońca, prędkość 2 | na pole 11/5 | – | 2 |
| 3 | – | hamowanie | na pole 11/6 | hamowanie, statek zadokowany | 4 |

## Z pasa na Ziemię

Statek stoi na polu 11/5, a Ziemia jest w tej rundzie na godzinie 3 – za statkiem, i go dogania.

![Trasa z pola 11/5 na Ziemię](images/route-belt-earth_pl.png)

| Runda | Początek tury | Przed ruchem | Ruch | Po ruchu | Paliwo |
|-------|---------------|--------------|------|----------|--------|
| 1 | – | +1 do Słońca | na pole 12/1 | – | 1 |
| 2 | – | – | na pierścień 3 | – | 1 |
| 3 | ruch po orbicie o 1 pole | – | na pierścień 2, godzina 11 – pole Ziemi | hamowanie, statek zadokowany | 2 |

Gdy Ziemia jest gdzie indziej, trzeba czekać w pasie albo dopłacić paliwem. Liczba rund z czekaniem:

| Ziemia przy starcie | Za 2 jednostki | Najszybciej, do 4 jednostek |
|---------------------|----------------|-----------------------------|
| godzina 3 | 3 | 3 |
| godzina 5 | 4 | 4 |
| godzina 7 | 5 | 4 |
| godzina 9 | 6 | 5 |
| godzina 11 | 7 | 6 |
| godzina 1 | 8 | 3 |

Ziemia właśnie mija statek (godzina 1). Najtaniej trzeba by czekać 5 rund na następne okno – albo dopłacić i ją gonić:

![Pogoń za Ziemią z pola 11/5, gdy Ziemia jest na godzinie 1](images/route-belt-earth-fast_pl.png)

| Runda | Początek tury | Przed ruchem | Ruch | Po ruchu | Paliwo |
|-------|---------------|--------------|------|----------|--------|
| 1 | – | +1 do Słońca | na pole 11/2 | – | 1 |
| 2 | – | +1, skręt | na pierścień 3 | – | 2 |
| 3 | ruch po orbicie o 1 pole | – | na pierścień 2, godzina 10 | – | 2 |
| 4 | ruch po orbicie o 2 pola, na godzinę 8 | – | na pierścień 2, godzina 7 – pole Ziemi | hamowanie, statek zadokowany | 3 |

4 rundy za 3 jednostki zamiast 8 rund za 2 (za 4 jednostki – 3 rundy).

Ziemia jest daleko przed statkiem (godzina 9) i musi okrążyć Słońce. Zamiast czekać, statek wychodzi jej naprzeciw – wzdłuż pasa, pod prąd ruchu orbitalnego:

![Powrót z pola 11/5 naprzeciw Ziemi, gdy jest na godzinie 9](images/route-belt-earth-meet_pl.png)

| Runda | Początek tury | Przed ruchem | Ruch | Po ruchu | Paliwo |
|-------|---------------|--------------|------|----------|--------|
| 1 | – | +1 wzdłuż pasa, w stronę sektora 12 | na pole 12/3 | – | 1 |
| 2 | – | – | na pole 12/4 | – | 1 |
| 3 | – | +1, skręt w stronę Słońca | na pole 1/1 | – | 2 |
| 4 | – | – | na pierścień 3 | – | 2 |
| 5 | ruch po orbicie o 1 pole | – | na pierścień 2, godzina 1 – pole Ziemi | hamowanie, statek zadokowany | 3 |

5 rund za 3 jednostki – runda szybciej niż z czekaniem, za jedną jednostkę więcej.

## W pasie, dwa sektory dalej

Z pola 11/5 na pole 9/2. Pas stoi na planszy w miejscu, więc to zwykły ruch wektorowy.

![Trasa z pola 11/5 na pole 9/2](images/route-belt-near_pl.png)

| Runda | Przed ruchem | Ruch | Po ruchu | Paliwo |
|-------|--------------|------|----------|--------|
| 1 | +1 w stronę sektora 10 | na pole 11/2 | – | 1 |
| 2–4 | – | na pola 11/1, 10/2, 10/1 | – | 1 |
| 5 | – | na pole 9/2 | hamowanie, statek zadokowany | 2 |

5 rund, 2 jednostki paliwa.

## W pasie, szybciej

Z pola 11/5 na pole 8/5, dalej w tę samą stronę. Z prędkością 1 lot trwa 6 rund za 2 jednostki paliwa, z prędkością 2 – 4 rundy za 4.

![Trasa z pola 11/5 na pole 8/5 z prędkością 2](images/route-belt-near-fast_pl.png)

| Runda | Przed ruchem | Ruch | Po ruchu | Paliwo |
|-------|--------------|------|----------|--------|
| 1 | +1 w stronę sektora 10 | na pole 11/2 | – | 1 |
| 2 | +1 w tę samą stronę, prędkość 2 | na pole 10/2 | – | 2 |
| 3 | – | na pole 9/2 | – | 2 |
| 4 | hamowanie | na pole 8/5 | hamowanie, statek zadokowany | 4 |

## Na drugą stronę pasa

Z pola 11/5 na pole 5/2, po drugiej stronie Słońca. Statek spada w stronę Słońca, a pierścienie Marsa i Ziemi, które obiegają Słońce szybciej, przenoszą go na drugą stronę.

![Trasa z pola 11/5 na pole 5/2](images/route-belt-far_pl.png)

| Runda | Początek tury | Przed ruchem | Ruch | Po ruchu | Paliwo |
|-------|---------------|--------------|------|----------|--------|
| 1 | – | +1 do Słońca | na pole 12/1 | – | 1 |
| 2 | – | – | na pierścień 3 | – | 1 |
| 3 | ruch po orbicie o 1 pole | – | na pierścień 2, godzina 11 | – | 1 |
| 4 | ruch po orbicie o 2 pola, na godzinę 9 | – | na pierścień 2, godzina 8 | – | 1 |
| 5 | ruch po orbicie o 2 pola, na godzinę 6 | – | na pierścień 3 | – | 1 |
| 6 | ruch po orbicie o 1 pole | – | na pole 5/2 | hamowanie, statek zadokowany | 2 |

6 rund, 2 jednostki paliwa: jedna zmiana prędkości na starcie i jedna na końcu. Prędkość własna przez całą trasę jest ta sama – zakręt robi ruch po orbicie. Bez opuszczania pasa ta sama trasa trwa 12 rund przy 4 jednostkach paliwa, 9 przy 6 i 8 przy 8.
