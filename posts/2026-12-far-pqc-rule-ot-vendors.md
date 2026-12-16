---
title: "Before the FAR post-quantum rule: what OT vendors should be ready to answer"
series_slot: December 2026
issue: 4
published: "2026-12-03"
author: Friday Ogochukwu Ikwuogu
license: CC BY 4.0
status: published
doi: "10.5281/zenodo.24781039"
summary: |
  EO 14412 directs the FAR Council to propose, by about December 19, 2026, a rule requiring covered contractors to comply with post-quantum FIPS by December 31, 2030. Written before that proposal, this note does not predict the rule's text. It explains why a federal contracting rule will reach pipeline control rooms through the OT vendors that also sell to federal customers.

  It sets out six questions vendors should be ready to answer: where their products use public-key cryptography, which uses can change by update, which FIPS 140-3 modules they rely on, whether they support hybrid key exchange, how firmware is signed, and what happens to products already in the field. It closes with actions operators can take now and the open questions to watch in the proposal, including the undefined term "covered contractor."
keywords:
- post-quantum cryptography
- Executive Order 14412
- Federal Acquisition Regulation
- supply chain
- operational technology
- pipeline security
- FIPS 140-3
- OT vendors
- procurement
- critical infrastructure
supplements: []
---

# Before the FAR post-quantum rule: what OT vendors should be ready to answer

Executive Order 14412 gives the Federal Acquisition Regulatory Council 180 days from June 22, 2026 to propose a rule. That puts the deadline around December 19, 2026, a little over two weeks after this post. The rule would require "covered contractors" to comply by December 31, 2030 with the FIPS standards that incorporate post-quantum algorithms.

This post is written before that proposal appears. It does not predict the rule's text. It asks a narrower question: whatever the final wording, what will the vendors that supply pipeline operators need to be able to answer, and what should operators start asking them now?

## What the order actually says

Section 6 of the order does three things relevant to suppliers:

- It directs the FAR Council to propose a rule requiring covered contractors to comply with applicable post-quantum FIPS by **December 31, 2030**.
- It directs NIST to speed up the Cryptographic Module Validation Program, the process that certifies cryptographic modules as FIPS 140-3 compliant.
- It directs the FAR Council, within 270 days, to propose rules on vulnerability disclosure programs that include cryptographic vulnerabilities.

The order does not define "covered contractor." That definition, and how far it reaches into subcontractors and commercial off-the-shelf products, will be settled in the rulemaking. It is the single most important open question for OT vendors.

Note one more detail. Agencies get two dates: 2030 for key establishment and 2031 for digital signatures. Section 6 names only 2030 for contractors. Whether the final rule keeps a single date or splits it the same way is another thing to watch.

## Why a federal contracting rule reaches pipeline control rooms

Most pipeline operators are not federal contractors. Their vendors often are. The companies that make SCADA platforms, historians, firewalls, VPN gateways, remote-access tools, and industrial networking equipment also sell to federal agencies, the Department of Defense, national laboratories, and federally owned utilities.

A vendor that must deliver post-quantum products to federal customers by 2030 is unlikely to maintain a separate classical-only product line for everyone else for long. The likely effect for operators is indirect: post-quantum options will appear in the products they already buy, on a federal timeline, and support for older firmware may end sooner than their asset plans assume.

That cuts both ways. It is good news for operators who need suppliers to move. It is a planning risk for operators whose field equipment stays in service for decades and cannot accept the new algorithms.

## Six questions vendors should be ready to answer

These are the questions I would expect a federal buyer to ask once a rule exists. They are also the questions a pipeline operator can ask today, without waiting for anyone.

**1. Where does your product use public-key cryptography?**
Every protocol, every certificate, every signed update. This is the cryptographic bill of materials that EO 14412 asks CISA and NIST to define, which is the subject of the March 2027 issue of this series.

**2. Which of those uses can change algorithm by software or firmware update?**
This splits a product's exposure into a configuration problem and a hardware problem. Hardware security modules, secure elements, and boot ROMs are the usual hard cases.

**3. Which cryptographic modules does the product rely on, and what is their FIPS 140-3 validation status?**
A post-quantum algorithm in an unvalidated module may not meet a requirement written around "applicable FIPS." Vendors should know which module validation they depend on and when it will cover ML-KEM (FIPS 203) and ML-DSA (FIPS 204).

**4. Do you support hybrid key exchange, and in which protocols?**
TLS hybrid groups such as X25519MLKEM768 are already in mainstream libraries. IPsec and OT-specific protocols are further behind. A specific answer per protocol is more useful than "on our roadmap."

**5. How are your firmware and software updates signed, and what is the plan for that signing key?**
The signing root is the hardest thing to replace and the longest-lived. That is the subject of the February 2027 issue.

**6. What will happen to products already in the field?**
Which current models will receive post-quantum updates, which will not, and when will the vendor say so? An end-of-support date for quantum-vulnerable firmware is the number an operator's capital plan actually needs.

## What operators can do this month

1. **Send the six questions to your top ten OT vendors** in writing, and keep the answers with your asset inventory. The first round of answers matters less than starting the record.
2. **Add post-quantum language to new purchase specifications.** For example: the supplier identifies all public-key cryptography in the product, states whether each use is upgradeable in the field, and commits to supporting NIST post-quantum standards by a stated date.
3. **Ask about FIPS 140-3 module validation** wherever a product's cryptography protects a Critical Cyber System, as defined in your TSA Cybersecurity Implementation Plan.
4. **Read the proposed rule when it is published** and submit comments. A proposed rule invites public input, and operators' experience with long-lived OT equipment is exactly the input a federal contracting rule is likely to lack.

## What to watch for in the proposal

- How "covered contractor" is defined, and whether it reaches subcontractors and commercial products.
- Whether the rule sets one compliance date or separates key establishment from signatures.
- Whether it requires a cryptographic inventory or bill of materials from suppliers.
- How it treats products already delivered.
- Whether it allows exceptions for equipment that cannot be upgraded.

I will return to the rule once the proposal is public.


## Advisory Watch

*Added December 15, 2026, after this issue was released. The issue's PDF and Zenodo archive hold the original text without this section. Scores use data from the access date given below, not from the release date.*

CISA released 11 new ICS advisories listing the Energy sector between November 3, 2026 and December 2, 2026. These are the top five, ranked with [icsprio](https://github.com/foikwuogu/icsprio), an open tool that scores each CVE from 0 to 100 using CISA's Known Exploited Vulnerabilities catalog, FIRST's EPSS exploitation likelihood, and CISA's SSVC decision points. Each advisory is ranked by its highest-scoring CVE.

| # | Advisory | Vendor | CVEs | Known exploited | Highest CVSS | icsprio score |
|---|---|---|---|---|---|---|
| 1 | [ICSA-26-316-01](https://www.cisa.gov/news-events/ics-advisories/icsa-26-316-01): Siemens Building Automation and Energy Products | Siemens | 2 | **Yes** | 9.8 | 90 (Critical) |
| 2 | [ICSA-26-316-02](https://www.cisa.gov/news-events/ics-advisories/icsa-26-316-02): Siemens Desigo, Gridscale | Siemens | 1 | **Yes** | 9.8 | 90 (Critical) |
| 3 | [ICSA-26-321-03](https://www.cisa.gov/news-events/ics-advisories/icsa-26-321-03): Siemens Industrial Automation Software Products | Siemens | 1 | **Yes** | 9.8 | 90 (Critical) |
| 4 | [ICSA-26-323-03](https://www.cisa.gov/news-events/ics-advisories/icsa-26-323-03): libumqtt | libumqtt | 1 | No | 8.6 | 30 (Medium) |
| 5 | [ICSA-26-335-01](https://www.cisa.gov/news-events/ics-advisories/icsa-26-335-01): WAGO OS Linux | WAGO | 2 | No | 8.8 | 24 (Low) |

Check whether any of these products are in your Critical Cyber Systems, and read each advisory's mitigations before patching: OT updates need testing and an outage window. A high score means act first, not act without planning.

*Method: CISA ICS advisories (CSAF 2.0) first released in the window whose critical-infrastructure sectors include Energy; scored with icsprio 1.0.0 default weights ([doi:10.5281/zenodo.22732040](https://doi.org/10.5281/zenodo.22732040)); data accessed 2026-12-15. The full ranked list is in [issue-04.csv](https://github.com/foikwuogu/quantum-safe-pipeline-notes/blob/main/code/advisory_watch/issue-04.csv).*

---

*Views are my own and do not represent any employer or client. This post uses only public sources, was written before the FAR proposal was published, and is not legal advice.*

**Sources**

- The White House, [Securing the Nation Against Advanced Cryptographic Attacks (EO 14412)](https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/), June 22, 2026, Section 6.
- Skadden, [New Executive Orders and Government Strategy Advance US Quantum Innovation and Mandate Post-Quantum Cryptography Transition](https://www.skadden.com/insights/publications/2026/06/new-executive-orders-and-government-strategy), June 2026.
- Qtonic Quantum, [Washington Just Ordered a Quantum Rule for "Covered Contractors." Nobody Can Say Yet If That's You.](https://qtonicquantum.substack.com/p/washington-just-ordered-a-quantum), July 9, 2026.
- NIST, FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA), August 2024; FIPS 140-3, *Security Requirements for Cryptographic Modules*.
- Ikwuogu, F. O., "What EO 14412 means for a pipeline operator's certificate inventory," *Quantum-Safe Pipeline Notes*, issue 01, 2026. [https://doi.org/10.5281/zenodo.23130001](https://doi.org/10.5281/zenodo.23130001)
- Ikwuogu, F. O., *icsprio: ICS vulnerability prioritization* (software). [https://doi.org/10.5281/zenodo.22732040](https://doi.org/10.5281/zenodo.22732040)
- CISA, [ICS Advisories](https://www.cisa.gov/news-events/ics-advisories) (CSAF 2.0, [github.com/cisagov/CSAF](https://github.com/cisagov/CSAF)), and [Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog).
