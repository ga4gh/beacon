!!! Important
    **Beacon is a specification** for data discovery and sharing. It does not
    require any particular software, database or programming language.

# Implementation options { #which-are-the-implementation-options }

You can [build your own Beacon API](#option-a) or
[deploy an existing implementation](#option-c).
The technologies shown in the diagrams are examples.

To implement (or "light") a Beacon, you need two things.

1. A **data source**, such as an internal database.
    - Some Beacons run **without a database**. For example, a servlet can read
      a VCF file directly when it receives a query.
2. A **[REST API](rest-api.md)** that accepts queries and returns [yes/no answers, counts or records](beacon-flavours.md).

<!-- Keep the 2022 bookmarks. The former pilot option pointed readers to deployment. -->

## Build your own Beacon API { #option-a }

![A custom Beacon API queries your existing data and answers requests from apps and networks. Example technologies include PostgreSQL, MongoDB, Python with FastAPI and Rust with axum.](img/beacon-build.svg){ .beacon-diagram }

Let's say you already have your data organized in a [SQL](https://en.wikipedia.org/wiki/SQL)
or [NoSQL](https://en.wikipedia.org/wiki/NoSQL) database and your team has the
resources and expertise to develop a REST API. You can use the Beacon specification
to build an API on top of your existing infrastructure.

Teams that develop or extend a Beacon API are **Beacon API implementers**.

**Public API examples**

These endpoints return JSON with the Beacon’s name, API version and the
organization that runs it.

* [BioData.pt development Beacon](https://beacon.biodata.pt/api/info/) (Portugal)
* [CNAG Beacon v2 API at RD-Connect](https://playground.rd-connect.eu/beacon2/api) (Spain)
* [Progenetix Cancer Genomics Beacon+](https://progenetix.org/beacon/) (Switzerland)
* [GDI test Beacon at NBIS](https://staging-beacon.gdi.nbis.se/api) (Sweden)

**Projects and documentation**

* [European Genome-Phenome Archive Beacon](https://ega-archive.org/about/projects-and-funders/beacon/)
  and its [Allele Frequency Browser](https://af-beacon.ega-archive.org/)
* [Progenetix](https://progenetix.org/) and [cancercelllines.org](https://docs.cancercelllines.org/common/beacon-api/),
  two genomics resources powered by the [`bycon` Python stack](https://bycon.progenetix.org/)
* [Café Variome’s Beacon v2 endpoints](https://www.cafevariome.org/v4docs/docs/beacon/beacon-endpoints/)
* [Collaborative Spanish Variant Server (CSVS)](https://csvs.clinbioinfosspa.es/) at Fundación Progreso y Salud
* [Serverless Beacon (sBeacon)](https://digitalonehealth.csiro.au/serverless-beacon/) from CSIRO (Australia)

<span id="option-b"></span>

## Deploy an existing implementation { #option-c }

![You import prepared data into B2PI or bycon. The deployed Beacon API uses MongoDB to answer requests from apps and networks.](img/beacon-deploy.svg){ .beacon-diagram }

Let's say you have metadata in spreadsheets, genomic variants in VCF files or
records in a relational database. You may also have data stored in a clinical
data model such as [OMOP CDM](https://ohdsi.github.io/CommonDataModel/).

You want to “beaconize” your data and become part of a larger ecosystem, but you're
unsure where to start or would prefer to avoid developing an API from scratch.

Several existing software projects can help you prepare your data and deploy a Beacon.

* The team at [CRG](https://www.crg.eu) provides the [**CRG  Beacon v2 Production Implementation (B2PI)**](https://beacon-documentation-demo.ega-archive.org).
* The [Computational Oncogenomics Group at UZH &  SIB](https://baudisgroup.org) provides
  a [software ecosystem for Beacon deployment](https://bycon.progenetix.org), including
  the core [`bycon` Python stack](https://codeberg.org/Progenetix/bycon) as well as
  associated packages e.g. for [containerized deployment](https://codeberg.org/Progenetix/bycontainer)
  [extended functionality](https://codeberg.org/Progenetix/byconplus) (CNV integration, plotting...)
  and [web frontend generation](https://codeberg.org/Progenetix/beaconplus-web).
* The [CNAG Biomedical Informatics](https://github.com/CNAG-Biomedical-Informatics) laboratory
  develops tools to prepare JSON files in Beacon Friendly Format (BFF) for import
  into the database behind a Beacon API.
  [BFFtools](https://cnag-biomedical-informatics.github.io/bfftools/)
  (formerly `beacon2-ri-tools`) converts and validates metadata and genomic variants.
  [Convert-Pheno](https://cnag-biomedical-informatics.github.io/convert-pheno/)
  converts clinical and phenotypic data from sources such as Phenopackets and OMOP CDM.

!!! Important
    People who install and configure existing implementations, such as B2PI or bycon,
    are called **Beacon deployers**.
