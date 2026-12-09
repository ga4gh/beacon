!!! Important
    As previously described, **Beacon is an specification** for sharing/discovery of data. Thus, _a priori_, it has nothing to do with any particular software, database or computer language.

# Which are the implementation options?

Two elements are needed to implement (or "light") a Beacon: 

1. An internal **database** (where the biological data are stored).
    - Alternative implementations have been developed without databases, e.g.
      through directly parsing a VCF file upon invoking a servlet script.
2. A **REST API** that provides a standardized way to send queries and receive responses (containing yes/no, counts or data).

In this section we are going to present three implementation options, going from no
involvement to support from [CRG](https://www.crg.eu) or [SIB members](http://baudisgroup.org)
to full delegation to existing software projects.

## Option A

![Option A](img/option-A.png)

Let's say that you have your data organized and structured in a database (e.g.
[SQL](https://en.wikipedia.org/wiki/SQL) or [NoSQL](https://en.wikipedia.org/wiki/NoSQL)
which may or may not have an internal layer to get access to it). Let's also say that you have the resources (and knowledge) to read the "instructions" (i.e., Beacon specification) to build an API on top of your existing solution. If that's your case,
then this is the option for you. You are one of what we call **Beacon API implementers**, e.g.:

 * [European Genome-Phenome Archive Beacon](https://ga4gh-approval-beacon.ega-archive.org/api/info)
 * [Progenetix](https://progenetix.org) and [cancercelllines.org](https://cancercelllines.org) genomics resources
   powered by the [`bycon` Python stack](https://bycon.progenetix.org)
 * [Cafe Variome](https://beaconv2.cafevariome.org/form)
 * [Fundacion Progreso y Salud Beacon v2 API](https://csvs-beacon.clinbioinfosspa.es/csvs/ga4ghbeacon/v2/api/)
 * [CNAG Beacon v2 API](https://playground.rd-connect.eu/beacon2/api)

## Option B

![Option B](img/option-B.png)

Let's say that you have a solution to organize your data but you don't have the
resources (or knowledge) to implement a Beacon API yourself. In some pilot studies,
[CRG](https://www.crg.eu) or [SIB members](http://baudisgroup.org) have been helping individual institutions to build their
Beacon v2 API. However, this option is not practical and does not scalate well
so you may want to check **Option C**.


## Option C

![Option C](img/option-C.png)

Let's say that you have your data _somewhat_ structured (you may have Excel files, PDFs, VCFs... or maybe a SQL database, or an [EHR](https://en.wikipedia.org/wiki/Electronic_health_record) solution with phenoclinic information). 

You want to "beaconize" your data to be part of a larger ecosystem, but you're unsure
where to start, and/or don't want to invest a lot of resources because you are still
unsure if the whole thing will pay off. There are some existing solutions with some level
of maturity, ready for deployment (but adjustment to individual input data might be needed):

* The team at [CRG](https://www.crg.eu) provides the [**CRG  Beacon v2 Production Implementation (B2PI)**](https://beacon-documentation-demo.ega-archive.org).
* The [Computational Oncogenomics Group at UZH &  SIB](https://baudisgroup.org) provides
  a [software ecosystem for Beacon deployment](https://bycon.progenetix.org), including
  the core [`bycon` Python stack](https://codeberg.org/Progenetix/bycon) as well as
  associated packages e.g. for [containerized deployment](https://codeberg.org/Progenetix/bycontainer)
  [extended functionality](https://codeberg.org/Progenetix/byconplus) (CNV integration, plotting...)
  and [web frontend generation](https://codeberg.org/Progenetix/beaconplus-web).



!!! Important
    People that download and install _B2RI_ or another pre-packaged solution are named **Beacon deployers**.
