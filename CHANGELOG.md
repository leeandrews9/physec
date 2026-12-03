# Changelog

## 0.2.0 — 2026-12-03

Aligns physec with OCSF 1.10, which merged its site context as core
([#1750](https://github.com/ocsf/ocsf-schema/pull/1750)), and with the core
category proposal ([#1758](https://github.com/ocsf/ocsf-schema/pull/1758)).
**Breaking:** requires OCSF 1.10 or later, and site paths change; see
"Migrating from 0.1.x" in the README. Class uids, activity ids, and object
names are unchanged.

- **Site context now comes from core.** physec no longer defines the
  `physical_site` profile, the `site_zone` object, the `location` patch, or
  the `site_uid`, `site_name`, `building`, `floor`, `site_zone`,
  `site_zone_type_id`, `site_zone_type`, and `is_armed` attributes. Against
  OCSF 1.10 the compiler refused 0.1.4 because physec's `site_zone` shadowed
  the core object. The base class applies the core `physical_site` profile,
  so site identity is `physical_site.uid` and `physical_site.name`, and the
  zone type is `physical_site.site_zone.type_id`. Observable type id 42003
  (`site_zone`) is retired.
- **`alarm_signal_activity`: `at_least_one [alarm_point, physical_site]`**,
  and the description carries the area in `physical_site.site_zone`.
  `alarm_point` describes its own `is_armed`.
- **Unknown (0) and Other (99) on every enum with a string sibling**
  (thirteen), and each sibling says that for Other it is defined by the event
  source, as core enums do. No existing value is renumbered.
- **Product names removed from descriptions:** the Contact ID protocol is
  cited by its standard, SIA DC-05, and the Smart Card value names no card
  product.
- **Examples** use the 0.2.0 paths, and stamp `metadata.version` with the
  OCSF version and physec in `metadata.extensions[]`.
- **One source for physec and #1758.** On 2026-12-03, `build.py` output
  converted to core layout matched the #1758 branch at `80eeee28` with no
  difference.
- **CI** runs against OCSF 1.10 and upstream main, checks that the committed
  JSON matches `build.py`, fails on any name collision, compiles with physec
  as an extension, and checks the examples against the compiled schema
  (`scripts/check_examples.py`).
- README: status, contents, and validation instructions updated; the
  description of the earlier production use is in the past tense.

## 0.1.4 — 2026-10-13

Applies the 2026-09-24 OCSF mappings-call decisions and the findings of an
access-control mapping exercise (2026-09-29) so the extension matches the core
pull requests ([#1750](https://github.com/ocsf/ocsf-schema/pull/1750),
[#1758](https://github.com/ocsf/ocsf-schema/pull/1758)). Two renames, one
renumber, three shape fixes. Class uids are unchanged.

- **`incident_report_activity` renamed `physical_report_activity`** (class uid
  7 unchanged). In guarding operations the report is the initiating record a
  guard or operator writes, not an analytical finding, and "incident" carries a
  different weight in cyber operations. The description now says so.
- **`zone_type_id` / `zone_type` renamed `site_zone_type_id` /
  `site_zone_type`.** The old names could collide with a future network or
  cloud zone type. Enum values unchanged; the description now carries
  `references` to DoD 5200.08-R and 10 CFR 73.2, the area definitions the tiers
  map from. Examples updated.
- **`physical_access_activity`: `Access Granted` (1) and `Access Denied` (2)
  removed; values 3–12 renumbered 1–10.** The access decision is an
  Authentication event (core class 3002) with the `physical_site` profile, as
  the class text and the pull requests already said; an access-control row
  validated as both, which was the overlap the maintainers asked to remove. The class now
  reports only what happened at the portal after the decision. No producer has
  emitted this class; the Tailgate example moves from activity 10 to 8. The
  redundant `at_least_one [portal, physical_credential]` constraint is dropped
  (`portal` is required).
- **Base class: `actor` and `device` declared with `"profile": null`.** Core
  binds both to the `host` profile, so without this a physical producer had to
  apply `host` for `actor` on an alarm signal or `device` on a portal event to
  validate. The base class also `$include`s the `physical_site` profile
  explicitly instead of relying on core's `base_event`.
- **`alarm_signal_activity`: `alarm_point` is now recommended, with
  `at_least_one [alarm_point, site_zone]`.** Opening and Closing apply to an
  area or partition, which `site_zone` (with `is_armed`) already models; a
  point is named only when the arming device is known.

- **`location` patch: `site_uid` joins the core `at_least_one` constraint** (and
  is now recommended). A checkpoint, reader, or device location that carries
  only site context validated in core #1750 but failed in the extension, where
  the patch had left the geographic constraint untouched; two of the reference
  examples failed on it.
- **`resource_type` is no longer redefined.** Core already defines the
  `string_t` attribute, so the extension's copy shadowed it (the compiler refuses
  shadowed names in new extensions). `resource_type_id` keeps core's
  `resource_type` as its sibling, as the core pull request already does.

Generated files regenerated by build.py.

## 0.1.3 — 2026-09-22

Applies the first maintainer review of the core enum PR
([ocsf/ocsf-schema#1757](https://github.com/ocsf/ocsf-schema/pull/1757)) to the
two extension enums that carried the same ambiguities. No class shapes or uids
changed.

- **`credential_type_id`: `Card` split into `Proximity Card` (1) and
  `Smart Card` (2).** The old single value hid the distinction that core now
  draws on `factor_type_id`: a proximity card presents a static identifier and
  is not cryptographically authenticated; a smart card is authenticated through
  a cryptographic exchange with the reader. The line is cryptographic
  authentication, not operating frequency or form factor, so a 13.56 MHz card
  read only by its serial number is a proximity card. `Mobile` is renamed
  `Mobile Credential` to match core. **Values 2–7 are renumbered to 3–8**
  (Mobile Credential 3, PIN 4, Biometric 5, License Plate 6, Key 7, Escort 8).
  No known producer populates this attribute yet, so the renumber is taken now
  rather than carrying a coarse value beside two precise ones.
- **`dispatch_outcome_id`: `Responded Unfounded` (5) narrowed; `Responded
  Unsubstantiated` (7) added.** Value 5 now means a resource arrived and
  established that the condition was not genuine. A resource that arrived and
  could neither confirm nor rule out the condition is the new value 7, so
  consumers do not read an inconclusive visit as a confirmed false alarm: a
  visit that finds nothing has not identified a false-alarm cause. Values 1–6
  are unchanged.

## 0.1.2 — 2026-09-09

Rename `security_zone` → `site_zone`; tier crosswalk guidance; no uid or enum
changes.

- **`security_zone` → `site_zone`** (object + attribute). "Security zone" already
  means a network zone in firewalls and DNS appliances (raised on the OCSF
  community call of 2026-09-08); `site_zone` sits beside `site_uid` and
  `site_name`. References updated on `alarm_point`, `checkpoint`, `portal`,
  `post`, the base class, the `physical_site` profile, and the examples.
  Observable type id 42003 is unchanged.
- `zone_type_id` description now states that the six values are generic tiers
  by security posture and that regime-specific tiers (DoD, DOE, NRC areas) map
  onto them rather than extending the list, with the native tier name carried
  in `zone_type`. Enum values unchanged.

## 0.1.1 — 2026-08-31

Applies the guidance from the OCSF mappings call of 2026-08-20 (Zach, Hunter):
ride core classes with a profile where possible, and never shadow a core
dictionary name. No class shapes, uids, or activity enums changed.

### Renamed (core dictionary collisions removed)

- **`zone` → `security_zone`** (object + attribute). Core's `zone` dictionary
  attribute means a network zone or LAN segment (on `device`); this extension
  was silently retyping it. References updated on `alarm_point`, `checkpoint`,
  `portal`, `post`, the base class, and the `physical_site` profile.
- **`disposition` → `disposition_details`** (object + attribute). Core's
  `disposition`/`disposition_id` are the findings verdict pair. Renamed, an
  event can carry the core pair and this richer object side by side.
  References updated on Alarm Disposition, Incident Report, and Response
  Activity.
- **`credential` → `physical_credential`** (object + attribute), with its
  intended shrinkage documented in the object description: access grant/deny
  decisions should ride core Authentication + the `physical_site` profile
  (badge/prox/smart-card values to be proposed on the core `auth_factor`
  enum); the object remains for door-state events that are not
  authentication attempts.

### Changed

- The site/building/floor additions to core `location` are now gated behind
  the `physical_site` profile instead of patching the core object
  unconditionally. Every core `device` inherits physical site context via
  `device.location` when the profile is applied.

### Added

- `incident_type_common` vocabulary value **`unclassified`** (24 → 25
  values). A producer may have a report with no classifying flag; the value
  lets it emit the event instead of dropping it.

## 0.1.0 — 2026-08-15

Initial draft release: one category (`physical_security`, 4230), seven event
classes, ten objects, `physical_site` profile, `incident_type_common`
vocabulary, synthetic example chains, CI validation against upstream OCSF.
