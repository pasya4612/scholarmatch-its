// ScholarMatch ITS — skema Neo4j 5 (Community Edition)
// Community hanya mendukung uniqueness constraint; aturan "setiap syarat wajib
// punya sumber" diperiksa oleh kb/kbdata.py::validate() dan kueri V1 di bawah.

CREATE CONSTRAINT scholarship_id IF NOT EXISTS FOR (n:Scholarship)  REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT provider_id    IF NOT EXISTS FOR (n:Provider)     REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT requirement_id IF NOT EXISTS FOR (n:Requirement)  REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT source_id      IF NOT EXISTS FOR (n:Source)       REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT attribute_id   IF NOT EXISTS FOR (n:Attribute)    REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT region_id      IF NOT EXISTS FOR (n:Region)       REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT unit_id        IF NOT EXISTS FOR (n:AcademicUnit) REQUIRE n.id IS UNIQUE;
CREATE INDEX requirement_period  IF NOT EXISTS FOR (n:Requirement)  ON (n.period);

// V1 — validasi provenance: harus mengembalikan 0 baris
// MATCH (r:Requirement) WHERE NOT r:Disjunctive AND NOT (r)-[:SOURCED_FROM]->(:Source) RETURN r.id;
