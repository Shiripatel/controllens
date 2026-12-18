# IT audit library

## Working with the catalog

Search by ID, keyword, evidence or procedure. Select the family and distinguish base controls from enhancements. Open the assessment objectives and suggested methods. Before adding a row, confirm applicability, any parent requirement and organization-defined values. Record the actual activity, risk, frequency, control nature, evidence and one testable criterion per line. Use the engagement and system selectors to scope the workpaper. Review derived procedures and assign personnel before running tests.

The existing 20 ITGC templates remain separate and can be added in bulk from an engagement. A new demo engagement still starts with the original sample controls. The searchable handbook is practical training guidance, not a mandated methodology.

## Source and transformation

Adapted from [NIST SP 800-53 and 800-53A, OSCAL release 5.2.0](https://github.com/usnistgov/oscal-content/tree/main/nist.gov/SP800-53/rev5). ControlLens excludes 182 withdrawn entries, leaving 300 base controls and 714 enhancements across 20 families. The totals count catalog entries, not independently validated test programs. No NIST endorsement is implied.

The offline snapshot flattens nested statements, assessment objectives, methods and guidance. Brackets show parameter prompts. Original hierarchy, selection rules, cross-references and baselines are not fully represented. Verify exact wording and requirements in the official release. Generated test steps are based on the auditor's local criteria. No control is automatically selected or tested.

Rebuild from the NIST file nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json using `python backend/tools/build_catalog.py /path/to/catalog.json`. The script checks the pinned SHA-256 digest and record counts. Review new editions before changing the digest. Run the backend workflow suite after rebuilding.
