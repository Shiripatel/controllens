"""ITGC control library.

Standard IT general controls across the four ITGC domains. Each template
carries the control attributes (what must be true for the control to work),
the design effectiveness (DE) procedures, the operating effectiveness
(OE) procedures, and the evidence an auditor would normally request.

Engagement teams copy a template into an engagement and can then tailor it.
"""

from .itgc_extensions import build_templates

DOMAINS = {
    "APD": "Access to Programs and Data",
    "PC": "Program Change",
    "CO": "Computer Operations",
    "PD": "Program Development",
}

# Frequencies used by the sampling engine (see sampling.py)
FREQUENCIES = [
    "Annual", "Quarterly", "Monthly", "Weekly", "Daily",
    "Multiple times per day", "Event-driven", "Continuous (automated)",
]


def _t(ref, domain, title, description, objective, risk, frequency, nature,
       attributes, design, operating, evidence):
    return {
        "ref": ref,
        "domain": domain,
        "title": title,
        "description": description,
        "objective": objective,
        "risk": risk,
        "frequency": frequency,
        "nature": nature,  # Manual | Automated | IT-dependent manual
        "attributes": [{"id": f"A{i+1}", "text": a} for i, a in enumerate(attributes)],
        "design_procedures": design,
        "operating_procedures": operating,
        "expected_evidence": evidence,
    }


LIBRARY = [
    # ------------------------------------------------------------------ APD
    _t("APD-01", "APD", "User access provisioning",
       "New user access and changes to existing access are requested, approved by the "
       "appropriate manager / system owner, and set up as approved.",
       "Only authorized users get access, and access matches the approved request.",
       "Unauthorized or excessive access is granted, allowing inappropriate changes to "
       "financial data or programs.",
       "Event-driven", "Manual",
       ["A documented access request exists for each new user or access change",
        "The request is approved by an appropriate approver before access is granted",
        "Access granted in the system matches the access that was approved",
        "The approver is independent of the person granting access"],
       ["Walk through the provisioning process with the control owner",
        "Inspect the access management policy / procedure",
        "Trace one new user from request to approval to system set-up"],
       ["Obtain a system-generated list of users created or changed in the period",
        "Check completeness of the list (report parameters, record counts)",
        "For each sample, inspect the request and approval and confirm approval date is on or before the grant date",
        "Compare access granted in the system to the access approved"],
       ["Access management policy", "System list of new / changed users with create dates",
        "Access request tickets with approvals", "User role listing from the system"]),

    _t("APD-02", "APD", "User access removal (terminations)",
       "Access of terminated employees and contractors is removed in a timely manner "
       "after notification from HR.",
       "Former staff cannot access systems after they leave.",
       "Terminated users keep access and could make unauthorized changes.",
       "Event-driven", "Manual",
       ["HR termination notice is sent to IT / system owners",
        "Access is removed or disabled within the defined timeline (e.g. 1 business day)",
        "No activity is recorded on the account after the termination date"],
       ["Walk through the termination process with HR and IT",
        "Inspect the policy for the required removal timeline",
        "Trace one terminated employee from HR notice to access removal"],
       ["Obtain the HR termination list for the period and check completeness",
        "For each sample, compare the termination date to the system disable / delete date",
        "Inspect last-logon / activity data to confirm no use after termination"],
       ["HR termination report", "System user list with disable dates and last logon",
        "Termination tickets"]),

    _t("APD-03", "APD", "Periodic user access review",
       "System owners review user access periodically and the needed changes are made.",
       "Access stays appropriate over time.",
       "Inappropriate access built up over time is not detected.",
       "Quarterly", "IT-dependent manual",
       ["The review uses a complete and accurate user listing taken from the system",
        "The review is done by the appropriate system / business owner",
        "Inappropriate access found is removed in a timely manner",
        "Review completion is documented with sign-off and date"],
       ["Inspect the access review procedure",
        "Walk through one review cycle including how the user listing is produced"],
       ["For each sampled review, check the user list was complete and accurate (IPE)",
        "Inspect the reviewer's sign-off and date",
        "For access marked for removal, confirm it was removed"],
       ["Access review files with sign-off", "System user listing used for the review",
        "Evidence of removals (tickets / system logs)"]),

    _t("APD-04", "APD", "Privileged access restriction",
       "Administrator / super-user access to the application, database and operating "
       "system is limited to appropriate IT staff.",
       "Powerful access is held only by people who need it for their job.",
       "Privileged users could bypass controls or change data without detection.",
       "Continuous (automated)", "IT-dependent manual",
       ["Privileged accounts are identified for each layer (application, database, OS)",
        "Each privileged user is appropriate based on job role",
        "Generic / shared admin accounts are controlled (password vault, owner assigned)"],
       ["Inquire about how privileged access is assigned",
        "Inspect the list of privileged roles / groups for each layer"],
       ["Obtain the privileged user listing for each layer",
        "Agree each user to job title / HR data and assess appropriateness",
        "Inspect controls over shared / generic admin accounts"],
       ["Privileged user listings (app, DB, OS)", "HR job titles", "Password vault configuration"]),

    _t("APD-05", "APD", "Password and authentication settings",
       "Systems enforce password / authentication settings in line with company policy "
       "(length, complexity, expiry, lockout) or use SSO / MFA.",
       "Only valid users can log in.",
       "Weak authentication allows unauthorized access.",
       "Continuous (automated)", "Automated",
       ["Password settings match the company policy",
        "Account lockout is set after failed login attempts",
        "Where SSO / MFA is used, the application is forced through it"],
       ["Inspect the password / authentication policy",
        "Inspect system configuration screenshots of current settings"],
       ["Inspect system configuration for each in-scope layer (test of one)",
        "Compare settings to policy",
        "Confirm settings were not changed during the period (change logs)"],
       ["Password policy", "System configuration screenshots with date / system name",
        "SSO / MFA configuration"]),

    _t("APD-06", "APD", "Segregation of duties in the application",
       "Conflicting duties within the application are identified and prevented, or "
       "monitored where they cannot be prevented.",
       "No single user can carry out a whole sensitive transaction alone.",
       "A user can create and approve their own transactions, leading to fraud or error.",
       "Quarterly", "IT-dependent manual",
       ["A segregation of duties rule set (conflict matrix) exists",
        "Users with conflicts are identified using system data",
        "Conflicts are removed or have documented mitigating controls"],
       ["Inspect the SoD rule set", "Walk through how conflicts are identified"],
       ["Re-run or inspect the SoD conflict report for sampled periods",
        "For each conflict, confirm removal or a mitigating control"],
       ["SoD matrix", "SoD conflict report", "Mitigating control evidence"]),

    _t("APD-07", "APD", "Direct data changes",
       "Direct changes to production data (outside the normal application screens) are "
       "requested, approved and logged.",
       "Data is changed directly only when authorized.",
       "Unauthorized data changes affect the financial statements.",
       "Event-driven", "Manual",
       ["Direct data change requests are documented",
        "Each change is approved by the business data owner before it is made",
        "Changes are logged and the log is complete"],
       ["Walk through the data change process", "Inspect the data change procedure"],
       ["Obtain the list of direct data changes from the log / ticket system",
        "For each sample, inspect request, approval and execution",
        "Check approval is before execution"],
       ["Data change tickets", "Database change logs"]),

    _t("APD-08", "APD", "Security monitoring of privileged activity",
       "Activity by privileged accounts is logged and reviewed periodically.",
       "Inappropriate privileged activity is detected.",
       "Misuse of privileged access goes unnoticed.",
       "Monthly", "IT-dependent manual",
       ["Privileged activity logging is enabled",
        "Logs are reviewed by someone independent of the privileged users",
        "Suspicious activity is followed up and documented"],
       ["Inspect logging configuration", "Walk through one log review"],
       ["For each sampled period, inspect the review sign-off",
        "For items flagged, inspect follow-up"],
       ["Logging configuration", "Signed log reviews", "Follow-up tickets"]),

    # ------------------------------------------------------------------- PC
    _t("PC-01", "PC", "Change authorization and approval",
       "Changes to applications, databases and infrastructure are documented and "
       "approved before being moved to production.",
       "Only authorized changes reach production.",
       "Unauthorized changes alter how financial data is processed.",
       "Event-driven", "Manual",
       ["Each change has a change request / ticket",
        "The change is approved by the appropriate business / IT approver (e.g. CAB)",
        "Approval is given before the change is deployed to production"],
       ["Inspect the change management policy",
        "Walk through one change from request to deployment"],
       ["Obtain a system-generated list of production changes (deployment logs) and check completeness",
        "For each sample, inspect the ticket and approval",
        "Compare approval date to deployment date"],
       ["Change management policy", "Production deployment log", "Change tickets with approvals"]),

    _t("PC-02", "PC", "Change testing",
       "Changes are tested, and test results are approved by users, before deployment.",
       "Changes work as intended before they go live.",
       "Untested changes cause processing errors.",
       "Event-driven", "Manual",
       ["Testing is done in a non-production environment",
        "Test results are documented",
        "User acceptance is signed off before deployment"],
       ["Walk through testing for one change", "Inspect the testing standard"],
       ["For each sampled change, inspect test evidence and UAT sign-off",
        "Confirm UAT sign-off date is before deployment"],
       ["Test scripts / results", "UAT sign-offs"]),

    _t("PC-03", "PC", "Segregation of development and production",
       "Developers cannot move their own changes to production; access to migrate "
       "changes is limited to authorized staff.",
       "Nobody can develop and deploy their own change.",
       "A developer deploys unauthorized code.",
       "Continuous (automated)", "IT-dependent manual",
       ["Development, test and production environments are separate",
        "Users who can deploy to production do not have developer access",
        "Access to deployment tools is restricted"],
       ["Inspect environment set-up", "Inquire about deployment roles"],
       ["Obtain users with production deploy access and developer access; check for overlap",
        "For sampled changes, compare developer to deployer"],
       ["Deploy-access user list", "Developer user list", "Deployment logs showing deployer"]),

    _t("PC-04", "PC", "Emergency changes",
       "Emergency changes are documented and approved after the fact within a set time.",
       "Even urgent changes are authorized and reviewed.",
       "Emergency path is used to bypass change control.",
       "Event-driven", "Manual",
       ["Emergency changes are flagged as such",
        "Retrospective approval is obtained within the policy timeline",
        "Emergency changes are tested or reviewed after deployment"],
       ["Inspect emergency change procedure", "Walk through one emergency change"],
       ["Obtain the list of emergency changes",
        "For each sample, inspect retrospective approval and its timing"],
       ["Emergency change list", "Retrospective approvals"]),

    _t("PC-05", "PC", "Configuration change monitoring",
       "Changes to key application configuration (e.g. tolerances, workflows) are "
       "logged and reviewed.",
       "Key settings are not changed without review.",
       "Configuration changes weaken automated controls.",
       "Monthly", "IT-dependent manual",
       ["Configuration change logging is enabled for key tables",
        "Logs are reviewed by an independent person",
        "Unapproved changes are investigated"],
       ["Inspect logging set-up", "Walk through one review"],
       ["For each sampled month, inspect review and follow-up"],
       ["Configuration change logs", "Signed reviews"]),

    # ------------------------------------------------------------------- CO
    _t("CO-01", "CO", "Batch job scheduling and monitoring",
       "Changes to job schedules are authorized, and job failures are tracked and "
       "resolved.",
       "Scheduled processing runs completely and accurately.",
       "Failed or changed jobs cause incomplete or wrong financial processing.",
       "Daily", "IT-dependent manual",
       ["Access to change the job scheduler is restricted",
        "Job failures generate alerts",
        "Failures are investigated and resolved, with evidence"],
       ["Inspect job scheduler access", "Walk through failure handling"],
       ["Obtain the job failure log for the period",
        "For each sampled failure, inspect the ticket and resolution"],
       ["Job scheduler access list", "Job failure log", "Incident tickets"]),

    _t("CO-02", "CO", "Data backup",
       "Financial data is backed up as scheduled and backup failures are fixed.",
       "Data can be recovered.",
       "Data loss without the ability to restore.",
       "Daily", "Automated",
       ["Backup jobs are scheduled per policy",
        "Backup failures are monitored and resolved",
        "Restore tests are done periodically"],
       ["Inspect backup configuration", "Walk through failure monitoring"],
       ["Inspect backup configuration (test of one)",
        "For sampled failures, inspect resolution",
        "Inspect restore test evidence"],
       ["Backup configuration", "Backup logs", "Restore test results"]),

    _t("CO-03", "CO", "Incident and problem management",
       "IT incidents affecting financial systems are logged, prioritized and resolved.",
       "Problems are fixed before they affect financial reporting.",
       "Unresolved incidents affect data integrity.",
       "Event-driven", "Manual",
       ["Incidents are logged in a ticketing tool",
        "Incidents are prioritized and assigned",
        "Incidents are resolved and closed with documentation"],
       ["Inspect incident procedure", "Walk through one incident"],
       ["Obtain the incident list for in-scope systems",
        "For each sample, inspect logging, priority and resolution"],
       ["Incident procedure", "Incident list", "Incident tickets"]),

    _t("CO-04", "CO", "Interface / data transfer monitoring",
       "Data interfaces between systems are monitored for completeness and errors are "
       "corrected.",
       "Data moves between systems completely and accurately.",
       "Lost or duplicated data between systems.",
       "Daily", "IT-dependent manual",
       ["Interface errors are reported automatically",
        "Errors are investigated and corrected",
        "Record counts / control totals are reconciled"],
       ["Inspect interface monitoring set-up", "Walk through error handling"],
       ["For sampled days, inspect error reports and corrections"],
       ["Interface error reports", "Reconciliation evidence"]),

    # ------------------------------------------------------------------- PD
    _t("PD-01", "PD", "New system implementation approval",
       "New systems or major upgrades are approved by management and go through a "
       "defined project / SDLC process.",
       "New systems are built and put in place in a controlled way.",
       "New systems do not process data correctly.",
       "Event-driven", "Manual",
       ["A project / SDLC methodology exists",
        "Business and IT management approve requirements and go-live",
        "Testing and user acceptance are signed off before go-live"],
       ["Inspect SDLC methodology", "Inquire about projects in the period"],
       ["For each in-scope project, inspect approvals, testing and go-live sign-off"],
       ["SDLC policy", "Project approvals", "Go-live sign-off", "Test results"]),

    _t("PD-02", "PD", "Data migration",
       "Data migrated to new systems is reconciled for completeness and accuracy and "
       "signed off.",
       "Data in the new system matches the old system.",
       "Migrated balances are incomplete or wrong.",
       "Event-driven", "Manual",
       ["A migration plan exists",
        "Record counts and control totals are reconciled between old and new systems",
        "Business owners sign off on the reconciled results"],
       ["Inspect migration plan", "Walk through reconciliation approach"],
       ["Inspect reconciliations and sign-offs; re-perform key totals"],
       ["Migration plan", "Reconciliations", "Sign-offs"]),

    _t("PD-03", "PD", "Post-implementation review",
       "After go-live, management reviews the system to confirm it works as intended.",
       "Issues after go-live are found and fixed.",
       "Go-live issues remain unresolved.",
       "Event-driven", "Manual",
       ["A post-implementation review is done within the set time",
        "Issues found are tracked to resolution"],
       ["Inquire about post-implementation reviews"],
       ["Inspect the review and issue tracking for each project"],
       ["Post-implementation review report", "Issue log"]),
]

DEMO_LIBRARY = tuple(LIBRARY)
LIBRARY.extend(build_templates(_t))
LIBRARY_BY_REF = {c["ref"]: c for c in LIBRARY}
