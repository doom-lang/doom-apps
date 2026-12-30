# Pulse

<p>
  <a href="https://github.com/AnahatM/doom"><img src="https://raw.githubusercontent.com/AnahatM/doom/main/docs/assets/judged.svg" alt="Judged by Doom" height="20" /></a>
  <img src="https://img.shields.io/badge/may_touch-three_servers-b4ff00?style=flat-square&labelColor=04140b" alt="May touch three servers" />
</p>

**Are my sites up, and do they still say what they should?** For a build server, after each deployment. Pulse looks at all of them and
ends with exit code 3 if one is down or wrong, so that the build stops too.

<img src="../art/pulse-run.svg" alt="Two runs of Pulse: all sites up, and one that is wrong and ends with exit code 3" width="100%" />

In the second run, Pulse was told to expect another word on the page of GitHub.

## How it works

<img src="../art/pulse.svg" alt="How a run of Pulse goes, and the six places where Doom steps in" width="100%" />

## Where Doom steps in

| The line in the source | In another language | In Doom | Rule |
| --- | --- | --- | --- |
| `http.try_get("https://github.com/about")` | An address from outside lets a stranger look into your own network | The address stands in the source, and nothing else can pick the server | [B020](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b020) |
| `needs net("https://github.com")` | Any line of any library may call any server | Three servers, and every other one does not compile | [B011](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b011) |
| `none => print("DOWN  {site}\tno answer")` | An exception that nobody caught, or one that somebody caught and forgot | A `match` without the case `none` does not compile | [B001](https://github.com/AnahatM/doom/blob/main/docs/errors.md#b001) |
| `requires list.contains(sites(), site)` | A name that nobody planned for gets the wrong page | The function does not begin | [R042](https://github.com/AnahatM/doom/blob/main/docs/errors.md#r042) |
| `requires down == 0` | The script prints an error and ends with 0, and the build goes on | The program ends with exit code 3 | [R042](https://github.com/AnahatM/doom/blob/main/docs/errors.md#r042) |

## Try to break it

Give it a server of your choice, here the one where clouds keep their keys:

```console
$ doom run pulse.doomed --input site=http://169.254.169.254/
WRONG http://169.254.169.254/	no site has this name
DOOMED[R042]: a function was called in a way that its contract forbids (execution stopped, fail-closed)
```

Now be the careless programmer. In line 16 of `src/main.doom`, ask for `input("url")` instead of `"https://github.com/about"`:

```console
$ doom build
src/main.doom:16: error[B020]: http.try_get() needs its URL as literal text, so that nothing else picks the server
build refused: no artifact was produced
```

Or for a server that is not on the list, `"https://example.com/"`:

```console
$ doom build
src/main.doom:16: error[B011]: https://example.com is not listed in 'needs net(...)'
build refused: no artifact was produced
```

## Run it

```sh
doom build
doom run pulse.doomed                        # all of them
doom run pulse.doomed --input site=github    # one of them
```

To watch your own sites, change them in [`src/main.doom`](src/main.doom) and in the [`Doomfile`](Doomfile). One of the two alone is not enough,
and that is the point: whoever reviews the `Doomfile` sees every server that this program can ever talk to.

`doom run pulse.doomed --audit` writes down where it went:

```console
$ doom run pulse.doomed --audit --input site=github
up    github	243 ms
all up
audit {"bytes":0,"event":"http.send","keys":[],"method":"GET","origin":"https://github.com"}
audit {"address":"140.82.112.3","bytes":259707,"event":"http.reply","status":200}
```

## Its Doomfile

```toml
[grants]
net = ["https://github.com", "https://rust-lang.org", "https://www.anahatmudgal.com"]
```

| | |
| --- | --- |
| `net` | three servers, only with HTTPS |

No port, no files, no database, no programs, no secrets. It does not need the kit either, because it has no pages.

[All five apps](../README.md) · [Doom](https://github.com/AnahatM/doom) · [Every error code](https://github.com/AnahatM/doom/blob/main/docs/errors.md)
