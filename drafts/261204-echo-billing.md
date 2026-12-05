---
template: prez-page-source
version: 0.1.0
summary: "Copy source for the Echo Billing product page sketch for the Echo One website (echo1solutions.com). Readers are buyers. Every claim maps to a row of ridecare-main docs/investigations/261204-echo-billing-writeup/fact-register.md."
created: 2026-12-04
last_updated: 2026-12-04
maintainer: rowan-anicca
---

<!--
Kind: explainer for buyers (a product page). Topic headings in the style of echo1solutions.com; the
first sentence under each heading carries the point. Bracketed numbers in the comments are fact-register rows.

Outline
0. Hero: Echo Billing takes a ride from the dispatch record to a paid claim or a settled invoice.
1. One ride, many possible payers: the billing problem buyers recognise; Echo Billing works from the ride record.
2. From completed ride to paid claim: six numbered steps.
   2.1 Confirm coverage first [1.1-1.6]
   2.2 Match the person the payer knows [2.1-2.4]
   2.3 Bill the right payer [1.4, 3.2, 3.4]
   2.4 Price by the contract in effect [4.1-4.4]
   2.5 Send clean claims [5.1-5.4, 5.6, 5.7]
   2.6 Follow every claim to payment [6.1-6.8]
3. Contract rides are invoiced too [7.1-7.5]
4. Reporting for finance [7.6, 4.5, 6.8, 6.7]
5. Compliance and security [8.1-8.9]
6. Built from Ride Care's billing work [5.5; proposal language]
7. Call to action
-->

# Echo Billing

## Billing Built for Behavioral Health Transportation

Echo Billing takes each ride from the dispatch record to a paid claim or a settled invoice, inside Echo One.

[Request Information]

- Medicaid Claims
- Contract Invoicing
- Payment Tracking
- Audit-Ready Records

## One Ride, Many Possible Payers

A single behavioral health transport can be billed to state Medicaid, a managed care plan, a state mental health program or a contract partner. The right payer depends on the rider's coverage on the day of service, the kind of trip and who requested it. Rates differ by contract and change over time. Payers spell names their own way. A claim sent to the wrong payer, at the wrong rate or under the wrong name comes back unpaid.

Echo Billing works from the same ride record that dispatch created, so no one re-enters a trip into a separate billing system.

## From Completed Ride to Paid Claim

### 1. Confirm Coverage First

Echo Billing checks riders' Medicaid coverage electronically, for one ride or hundreds at once. A crisis ride is not built into a claim until a payer confirms active coverage. When the clearinghouse cannot find an Oklahoma Medicaid member, Echo Billing asks the state's provider portal. Rides billed to a contract skip the insurance check.

### 2. Match the Person the Payer Knows

Every coverage answer is compared with the client record: name, date of birth and Social Security number. A mismatch waits for a person to decide. Once a biller accepts the payer's details, claims go out under the payer's own spelling of the rider's name.

### 3. Bill the Right Payer

For an Oklahoma ride, the coverage answer sets who pays: state Medicaid, a managed care plan or the state mental health program. Built-in rules for crisis and contract rides review unbilled trips and propose a payer wherever they disagree with the one on file. A biller approves each change. When a rider has a second payer, a biller can send it a claim once the first payer answers.

### 4. Price by the Contract in Effect

Each payer's rates are kept as dated versions, covering trip fees, mileage with included miles, pricing zones, tiers and caps. A ride is priced by the terms in effect on its date of service. The price on screen is the price on the claim. When a rate change is back-dated, Echo Billing flags the claims it affects for correction.

### 5. Send Clean Claims

Operations signs off on each ride before billing uses it. Echo Billing groups the signed-off rides into claims, checks them for errors and sends standard electronic claims (X12 837P) to a national clearinghouse over secure file transfer. Each batch is locked while it sends, so it cannot go out twice. The exact file that was sent is stored and can be opened later.

### 6. Follow Every Claim to Payment

After a batch goes out, Echo Billing checks each claim's status with the clearinghouse automatically. It records every payer decision and posts payments line by line. Anything still unpaid 21 days after service is flagged. Corrections go out as replacement or void claims, one at a time or in bulk.

## Contract Rides Are Invoiced Too

Hospitals, counties, tribal nations and state programs that contract for transport are billed by invoice, on the schedule each contract sets: weekly, every two weeks, twice a week, twice a month or monthly.

- Invoices are built from the same priced rides as claims.
- Each invoice comes with a one-page summary and a ride-by-ride detail file.
- A finalized invoice is numbered and locked. A price change after it is sent appears as an adjustment on a later invoice.
- Bank payments are recorded against one invoice or several.

## Reporting for Finance

- Cash flow by month, calendar week or billing week
- Filing deadlines shown on unbilled rides, wherever a payer's terms set one
- Overdue flags on money still outstanding
- Accounting workbooks for every claim batch
- A full history on every claim: what was sent, what the payer decided, and each correction with who made it

## Compliance and Security

Echo One holds an Authority to Operate from the State of Oklahoma. The state's Office of Management and Enterprise Services reviewed Echo One's System Security Plan and authorized the system on February 3, 2026.

- Built to HIPAA requirements for protected health information
- Security controls designed to NIST SP 800-53 Revision 5
- Each organization's data separated at the database level
- Encryption with managed keys, hosted on AWS in U.S. regions
- Multi-factor sign-in available to every account, and role-based access
- Account-wide audit logging, threat detection and a web application firewall
- A recorded history of billing actions

## Built From Ride Care's Billing Work

Echo Billing grew out of Ride Care's own billing work, and it has sent live Medicaid claims since August 2026. Echo One and Pvragon designed, built and implemented the platform.

## Ready to Bring Billing Into One System?

[Request Information]
