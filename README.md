<div align="center">

# Parallel Computing, step by step

**A free video course on parallel computing, OpenMP and MPI: 10 lectures, 91 chapters, 9 hours.**

[**Open the site**](https://parallel-computing-course.netlify.app)

![Python](https://img.shields.io/badge/Python-static_site_generator-6FA2E8?style=flat-square&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-no_framework-E8B23A?style=flat-square&logo=javascript&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-hand_written-B79BDE?style=flat-square)
![Three.js](https://img.shields.io/badge/Three.js-3D_scene-E0A774?style=flat-square&logo=threedotjs&logoColor=white)
![Netlify](https://img.shields.io/badge/Netlify-hosted-5FC2A6?style=flat-square&logo=netlify&logoColor=white)

<img src="docs/home.png" alt="Home page: a processor chip, torus, hypercube and compute node in 3D above a bundle of threads that forks and joins" width="860">

</div>

The home page is one continuous 3D scene built from the models in the videos: a processor chip, a torus, a hypercube and a compute node, turning slowly above threads that fork and join. Each one opens the chapter that explains it.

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

### Read it like a textbook

Chapters are gaining a written version below the video, with derivations, graphs, diagrams, measured results and exercises. Most headings link back to the matching moment in the video. Lectures 1 to 9 are written so far, 83 chapters. A good one to start with is [Amdahl's Law](https://parallel-computing-course.netlify.app/lecture-1/7-amdahl/#read).

<div align="center"><img src="docs/textbook.png" alt="The written Amdahl's Law chapter, with a graph of speedup against the number of cores" width="820"></div>

### On a phone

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
- **Maths and graphs without scripts.** KaTeX formulas and SVG charts are drawn when the site is built, and every graph has a table of its numbers.
- **Fast by default.** Pages are static, images are WebP, and only changed images are converted again.
- **A light 3D scene.** Repeated shapes share draw calls, drawing pauses when the scene is off screen, and visitors who prefer reduced motion get a still view.
- **Private until you press play.** YouTube isn't contacted before that. Google Analytics is optional, and loads only after a visitor agrees. A content security policy limits which outside scripts can run.
- **Works without JavaScript.** Every page can still be read, and the play button becomes a link to YouTube.

| Path | What it is |
|---|---|
| [`build.py`](build.py) | The site generator |
| [`book.py`](book.py), [`book/`](book) | The textbook renderer and the written chapters |
| [`figures.py`](figures.py), [`drawings/`](drawings) | Draw the textbook's diagrams |
| [`preview.py`](preview.py) | Checks a lecture's written chapters and photographs every figure |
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
3D rendering: [three.js](https://threejs.org) (MIT). Maths: [KaTeX](https://katex.org) (MIT).
Fonts: Montserrat, JetBrains Mono and Source Serif 4, under the licences in [`dist/fonts`](dist/fonts).
