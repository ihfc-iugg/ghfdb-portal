# portal.heatflow.world

[![Tests](https://github.com/ihfc-iugg/ghfdb-portal/actions/workflows/tests.yml/badge.svg)](https://github.com/ihfc-iugg/ghfdb-portal/actions/workflows/tests.yml)
[![Build](https://github.com/ihfc-iugg/ghfdb-portal/actions/workflows/build.yml/badge.svg)](https://github.com/ihfc-iugg/ghfdb-portal/actions/workflows/build.yml)
[![Image](https://github.com/ihfc-iugg/ghfdb-portal/actions/workflows/image.yml/badge.svg)](https://github.com/ihfc-iugg/ghfdb-portal/actions/workflows/image.yml)
[![Coverage](https://codecov.io/gh/ihfc-iugg/ghfdb-portal/branch/main/graph/badge.svg)](https://codecov.io/gh/ihfc-iugg/ghfdb-portal)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Licence](https://img.shields.io/github/license/ihfc-iugg/ghfdb-portal)](https://github.com/ihfc-iugg/ghfdb-portal/blob/main/LICENSE)

This repository hosts the codebase of [portal.heatflow.world](https://portal.heatflow.world). The portal is a custom-built webapp that allows users to access and contribute heat flow data to the Global Heat Flow Database (GHFDB). For more information on how the portal works, see the [documentation](https://github.com/ihfc-iugg/ghfdb-portal/tree/main/docs).

## Suggestions and improvements

The portal is very much a work in progress, and we are continuously working on improving its functionality and user experience. If you have found a bug or encountered an issue while using the portal, please report it via the [issue tracker](https://github.com/ihfc-iugg/ghfdb-portal/issues). We appreciate your help in making the portal better for everyone.

For general feedback or suggestions, we encourage you to use the [discussion forum](https://github.com/ihfc-iugg/ghfdb-portal/discussions). This is a great place to share your thoughts, ask questions, and engage with the community. Whether you have ideas for new features, improvements to existing functionality, or just want to discuss the portal's design, we welcome your input.

There are currently two polls open in the discussion forum to determine what features to prioritize next. One poll is focused on [features for the portal in it's entirety](https://github.com/ihfc-iugg/ghfdb-portal/discussions/82), while the other is focused specifically on the [map viewer functionality](https://github.com/ihfc-iugg/ghfdb-portal/discussions/83). Your participation in these polls is invaluable as it helps us understand the needs and preferences of our users. By voting, you can influence the direction of the portal's development and ensure that we are working on features that matter most to you.

## Development

The portal runs on PostgreSQL with PostGIS. With [uv](https://docs.astral.sh/uv/) and Docker installed:

```shell
uv sync
docker compose up
```

That starts PostGIS, Redis, a Celery worker and the development server on <http://localhost:8000>. To run the tests on your own machine, start the database alone with `docker compose up -d postgres` and run `uv run pytest`; Django then needs the GDAL, GEOS and PROJ libraries (`apt install gdal-bin` on Debian and Ubuntu). The [getting started guide](docs/development/getting-started.md) has the details.

## Acknowledgements

This codebase is maintained by the [German Research Centre for Geosciences (GFZ)](https://www.gfz-potsdam.de/en/) as part of the [World Heat Flow Database Project](https://www.heatflow.world). This project is funded by the [Deutsche Forschungsgemeinschaft (DFG)](https://www.dfg.de) under the project number [491795283](https://gepris-extern.dfg.de/gepris/projekt/491795283).

We extend our gratitude to all individuals, organizations, and institutions who have contributed to and supported this project. For a complete list of contributors, see the [acknowledgements](https://github.com/ihfc-iugg/ghfdb-portal/blob/main/docs/acknowledgements.md) page.

## Supporting Organizations

<a href="https://www.heatflow.world">
  <img src="./assets/img/brand/whfdb_logo.png" height="150">
</a>
<br>
<a href="https://www.gfz.de">
  <img src="./assets/img/brand/GFZ_english.jpg" height="100">
</a>
<br><br>
<a href="https://www.dfg.de">
  <img src="./assets/img/brand/DFG.gif" height="100">
</a>
<br><br>
<a href="https://tu-dresden.de/">
  <img src="./assets/img/brand/TUD_Logo_HKS41_57.png" height="100">
</a>
