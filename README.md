# physec — an OCSF extension for physical security operations

**v0.2.0 · draft · requires OCSF 1.10 or later.** physec's site context, the `physical_site` profile with the `physical_site` and `site_zone` objects, was merged into core OCSF in [ocsf/ocsf-schema#1750](https://github.com/ocsf/ocsf-schema/pull/1750) and released in OCSF 1.10; physec now uses core's. The category and its classes are proposed for core in [ocsf/ocsf-schema#1758](https://github.com/ocsf/ocsf-schema/pull/1758), with enum values in [#1757](https://github.com/ocsf/ocsf-schema/pull/1757); both are open. Until #1758 is decided, physec carries the same classes under its own extension uids, generated from the same source. See the [CHANGELOG](CHANGELOG.md) and [Migrating from 0.1.x](#migrating-from-01x).

`physec` is an open event schema for physical security operations: portal and access control activity, alarm signals and their disposition, guard patrols, post staffing, response dispatch, and physical security reports. The required `incident_type_common` attribute is backed by a [published 25-value controlled vocabulary](vocabularies/incident_type_common.md) derived from an operating security firm's incident taxonomy.

**physec was emitted in production.** A US guarding and monitoring operation ran emitter views over its incident ontology for patrol, post staffing, alarm disposition, response, and report activity, producing events that validated against this schema; an instance-validation suite checked every emitted event's required attributes, enum ids, and type_uid arithmetic against these definitions. That event data is not public.

It is built as an extension to the [Open Cybersecurity Schema Framework](https://ocsf.io/) rather than as a new standard, so it inherits OCSF's governance, tooling, and validation — and so that physical events land in the same normalized event stream as logical ones.

## Why this exists

Physical security has good standards at the device layer and none at the operational layer.

- **ONVIF** standardizes device metadata and door/access/credential topics. It stops at the device boundary.
- **OSDP** (IEC 60839-11-5) standardizes reader-to-controller messaging. It carries no access decision at all — that lives in the controller.
- **SIA DC-03** and the **Contact ID protocol (SIA DC-05)** standardize alarm signalling codes. They describe signals, not what the signals turned out to be.
- **ANSI/TMA AVS-01** standardizes the alarm validation score. It is not represented in any machine-readable event schema.
- **Guard patrols, post staffing, and daily activity reporting have no standard whatsoever.** Every vendor invented its own shape.

OCSF 1.10 carries physical site context (from this work), but it still has **no physical security category**: its categories are System, Findings, IAM, Network, Discovery, Application, Remediation, and Unmanned Systems.

So the layer where a security operation actually runs — *what was reported, what it turned out to be, who responded, how long it took, and what it cost* — is unmodelled. That is the gap this fills.

## Design principles

**1. Don't invent what already exists.** Every event class carries a `signal_code` object crosswalking to SIA DC-03, Contact ID, ONVIF topics, and OSDP replies, plus the originating system's verbatim string in `native_type`. Where a vocabulary exists, this schema adopts it:

| Concept | Adopted from |
|---|---|
| Alarm validation score (Level 0–4) | ANSI/TMA AVS-01-2024 |
| Verification method | ANSI/TMA CS-V-01-2022 |
| Urgency / certainty / response type | OASIS CAP 1.2 (ITU-T X.1303) |
| Door, access, and credential semantics | ONVIF Access Control / Door Control / Credential service specs |
| Signal codes | SIA DC-03, Contact ID protocol (SIA DC-05) |
| Dual incident coding | APCO/NENA EIDD (ANS 2.105.1) |
| Offense codes | NIBRS (optional crosswalk) |

**2. Separate the event from its state transition.** SIA encodes this in the second letter of its two-character codes; Contact ID encodes it in the qualifier field. This schema follows both: `lifecycle_id` carries new / restore / still-present / cancel / trouble / bypass / test, so `Portal Forced` and `Portal Forced Restored` are one activity in two lifecycle states, not two activities.

**3. Separate the decision from the physical outcome.** ONVIF distinguishes `AccessGranted` (authorized), `AccessTaken` (portal used), and `AccessNotTaken` (authorized but unused). Preserving that distinction is what makes tailgating and no-entry-made conditions expressible at all. The decision itself rides core Authentication with the `physical_site` profile; Physical Access Activity reports what happened at the portal afterwards.

**4. Inferred conditions must declare their derivation.** No access control system emits a native tailgate event — it is always inferred, from sensor fusion, video analytics, or grant-count reconciliation. Any such event requires `derivation_id` and should carry `confidence_pct`. This is deliberate: an inferred metric without a stated derivation is a marketing claim, not data.

**5. Disposition is a first-class event, not a status field.** `Alarm Disposition Activity` (class 4230003) is the point of the whole schema. A signal without a disposition is unlabelled data. A signal *with* one is a training example, a record of what happened, and a benchmark row.

**6. Represent human, remote, and robotic responders uniformly.** `response_resource` covers on-site officers, mobile patrols, remote operators, automated talkdown, drones, ground robots, and public agencies with the same four timestamps. That is what makes response paths comparable for the same class of event.

## Contents

**One category** — `physical_security`, effective `category_uid` **4230**.

**Seven event classes:**

| `class_uid` | Class | Status of the ground it covers | Proposed core uid (#1758; whether 9002 and 9003 fold into one class is an open question) |
|---|---|---|---|
| 4230001 | Physical Access Activity | Well covered by ONVIF; here for interop | 9001 |
| 4230002 | Alarm Signal Activity | Well covered by SIA/CID; here for interop | 9002 |
| 4230003 | **Alarm Disposition Activity** | **No machine-readable standard exists** | 9003 |
| 4230004 | **Patrol Activity** | **No standard exists at all** | 9004 |
| 4230005 | **Post Staffing Activity** | **No standard exists at all** | 9005 |
| 4230006 | **Response Activity** | **No standard exists at all** | 9006 |
| 4230007 | Physical Report Activity | Partial — EIDD pattern adopted | 9007 |

**Nine objects:** `portal`, `physical_credential`, `alarm_point`, `post`, `checkpoint`, `patrol_tour`, `response_resource`, `disposition_details`, `signal_code`. Core OCSF `location`, `device`, `user`, `ldap_person`, `organization`, and `actor` are reused rather than duplicated.

**Site context comes from core (OCSF 1.10).** Every physec class applies the core `physical_site` profile, which adds one attribute, the `physical_site` object: the site's `uid` and `name`, and `building`, `floor`, and `site_zone` within it. The core `site_zone` object classifies an area by security posture (`site_zone.type_id`) and records whether it was armed (`is_armed`). Because the profile is core, it applies equally to core IAM and Authentication classes and to `location`, so a badge-in and a network logon at the same site correlate on `physical_site.uid`. That is the physical/logical convergence case, and it's the reason to build on OCSF rather than standalone.

## Migrating from 0.1.x

| 0.1.x | 0.2.0 |
|---|---|
| `site_uid`, `site_name` (event or `location`) | `physical_site.uid`, `physical_site.name` |
| `building`, `floor` (event or `location`) | `physical_site.building`, `physical_site.floor` |
| `site_zone` on the event | `physical_site.site_zone` |
| `site_zone.site_zone_type_id`, `site_zone.site_zone_type` | `site_zone.type_id`, `site_zone.type` (core object) |
| `alarm_signal_activity` `at_least_one [alarm_point, site_zone]` | `at_least_one [alarm_point, physical_site]` |
| physec's `physical_site` profile, `site_zone` object, `location` patch | core OCSF 1.10's; physec no longer defines them |
| `metadata.version` = physec version | `metadata.version` = OCSF version; physec in `metadata.extensions[]` (`name`, `uid`, `version`) |

Every enum with a string sibling now also carries `0` Unknown and `99` Other, as core enums do. `portal`, `post`, `checkpoint`, and `alarm_point` keep their own `site_zone`. Class uids, activity ids, and object names are unchanged.

## Relationship to OCSF core

Guidance from the OCSF community call of 2026-08-18 shaped this section.

**Findings stay in core.** This extension deliberately defines **no finding
classes**. A physical detection — "camera alarm + missed checkpoint + cut
fence = someone got through" — belongs in the core **Findings** category,
built the way core findings are built: the physec activity events become the
finding's `related_events`, and the finding carries the verdict and case
metadata. A new category is not needed for a finding just because it is
physically based; what needs the category is the **activities a finding is
made of**, which no existing category models.

**Convergence rides the core profile.** `physical_site` applied to core IAM and
Authentication classes is the correlation mechanism: a string of failed
logons and a break-in at the same site three days later join on the same
site and actor objects — no translation layer. Since OCSF 1.10 the profile is
core, so producers need nothing from this extension to emit it.

**Packaging is negotiable; the four novel classes are the substance.**
Alarm Disposition, Patrol, Post Staffing, and Response Activity have no
machine-readable standard anywhere — they are the proposal. The two interop
classes (Physical Access, Alarm Signal) cover ground ONVIF and SIA already
own and could just as well land as core additions if the community prefers
a leaner category. Where physec's `disposition_details` object overlaps core
security-control disposition semantics, it maps onto them — and extends
them with the alarm-industry vocabularies core lacks (AVS-01 validation
levels, CS-V-01 verification methods, false-alarm causes, dispatch
outcomes). The extension uid reservation (#1723) was closed by a maintainer
on 2026-10-06 in favour of the core-category route, which #1758 proposes.

**Core names are never shadowed.** Guidance from the OCSF mappings call of
2026-08-20 (thanks to Zach and Hunter): physical flavors of core concepts
should ride core classes with a profile, and an extension should never
redefine a core dictionary name. `zone` became `security_zone` in v0.1.1
(core `zone` means a network zone), then `site_zone` in v0.1.2 because
"security zone" already means a network zone in firewalls and DNS
appliances; `disposition` became `disposition_details` (core
`disposition`/`disposition_id` are the findings verdict pair — an event can
carry both); `credential` became `physical_credential`, left to door-state
events (tailgate, antipassback) that are not authentication attempts. In
v0.2.0 the site context itself moved into core, so physec defines none of it,
and CI now fails on any shadowed name.

## Validate

`build.py` generates the schema JSON; the committed files must match its output.

```bash
python build.py
git clone --depth 1 --branch 1.10 https://github.com/ocsf/ocsf-schema.git
mkdir -p ocsf-schema/extensions/physec
rsync -a --exclude='.git' --exclude='.github' --exclude='scripts' ./ ocsf-schema/extensions/physec/
pip install ocsf-validator
python -m ocsf_validator ocsf-schema
```

To compile, check the examples, and browse (the compiler requires Python 3.14+):

```bash
pip install ocsf-schema-compiler
ocsf-schema-compiler ocsf-schema -e ocsf-schema/extensions/physec > compiled.json
python scripts/check_examples.py compiled.json examples/*.json
ocsf-schema-compiler ocsf-schema -e ocsf-schema/extensions/physec -b > browser.json
docker run -it --rm -v $PWD:/app/schemas -e SCHEMA_FILE=/app/schemas/browser.json -p 8080:8080 ocsf-server
```

CI (`.github/workflows/validate.yml`) runs all of this on every push, against both OCSF 1.10 and upstream main: `build.py` output, the validator (failing on any name collision), the compiler with physec as an extension (failing on any warning), and the examples. Run locally on 2026-12-03 for v0.2.0, against OCSF 1.10 and upstream main: the validator passed 12/12 with no name collisions, the compiler exited 0 with no warnings, and the 12 example events checked clean. The workflow itself first runs when v0.2.0 is pushed. The examples in `examples/` are synthetic: invented sites, times and identifiers, with no operational data.

## UID allocation

Extension `uid` **42** is **not reserved**: the reservation PR (#1723) was closed in favour of the core category. 42 was chosen from the unclaimed 4–987 range specifically to keep `type_uid` values inside signed 32-bit range (max here is 423000799); the vendor cluster at 988–999 would produce ~9.9e9 values that overflow any downstream store typed as int32.

Observable `type_id` values are **not** scoped by OCSF, so collisions are real. This extension uses 42001–42008; 42003, the former `site_zone` observable, is retired with the object.

## Scope and roadmap

- ✅ `incident_type_common` ships with a published controlled vocabulary — [`vocabularies/incident_type_common.md`](vocabularies/incident_type_common.md) (25 values, machine-readable [JSON](vocabularies/incident_type_common.json)). Crosswalk columns to APCO 2.103.2, NIBRS, and the NFIRS 700-series are structurally present and marked unverified. It is not a free string.
- The SIA DC-03 and APCO 2.103.2 normative texts are paywalled. The crosswalks in this draft were assembled from vendor implementations and will be verified against the purchased standards before any crosswalk is published as authoritative.
- ✅ Continuous validation against OCSF 1.10 and upstream main, including the compiler (see Validate).

**Direction for a later version:**

- `patrol_tour` generalizes to a recurring-duty model (`site task → occurrence → session → log`) that covers non-patrol recurring duties — equipment checks, lock-ups, escorts — with the same shape. "Tour" is kept for legibility and becomes a specialization of the general form, not a breaking change.
- If #1758 lands in core, physec shrinks to whatever core does not take.

**Deferred:**

- Occupancy and mustering have no interoperable model anywhere. Deferred deliberately until one is worth standardizing.

**Out of scope permanently:**

- Biometric samples must not be carried. Identity references should be tokenized. GDPR Art. 9 and Illinois BIPA both treat biometric identifiers as a special category, and the EU AI Act classifies several biometric uses as high risk.

## License

Apache-2.0 — see [LICENSE](LICENSE).

## References

ONVIF Access Control / Door Control / Credential / Profile M specifications · SIA DC-03-2017, DC-05-2016, ANSI/SIA DC-09-2026, ANSI/SIA OSIPS-01:2008 · SIA OSDP v2.2.2 / IEC 60839-11-5:2020 · ANSI/TMA AVS-01-2024 · ANSI/TMA CS-V-01-2022 · OASIS CAP v1.2 · APCO ANS 2.103.2-2019 · APCO/NENA ANS 2.105.1-2017 (EIDD) · PSIA Common Metadata & Event Model v3.1 · Verizon VERIS
