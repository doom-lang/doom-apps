# Skies

<p>
  <a href="https://github.com/doom-lang/doom"><img src="https://raw.githubusercontent.com/doom-lang/doom/main/docs/assets/judged.svg" alt="Judged by Doom" height="20" /></a>
  <img src="https://img.shields.io/badge/may_touch-two_servers,_pictures/,_port_8083-b4ff00?style=flat-square&labelColor=04140b" alt="May touch two servers, the folder pictures/ and port 8083" />
</p>

**The weather now, in the next 24 hours and in the next seven days, for any city.** Skies asks one public service where the city is, and a
second one for the forecast. Both are strangers, like everybody who types a city, and either may be down.

<img src="../screenshots/skies.png" alt="Lisbon: the temperature now in front of the colour of the sky, and a curve for the next 24 hours" width="100%" />

## How it works

<img src="../art/skies.svg" alt="How a question travels through Skies, and the six places where Doom steps in" width="100%" />

## Where Doom steps in

| The line in the source | In another language | In Doom | Rule |
| --- | --- | --- | --- |
| `let city = ui.value(form, "city")` | Nothing was typed, or a novel, and the program works with it | The form checks its own fields, and says beside each what is wrong | [B040](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b040) |
| `api.open-meteo.com/v1/search?name={city}&count=5` | `Lisbon&count=100` adds a parameter of the visitor | Percent-encoded. What is typed stays inside the name | [B020](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b020) |
| `net("https://geocoding-api.open-meteo.com")` | A changed address sends the visitors to another server | Two servers. Every other one does not compile | [B011](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b011) |
| `json.read[Forecast](answer.body)` | A field is missing, and the page is an error | What does not fit is `none`, and the page says so | [B040](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b040) |
| `return match sky { Clear => "Clear",` | A new kind of weather, and the page has a hole | A kind without a word or without a picture does not compile | [B040](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b040) |
| `return file("pictures/{name}")` | `../Doomfile` | Nothing leads out of the folder, and only pictures and other harmless kinds of file are sent | [R021](https://github.com/doom-lang/doom/blob/main/docs/errors.md#r021) |

## Try to break it

Leave the folder of the pictures, in two ways, and ask for a page in it:

```console
$ curl -s --path-as-is http://localhost:8083/pictures/../Doomfile
400 Bad Request
$ curl -s http://localhost:8083/pictures/..%2FDoomfile
400 Bad Request
$ curl -s http://localhost:8083/pictures/report.html
404 Not Found
```

Ask for a city that is a script, or for one with a parameter of your own:

```console
$ curl -s "http://localhost:8083/?city=%3Cscript%3Esteal()%3C/script%3E" | grep -o 'value="&lt[^"]*"'
value="&lt;script&gt;steal()&lt;/script&gt;"
$ curl -s "http://localhost:8083/?city=Lisbon%26count%3D100" | grep -o "<h1>.*</h1>"
<h1>Not found</h1>
```

No city is called `Lisbon&count=100`, and that is what the service was asked for. On Windows, type `curl.exe` instead of `curl`, or use Git Bash.

Now be the careless programmer, and take the forecast from `https://evil.example` in line 38 of `src/weather.doom`:

```console
$ doom build
src/weather.doom:38: error[B011]: https://evil.example is not listed in 'needs net(...)'; write net("https://evil.example")
build refused: no artifact was produced
```

## Run it

```sh
doom build
doom run skies.doomed
```

Open <http://localhost:8083/>. It needs no key and no account. There is more than one Springfield, so the page offers the others as well.

<p>
  <img src="../screenshots/skies-home.png" alt="The first page, which asks for a city" width="49%" />
  <img src="../screenshots/skies-night.png" alt="Lisbon in dark colours" width="49%" />
</p>

It is dark for whoever has a dark computer. Pull the plug, and it goes on: the page says that there is no such city, or that the
service does not answer.

If the port is taken, [choose another one](../README.md#if-a-port-is-taken).

Test it with `doom test`. A test reaches no server, so it works on a train as well.

## Its Doomfile

```toml
[grants]
"http.serve" = ["8083"]
net = ["https://geocoding-api.open-meteo.com", "https://api.open-meteo.com"]
"fs.read" = ["pictures/"]
```

| | |
| --- | --- |
| `"http.serve" = ["8083"]` | one port, on this computer only unless you say otherwise |
| `net` | two servers, only with HTTPS |
| `"fs.read" = ["pictures/"]` | one folder to read |
| `[dependencies.ui]` | the [library for pages](https://github.com/doom-lang/doom/blob/main/docs/ui.md) that comes with Doom, pinned by its hash, and with no rights at all |

No database, no programs, no secrets. It keeps nothing about its visitors.

Weather data by [Open-Meteo.com](https://open-meteo.com/).

[All five apps](../README.md) · [Doom](https://github.com/doom-lang/doom) · [Every error code](https://github.com/doom-lang/doom/blob/main/docs/errors.md)
