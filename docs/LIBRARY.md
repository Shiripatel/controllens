# IT audit library

## Working with the catalog

Search by ID, keyword, evidence or procedure. Select the family and distinguish base controls from enhancements. Open the assessment objectives and suggested methods. Before adding a row, confirm applicability, any parent requirement and organization-defined values. Record the actual activity, risk, frequency, control nature, evidence and one testable criterion per line. Use the engagement and system selectors to scope the workpaper. Review derived procedures and assign personnel before running tests.

The 36 ITGC templates remain separate and can be added in bulk from an engagement. A new demo engagement still starts with the original sample controls. The searchable handbook is practical training guidance, not a mandated methodology.

## Source and transformation

Adapted from [NIST SP 800-53 and 800-53A, OSCAL release 5.2.0](https://github.com/usnistgov/oscal-content/tree/main/nist.gov/SP800-53/rev5). ControlLens excludes 182 withdrawn entries, leaving 300 base controls and 714 enhancements across 20 families. The totals count catalog entries, not independently validated test programs. No NIST endorsement is implied.

The offline snapshot flattens nested statements, assessment objectives, methods and guidance. Brackets show parameter prompts. Original hierarchy, selection rules, cross-references and baselines are not fully represented. Verify exact wording and requirements in the official release. Generated test steps are based on the auditor's local criteria. No control is automatically selected or tested.

Rebuild from the NIST file nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json using `python backend/tools/build_catalog.py /path/to/catalog.json`. The script checks the pinned SHA-256 digest and record counts. Review new editions before changing the digest. Run the backend workflow suite after rebuilding.

## ITGC expansion

The library opens on ITGC templates. The original 20 demo controls remain in the sample engagement. Add selected templates from Engagements → Controls → Add controls. Review scope, frequency, nature, population completeness and evidence requirements locally before execution.

| Area | New references | Coverage |
|---|---|---|
| Access | APD-09 to APD-13 | Transfers, service identities, emergency expiry, vendor connections and factor recovery |
| Changes | PC-06 to PC-09 | Release integrity, patches, rollback and source protection |
| Operations | CO-05 to CO-09 | Recovery exercises, logging, backup protection, capacity and supplier assurance |
| Development | PD-04 to PD-05 | Acceptance traceability and nonproduction data |

These are original planning templates. The [ISACA CISA outline](https://www.isaca.org/credentialing/cisa/cisa-exam-content-outline) provides audit topic coverage. [CISA performance goals](https://www.cisa.gov/cross-sector-cybersecurity-performance-goals) and [GAO FISCAM](https://www.gao.gov/products/gao-26-108633) provide complementary reference points. These references do not certify the templates or prescribe their default frequencies. Avoid double testing when backup or access objectives already cover the same evidence.
