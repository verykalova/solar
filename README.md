
# solar webapp

adviseurs kunnen inloggen, sites toevoegen, bewerken en verwijderen en de verwachtte productie van zonnepanelen zien.
Ook kunnen ze zien hoeveel de klant zelf zou gebruiken, met en zonder een batterij.


## data en api vanuit PVGIS

voor het berekenen geen gebruik gemaakt van 'optimalangles' als parameter.

aannames voor de berekeningen met de batterij: 
- de opdracht zegt niets over batterijverlies, dus aangenomen dat de batterij 
100% efficient is.
- geen maandelijkse variatie in verbruik voor simpliciteit.
- tijd shift +1, geen zomertijd.
- het verlies ('loss') ingesteld op 14%, lijkt een PVGIS standaard te zijn.
- verbruik wordt ingevuld door consultant. 1500 kWh/jaar voor een 1 persoons huis, 3100 kwh/jaar
voor een huis met 5 of meer mensen. (bron: https://www.chargee.energy/en/blog/661/average-energy-consumption-netherlands-what-is-normal )
- per uur per dag een vast gewicht gehangen aan hoeveel energie er doorheen de dag verbruikt wordt. 'S nachts weinig, piekje in de ochtend,
's middags weinig, piek 's avonds. Dan kan de gebruiker zelf het verbruik invoeren en wordt er berekend hoeveel van de opgewekte energie er wordt gebruikt
op deze site.

Op de pagina met de geschatte productie kan de hoeveelheid kWh verschillen, vanwege het gebruik van twee verschillende tools van PVGIS.

Voor de eerste geschatte productie wordt er gebruik gemaakt van PVcalc. PVcalc maakt gebruik van het gemiddelde
op de lange termijn. Voor de berekening met de batterij wordt gebruik gemaakt van seriescalc, hier is gekozen om de data van een jaar
te gebruiken, namelijk 2023. 



## run

ga naar de home directory (solar) in de terminal en doe:
```
docker build -t solar .
docker run -p 8000:8000 solar
```
Open http://localhost:8000. Data is in SQLlite in de container: (`/data/solar.db`).


## stack 
backend:
- FastAPI: requestdata wordt automatisch gevalideerd met pydantic en snel framework. Met 'Depends' zit de login-controle in een
functie. 
- SQLite: een bestand en geen aparte server. een goede optie voor test, om niet een grote database zoals bijvoorbeeld mongoDB op te zetten.
- httpx: voor het aanroepen van PVGIS.

frontend:
- React met Typescript: typen voor API-antwoorden.
- file-based Tanstack Router: elke pagina is een bestand in 'src/routes/' en de URL volgt de mappenstructuur
- Mantine: kant en klare component library, makkelijk in gebruik.

build tooling:
- Vite: snelle dev server met proxy naar backend. 
- Docker: stap 1 bouwt de frontend, stap 2 is een python image met de backend. FastAPI bedient de frontend
op een poort.
- npm: met package-lock.json en npm ci zodat elke build dezelfde versies gebruikt.

## security keuzes

- Wachtwoorden worden als scrypt hash opgeslagen in de database met een willekeurige salt per gebruiker
  (wachtwoord zelf wordt nooit opgeslagen).
- Bij inloggen wordt een willekeurige token in een cookie gezet.
In de database staat alleen de hash van de token, dus een gelekte database heeft geen bruikbare sessies.
- Cookie: HttpOnly, dus niet leesbaar vanuit JavaScript. 'SameSite=Lax', niet meegestuurd bij de meeste cross-site requests.
- CSRF: login, register en me geven een csrfToken terug. De server eist deze token
in de header 'X-CSRF-Token' bij elke POST, PUT en DELETE van een ingelogde gebruiker.
- Elke query op sites filtert op de ingelogde gebruiker.
- Inloggen: bij een foute combinatie komt altijd dezelfde melding, ongeacht of het e-mailadres bestaat (alleen de reactietijd kan verschillen).
- Geen rate limiting op inloggen.
- Geen HTTPS in de container.






