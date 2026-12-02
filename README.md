# RSpice Site

This repository contains the public static website for
[rspice.app](https://rspice.app). It is deliberately separate from the
proprietary RSpice simulator and cloud-service source.

## What the site serves today

The previous marketing and documentation tree was removed. `public/` now holds
one maintenance page, served at `/` and as the `404.html` document, while the
new site is designed. It carries its own CSS inline, uses the system font
stack, and references no stylesheet, script or font file. The only asset beside
it is the Open Graph card at `public/assets/og.png`.

The page states that RSpice is pre-release software under active development
and links to the browser IDE, which is unaffected by the rebuild.

`public/releases/latest.json` is the manifest the application's update check
reads. While the download and changelog pages are gone, both of its URLs name
the site root.

## Repository boundary

This repository owns the deployable tree under `public/` and the deterministic
validation and static assembly under `tools/`.

It does **not** own the browser simulator source. The `/ide/` runtime is built
from an immutable revision of an explicitly selected RSpice repository by
`tools/deploy.py`. The local publisher overlays those generated WebAssembly
artifacts, records both source revisions, runs browser smoke tests, and pushes
the verified static tree to this repository's `production` branch.

Keeping both source revisions in one local release command prevents the website
from publishing a browser UI whose JavaScript worker and WebAssembly exports
were built from a different simulator revision.

## Validate and build

The tooling uses only the Python standard library. Python 3.10 or newer is
recommended.

Validate the editable source tree:

```shell
python tools/check_site.py --root public
```

On Windows, `py` can be used in place of `python`. Validation covers every HTML
file recursively, local links and fragments, responsive/SEO metadata,
accessibility basics, URL safety, deployment metadata, and the `/ide/` overlay
boundary.

Build a clean deployable copy in `dist/`:

```shell
python tools/build_site.py
```

Choose another repository-local output directory when needed:

```shell
python tools/build_site.py --out build/site
```

For local preview, use the preview tool to build the same artifact that
deployment consumes and disable browser caching:

```shell
python tools/serve_site.py
```

Then open `http://127.0.0.1:48917/`. Stop it with `Ctrl+C`.

The build validates `public/`, replaces the selected output with an exact copy,
and validates the resulting artifact again. It refuses destinations outside the
repository, inside `public/`, or overlapping repository metadata and tooling.

## Validation and deployment

The CI workflow runs the tooling tests, validates `public/`, builds `dist/`,
validates the resulting tree, and uploads it as the `rspice-static-site`
workflow artifact. The artifact includes dotfiles and the deployment `_headers`
file.

The IDE assembly tests copy the browser shell files from
`crates/rspice-app/web/` in an RSpice checkout. CI sparse-checks out that
directory at the revision pinned in `RSPICE_SOURCE_REVISION`; locally the tests
read `../RSpice`, or the checkout named by `RSPICE_TEST_SOURCE`. Move the pin
when RSpice changes the shell files `tools/build_simulator.py` packages.
When `JaimeHW/RSpice` is private, configure this repository's
`RSPICE_SOURCE_TOKEN` Actions secret with read-only access to that repository.

Production does not depend on CI or any paid runner. After pushing the desired
site and simulator commits, run from this repository:

```powershell
py -3 tools\deploy.py C:\path\to\RSpice
```

The simulator repository is a required positional argument; deployment never
guesses which checkout to compile. The command resolves both remote `main`
heads, checks the site out into a clean temporary worktree and the simulator
into a fixed `<repository>-deploy-source` worktree beside it (kept between
runs so Cargo reuses the crates a new commit did not change), and builds the
site and the separate UI/simulation-worker images locally. Both UI images
include the generated device catalog; only the worker image enables
`browser-worker`. Assembly preserves client-owned JavaScript and packages both
compressed modules, the loader, and the Python runtime in one
content-addressed `/ide/assets/<hash>/` directory.

Client-owned Chrome gates check JIT solver execution, actual UI startup at desktop,
portrait and compact viewport sizes, and Python breakpoint/evaluate/step
behavior under the packaged security headers. Set
`CHROME` and `CHROMEDRIVER` when those
programs are not discoverable automatically. These viewport checks do not qualify
physical tablet/touch input or the full engineering workflow. Browser evidence is
retained under the Cargo target directory. A `browser-qualification.json` receipt
binds the successful checks to every packaged IDE file and `_headers`. Publication
rejects absent/failed qualification, changed inputs, or missing runtime assets;
`--skip-headless` assembly output is for local development only.

The deployment command records a deterministic manifest and pushes
only the verified static artifact to the `production` branch. Pin or roll back
either source with `--site-ref <commit>` and `--rspice-ref <commit>`.

Cloudflare Pages serves the repository's `production` branch with no build
command and `/` as its output directory. Pages only hosts already-built static
files; it receives no simulator checkout, build secret, GitHub App credential,
or Cloudflare API token from this repository. The checked `_headers` file
continues to define the production security headers.

Do not manually edit the generated `production` branch or add generated `pkg/`
directories, deployment credentials, customer data, or simulator source to
`main`.

## History

The repository retains the 21 commits that changed the original `site/`
subtree. Its extraction was verified against RSpice client commit
`c4727960a1195c564fbb65b8d5839066f3d69d14`; the extracted tree was exactly
`229dc4d91c6ad9b745a34a545a37200391b17a34` before repository-boundary changes.

## License

The RSpice website source and content are proprietary and all rights are
reserved.
