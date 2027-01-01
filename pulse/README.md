# Pulse

<p>
  <a href="https://github.com/doom-lang/doom"><img src="https://raw.githubusercontent.com/doom-lang/doom/main/docs/assets/judged.svg" alt="Judged by Doom" height="20" /></a>
  <img src="https://img.shields.io/badge/may_touch-three_servers,_one_database-b4ff00?style=flat-square&labelColor=04140b" alt="May touch three servers and one database" />
</p>

**Are my sites up, do they still say what they should, and are they as fast as usual?** For a build server, after each deployment. Pulse
looks at all of them and ends with exit code 3 if one is down or wrong, so that the build stops too.

<img src="../art/pulse-run.svg" alt="Two runs of Pulse: all sites up, and one that is wrong and ends with exit code 3" width="100%" />

In the second run, Pulse was told to expect another word on the page of GitHub.

## How it works

<img src="../art/pulse.svg" alt="How a run of Pulse goes, and the six places where Doom steps in" width="100%" />

## Where Doom steps in

| The line in the source | In another language | In Doom | Rule |
| --- | --- | --- | --- |
| `http.try_get("https://github.com/about")` | An address from outside lets a stranger look into your own network | The address stands in the source, and nothing else can pick the server | [B020](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b020) |
| `needs db, net("https://github.com")` | Any line of any library may call any server | Three servers, and every other one does not compile | [B011](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b011) |
| `enum Site { GitHub, Rust, Portfolio }` | A fourth site is added, and nobody notices that it is never asked | A `match` without an arm for it does not compile | [B040](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b040) |
| `let answer = fetch(site) else` | An exception that nobody caught, or one that somebody caught and forgot | `fetch` gives an `Option`, and the program has to say what happens without an answer | [B040](https://github.com/doom-lang/doom/blob/main/docs/errors.md#b040) |
| `ensures list.contains(took, result)` | The usual time is an average, and one bad night moves it | What is usual is a time that was really measured, the one in the middle | [R043](https://github.com/doom-lang/doom/blob/main/docs/errors.md#r043) |
| `requires down == 0` | The script prints an error and ends with 0, and the build goes on | The program ends with exit code 3 | [R042](https://github.com/doom-lang/doom/blob/main/docs/errors.md#r042) |

## Try to break it

Ask for a site that is not on the list, or make a typing error:

```console
$ doom run pulse.doomed --db pulse.db --input site=githbu
WRONG  githbu: no site has this name
DOOMED[R042]: a function was called in a way that its contract forbids (execution stopped, fail-closed)
```

Now be the careless programmer, and let somebody choose the server. Write `http.try_get(input("url"))` in line 28 of `src/main.doom`:

```console
$ doom build
src/main.doom:28: error[B020]: http.try_get() needs its URL as literal text, so that nothing else picks the server
build refused: no artifact was produced
```

## Run it

```sh
doom build
doom run pulse.doomed --db pulse.db
```

After five looks at a site Pulse knows what is usual, and says `SLOW` if one takes more than three times as long, and half a second
longer. That does not stop the build. The database is one small file: keep it between two runs, or leave `--db` out and Pulse only looks at
whether the sites are up and right.

Put your own sites into [`src/main.doom`](src/main.doom), in `Site`, `fetch` and `expected`, and their servers into `needs` and into the
[`Doomfile`](Doomfile). The compiler names each place that you forget.

Test it with `doom test`. A test reaches no server, so it works on a train as well.

## Its Doomfile

```toml
[grants]
net = ["https://github.com", "https://rust-lang.org", "https://www.anahatmudgal.com"]
db = true
```

| | |
| --- | --- |
| `net` | three servers, only with HTTPS |
| `db = true` | its own database, for how long each look took |

No files, no port, no programs, no secrets, no libraries.

[All five apps](../README.md) · [Doom](https://github.com/doom-lang/doom) · [Every error code](https://github.com/doom-lang/doom/blob/main/docs/errors.md)
