<div align="center">

# Parallel Computing, step by step

**A free video course on parallel computing, OpenMP and MPI: 10 lectures, 91 chapters, 9 hours.**

[**Open the site**](https://parallel-computing-course.netlify.app)

![Python](https://img.shields.io/badge/Python-static_site_generator-6FA2E8?style=flat-square&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-no_framework-E8B23A?style=flat-square&logo=javascript&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-hand_written-B79BDE?style=flat-square)
![Netlify](https://img.shields.io/badge/Netlify-hosted-5FC2A6?style=flat-square&logo=netlify&logoColor=white)

<img src="docs/home.png" alt="Home page: ten horizontal lanes, one per lecture, split into coloured blocks for the chapters" width="860">

</div>

The home page draws the course like a thread trace. Each lane is a lecture, and each block is a chapter as wide as its running time.

## How it works

Pick a section and the video jumps to it. The list follows along as the video plays.

<div align="center"><img src="docs/player.gif" alt="Clicking a section starts the video there; clicking another jumps ahead" width="820"></div>

| Find a topic | See a whole lecture |
|---|---|
| <img src="docs/search.png" alt="Searching for race narrows the course to nine chapters"> | <img src="docs/lecture.png" alt="Lecture 8 page with chapter thumbnails"> |
| Search covers chapter titles and the sections inside each video. | Thumbnails, a one-page mind map and a printable cheat sheet. |

Every chapter page has:

- the video, with clickable sections
- revision questions, each with a button that jumps to its answer
- a revision card, a full transcript, and the machine and measurements behind the results
- a watched mark and resume position, kept in the visitor's browser with no account

<div align="center"><img src="docs/phone.png" alt="Home, lecture and chapter pages on a phone" width="760"></div>

## What the course covers

| Part | Lectures | Topics |
|---|---|---|
| **Foundations** | 1–3 | Memory wall, Flynn's taxonomy, Amdahl and Gustafson, PRAM, network topologies, race conditions |
| **OpenMP** | 4–6 | Fork-join, data clauses, false sharing, scheduling, reductions, tasks |
| **MPI** | 7–10 | Send and receive, deadlock, collectives, parallel sorting, derived datatypes, communicators |

## Under the hood

```mermaid
flowchart LR
    A[Lecture files<br>titles, links, timestamps] --> B[build.py]
    C[Captions] --> B
    D[Thumbnails, cards,<br>mind maps] --> B
    B --> E[dist/<br>103 static pages]
    E --> F[check.py]
    F --> G[Netlify]
```

- **Generated, not hand-edited.** One Python script turns the production files into the whole site.
- **Bad data stops the build.** Missing sections, duplicate videos, out-of-order timestamps or an empty transcript fail before anything is written.
- **Fast by default.** Pages are static, images are WebP, and only changed images are converted again.
- **Private until you press play.** YouTube isn't contacted before that, and there are no analytics. A content security policy limits scripts to the site and YouTube.
- **Works without JavaScript.** Every page can still be read, and the play button becomes a link to YouTube.

| Path | What it is |
|---|---|
| [`build.py`](build.py) | The site generator |
| [`src/`](src) | Styles and browser code |
| [`check.py`](check.py) | Link and page checks |
| [`dist/`](dist) | The built site, exactly as deployed |
| [`netlify.toml`](netlify.toml) | Hosting and security headers |

## Run it

```bash
python -m http.server 8899 -d dist   # then open http://localhost:8899
python check.py
```

`build.py` needs Pillow and the lecture production files, which aren't in this repository. The built site is included so it can be viewed without them.

## Credits

Based on COMS3008A Parallel Computing (University of the Witwatersrand) lecture material. The lecturer's slides are not included.
Videos by Maduna Capital Tech, narrated with a synthetic voice. Built with help from Claude Code.
Fonts: Montserrat, JetBrains Mono and Source Serif 4, under the licences in [`dist/fonts`](dist/fonts).
