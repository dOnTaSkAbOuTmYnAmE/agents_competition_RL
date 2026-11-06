# Środowisko rywalizacji agentów AI uczonych przez wzmacnianie

## Streszczenie projektu
Celem projektu jest stworzenie środowiska do rywalizacji agentów
sterowanych przez sieci neuronowe, które uczą się podejmowania decyzji z
wykorzystaniem uczenia przez wzmacnianie (reinforcement learning).
System umożliwi zarówno samodzielne rozgrywki pomiędzy agentami, jak i
lokalną grę z udziałem graczy sterujących postaciami za pomocą
klawiatury. Rozgrywki będą źródłem danych, które można wykorzystać do
trenowania, testowania i porównywania modeli.

W ramach projektu powstaną również gotowe, wcześniej wytrenowane agenty
o zróżnicowanym poziomie umiejętności. Użytkownik będzie mógł wybrać
przeciwników odpowiednich do swoich preferencji, a także obserwować
zachowanie agentów uczonych na różnych etapach treningu.

## Główne założenia
- Agenci oparci na sieciach neuronowych - sterowanie postaciami
  będzie realizowane przez modele uczone metodami uczenia przez
  wzmacnianie.
- Dwa sposoby rozgrywki  mecze pomiędzy agentami oraz lokalna
  gra z udziałem człowieka sterującego klawiaturą.
- Gromadzenie danych - przebieg rozgrywek będzie rejestrowany w
  celu tworzenia danych treningowych i ewaluacyjnych.
- Gotowe poziomy trudności - dostępne będą wcześniej wytrenowane
  boty o różnym poziomie skuteczności.
- Kilka wariantów rywalizacji - środowisko udostępni trzy tryby
  gry o odmiennych celach i zasadach punktacji.

## Tryby gry
### 1. Deathmatch - rywalizacja punktowa
Drużyny zdobywają punkty za skuteczne wyeliminowanie postaci
przeciwnika. Zwycięża drużyna, która jako pierwsza osiągnie ustalony
limit punktów. Tryb ten pozwoli badać strategie bezpośredniej
rywalizacji, poruszania się po mapie i współpracy zespołowej.

### 2. Kontrola punktu
Na mapie znajduje się punkt kontrolny, którego utrzymanie zapewnia
drużynie punkty. Punkty są naliczane, gdy w obszarze kontrolnym znajdują
się wyłącznie członkowie jednej drużyny. Obecność obu drużyn w tym
obszarze wstrzymuje naliczanie punktów. Wygrywa drużyna, która osiągnie
ustalony wynik lub uzyska przewagę zgodnie z przyjętymi zasadami.

### 3. Capture the Flag - przejęcie flagi
Każda drużyna dysponuje własną flagą. Zadaniem zespołu jest przejęcie
flagi przeciwnika i jednoczesne zabezpieczenie swojej. Tryb ten premiuje
planowanie, koordynację działań, obronę oraz podejmowanie decyzji w
zmieniającej się sytuacji na mapie. Jeżeli członek przenoszący flagę zostanie wyeliminowany, zostaje ona upuszczona na miejscu w którym się znajdował i może ona zostać podniesiona ponownie przez innych członków drużyny. Jeżeli flaga nie zostanie podniesiona przez określony czas, wraca ona na miejsce początkowe.

## Mechanika rozgrywki
Postacie będą dysponowały ograniczonym poziomem punktów wytrzymałości oraz wyposażeniem umożliwiającym prowadzenie ataków na dystans. Po
utracie wszystkich punktów wytrzymałości postać zostanie czasowo
wyłączona z rozgrywki, a po upływie ustalonego czasu odrodzenia powróci do gry w wyznaczonym punkcie startowym.

Takie rozwiązanie pozwoli zachować ciągłość meczów i umożliwić
porównywanie strategii w powtarzalnych warunkach.

W przypadku trybów z dodatkowymi celami, jak Kontrola punktu lub Przejęcie flagi, interakcja z nimi przebiega przez zbliżenie się w określony zakres.

## Uczenie i zbieranie danych
Środowisko będzie wspierało trening agentów poprzez rozgrywki prowadzone
automatycznie przez boty. Dodatkowo możliwe będzie rozgrywanie meczów
przez człowieka i agentów, co pozwoli rejestrować dane z interakcji
człowiek - AI.

W zależności od przyjętej architektury, zapisywane dane mogą obejmować
między innymi:
- obserwacje dostępne agentowi w danym kroku,
- podejmowane akcje,
- nagrody przyznawane przez funkcję nagrody,
- wynik meczu i przebieg rozgrywki,
- statystyki drużyn oraz poszczególnych agentów.
Dane te będą mogły służyć do analizy zachowania modeli, oceny postępów
treningu i porównywania różnych konfiguracji. Szczegółowy zakres
rejestrowanych informacji oraz sposób ich wykorzystania zostaną
określone na etapie projektowania systemu.


## Zakres projektu
Wstępny zakres prac obejmuje:
1. Opracowanie środowiska rozgrywki oraz podstawowych zasad symulacji.
2. Implementację trzech trybów gry: rywalizacji punktowej, kontroli
   punktu i przejęcia flagi.
3. Dodanie sterowania postacią za pomocą klawiatury oraz interfejsu dla
   agentów AI.
4. Przygotowanie mechanizmów rejestrowania przebiegu meczów i danych
   treningowych.
5. Integrację metod uczenia przez wzmacnianie z agentami sterującymi
   postaciami.
6. Wytrenowanie i udostępnienie botów o różnych poziomach umiejętności.
7. Przygotowanie sposobu porównywania skuteczności agentów i oceny ich
   postępów.


## Oczekiwane rezultaty
Rezultatem projektu będzie działające, rozszerzalne środowisko do
eksperymentów z agentami uczonymi przez wzmacnianie. Umożliwi ono
prowadzenie automatycznych rozgrywek, udział człowieka w lokalnej grze,
gromadzenie danych oraz testowanie agentów o różnym poziomie
zaawansowania.

Projekt może stanowić praktyczną platformę do badania sposobów uczenia
strategii, wpływu funkcji nagrody i parametrów treningu na zachowanie
agentów, a także współpracy i rywalizacji w środowisku wieloagentowym.


## Możliwe kierunki dalszego rozwoju
- Dodanie kolejnych map, zasad i wariantów rozgrywki.
- Porównywanie różnych algorytmów uczenia przez wzmacnianie.
- Analiza współpracy agentów w obrębie jednej drużyny.
- Wizualizacja statystyk i postępów treningu.
- Możliwość odtwarzania zapisanych meczów oraz analizowania decyzji
  agentów.