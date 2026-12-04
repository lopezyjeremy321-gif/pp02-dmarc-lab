---
title: "DMARC to p=reject case study for law firms | Jeiperd"
description: "Case study with fictional data: a 9-sender law firm domain moves from DMARC p=none to p=reject in stages, with a rollback plan. Book a 15-min call."
url: "https://pp02-dmarc-lab.vercel.app/"
lang: "en"
updated: "2026-12-04"
---

# Moving DMARC from p=none to p=reject without losing legitimate email

Most domains publish DMARC and stop at p=none, so anyone can still send email pretending to be them. This lab reads the aggregate reports, finds every legitimate sender, fixes them, and only then tightens the policy, stage by stage.

## Six stages, each with a rule to move on

-

### Observe

14 days of reports to see every sender.
done
-

### Fix senders

Set up SPF/DKIM for every misconfigured sender.
now
-

### Quarantine 25%

Advance if ≥ 98% of legitimate mail stays aligned for 14 days.
next
-

### Quarantine 100%

Advance if no lost-mail complaints in 14 days.
next
-

### Reject 25%

Advance if rejections are only spoofing.
next
-

### Reject 100%

Final goal: the domain cannot be spoofed.
next

## What the reports show

3,752

messages analyzed

73%

of legitimate mail aligned

77

spoofed messages found

2

senders to fix first

## Sender inventory

| Sender | IPs | Messages | Aligned | Status |
| Google Workspace | 192.0.2.10 | 1,827 | 100% | aligned |
| Mailchimp | 192.0.2.31 | 609 | 0% | needs fixing |
| QuickBooks | 192.0.2.45 | 399 | 0% | needs fixing |
| HubSpot | 192.0.2.52 | 371 | 100% | aligned |
| SendGrid | 192.0.2.77 | 252 | 100% | aligned |
| Stripe | 192.0.2.60 | 140 | 100% | aligned |
| Amazon SES | 192.0.2.88 | 77 | 100% | aligned |
| desconocido 203.0.113.66 | 203.0.113.66 | 49 | 0% | spoofing |
| desconocido 198.51.100.23 | 198.51.100.23 | 28 | 0% | spoofing |

## Exact DNS change for the current stage
`_dmarc.ortega-lane.test TXT "v=DMARC1; p=none; rua=mailto:dmarc@ortega-lane.test; fo=1"`

## Rollback plan

If any legitimate email gets rejected, step back one stage (lower pct or return to quarantine) and fix that sender.

## How it works

- Reads DMARC aggregate (RUA) reports in XML, .gz or .zip, with a hardened parser (no external entities, size limits).
- Groups senders by who signs or passes SPF, and marks aligned, misconfigured or spoofing.
- Builds the staged plan with the exact TXT record for each stage and the condition to advance.

[Book a 15-minute call](https://cal.com/viralclip-studio/15min)

## Frequently asked questions

### How long do I watch DMARC reports before tightening the policy from p=none?

The lab starts with 14 days of reports to see every sender, and moves past quarantine 25% only if at least 98% of legitimate mail stays aligned for 14 days. Quarantine 100% advances only after 14 days without lost-mail complaints.

### What happens if a legitimate email gets rejected after moving DMARC to p=reject?

The rollback plan steps back one stage, lowering pct or returning to quarantine, and that sender gets fixed before moving forward again.

### Which DMARC report formats can the lab read?

Aggregate (RUA) reports in XML, .gz or .zip, with a hardened parser that uses no external entities and enforces size limits.

### Does the DMARC lab find senders like Mailchimp or QuickBooks that fail alignment?

Yes. It groups senders by who signs or passes SPF and marks them aligned, misconfigured or spoofing; in the demo, Mailchimp and QuickBooks were at 0% aligned and were the two senders to fix first.

### Does the lab give me the exact DNS record for each DMARC stage?

Yes. The staged plan includes the exact TXT record for each stage and the condition to advance to the next one.

### Is ortega-lane.test a real client domain?

No. It is a demo with fictional data, using the domain ortega-lane.test and documentation IP ranges; it is not a client project.

### What is DMARC in simple terms?

It is a DNS record where a domain owner tells mail providers what to do with messages that claim to come from the domain but do not pass aligned SPF or DKIM, and where to send reports.

### What is the difference between p=none, p=quarantine and p=reject in DMARC?

With p=none you only observe and failing mail is still delivered; p=quarantine asks receivers to treat it as suspicious, usually sending it to spam; p=reject asks them to refuse it.

### Why doesn't having DMARC at p=none protect my domain from spoofing?

Because p=none asks receivers to do nothing with failing mail: anyone can keep sending email pretending to be your domain. It is for observing, not blocking.

### What does it mean for an email to be aligned in DMARC?

That the visible sender domain (From) matches the domain signing with DKIM or the domain passing SPF. Passing SPF or DKIM with some other domain is not enough for DMARC.

### What is the difference between SPF and DKIM?

SPF says which servers may send mail for a domain; DKIM adds a cryptographic signature to the message that the receiver checks against a key published in DNS. DMARC builds on both.

### Why can a service like Mailchimp pass SPF and still fail DMARC?

Because it often passes SPF with the provider's own domain, not yours, so there is no alignment. In the demo, Mailchimp had 0% aligned mail.

### What is a DMARC aggregate report, or RUA?

It is an XML file that mail providers send to the domain summarizing what they received: which IPs sent, how many messages and whether they passed SPF, DKIM and DMARC. It does not include email content.

### How do I start receiving DMARC reports for my domain?

By publishing a TXT record at _dmarc.your-domain with p=none and an rua=mailto: address to receive them. That is exactly the record for the plan's observe stage.

### What is pct=25 for in a DMARC record?

It asks receivers to apply the policy to only part of the failing mail. If something breaks, only a fraction is affected and you roll back by lowering a number.

### What do adkim=s and aspf=s mean in the final DMARC stage?

They turn on strict alignment: the DKIM or SPF domain must exactly match the sender's domain, with no subdomains accepted. The plan only adds them in the final 100% reject stage.

### What are the six stages to go from p=none to p=reject?

Observe, fix, quarantine at 25%, quarantine at 100%, reject at 25% and reject at 100%. Each has its own TXT record and a rule for moving forward.

### How long does it take in total to bring a domain to p=reject?

There is no fixed date: each stage moves on only when it meets its rule, and several need 14 days of clean data. It depends mostly on how long each sender takes to fix.

### How do you fix a sender marked as needs fixing in the inventory?

By configuring SPF or DKIM so it aligns with your domain, usually by turning on that provider's domain authentication so it signs DKIM with your domain. That is the plan's fix stage.

### How does the lab tell spoofing apart from a legitimate but misconfigured sender?

If the provider is not recognized and none of its mail is aligned, it is marked spoofing; a known provider below 98% aligned is marked needs fixing; from 98% up, aligned.

### Which email sending services does the DMARC inventory recognize?

Google Workspace, Microsoft 365, Zoho Mail, Mailchimp, SendGrid, Amazon SES, HubSpot, QuickBooks, Stripe and Mailgun, identified by the domains that sign DKIM or pass SPF.

### Does this DMARC plan work if my email is on Microsoft 365 instead of Google Workspace?

Yes, the inventory recognizes Microsoft 365 just like Google Workspace, and the stages are the same: what changes is how DKIM is set up in each provider.

### What did the DMARC reports for the demo domain show?

3,752 messages analyzed, 73% of legitimate mail aligned, 77 spoofing messages from two unknown IPs and 2 senders to fix. The data is fictional.

### Why can't the demo domain move to quarantine yet at 73% aligned?

Because the rule requires at least 98% of legitimate mail aligned for 14 days. At 73%, moving to quarantine would send real Mailchimp and QuickBooks mail to spam.

### Why is the threshold to move forward 98% aligned rather than 100%?

To leave room for forwarded mail, which sometimes loses alignment even when the sender is set up correctly. Requiring 100% could leave the domain stuck at p=none.

### Why can email forwarding make SPF fail?

Because when forwarded, the message leaves from a server that is not in your SPF. DKIM usually survives if the message is not modified, which is why each sender should sign aligned DKIM.

### Is it safe to open DMARC reports that arrive from any sender?

They need careful handling, because an XML file with entities can read files or crash the process. The lab's reader uses defusedxml with no DTD or external entities and enforces size limits.

### How does the report reader protect against a compression bomb?

It caps each report at 20 MB uncompressed and only accepts a zip with a single XML inside, so a small file cannot balloon until it fills memory.

### Does the DMARC lab upload my reports to any server?

No. The demo is a static site with no server that processes nobody's data online; real reports are analyzed locally or on the client's machine.

### Is the DMARC lab open source, and can I run it myself?

Yes, the code is MIT licensed and runs on Python; it only needs defusedxml. The repository includes the scripts to generate the demo and the tests.

### Which mail providers do the demo reports come from?

They are fictional reports in the format of Google, Outlook and Yahoo, as XML, .gz and .zip, for the made-up domain ortega-lane.test.

### Why do the demo IPs start with 192.0.2 or 203.0.113?

Because they are ranges reserved for documentation (RFC 5737) that belong to no one. That way the demo does not point at any real company's IP.

### What happens to fake mail using my domain once I reach p=reject?

Providers that apply DMARC are told to reject it. That is the goal of the last stage: making domain spoofing stop working at those receivers.

### Does DMARC stop spam from reaching my own inbox?

No. DMARC protects your domain so others cannot use it when writing to third parties; spam you receive is filtered by your email provider.

### Does moving to p=reject ensure my emails land in the inbox?

No. Authenticated, aligned mail helps receivers trust it, but delivery also depends on reputation, content and each provider.

### Can a domain have two DMARC records?

It should not: there must be a single DMARC TXT record at _dmarc. With two, receivers may ignore the policy. That is why the plan edits the same record at each stage.

### I don't know which services send email with my domain, how do I find out?

With about 14 days of aggregate reports: they show every IP and provider that sent on behalf of your domain. The lab groups them into a sender inventory.

### How do I know when I can go from 25% reject to 100% reject?

When reports show that everything being rejected is spoofing and not legitimate mail. If a real sender shows up rejected, you step back to the previous stage.

### Does DMARC also apply to my domain's subdomains?

Yes, by default the domain's policy is inherited by subdomains unless the record sets a different one with the sp tag. It is worth checking before tightening.

### Does DMARC need email to pass both SPF and DKIM?

No. It is enough for one of them to pass and be aligned with the sender's domain. Still, it is best to have both set up correctly.

### Does the lab also read DMARC forensic reports?

No, it works with aggregate reports (RUA). Forensic or failure reports (ruf) carry details of specific messages and many providers do not send them.

### Why go through quarantine before reaching reject?

Because in quarantine failing mail usually goes to spam and can still be recovered; if a forgotten legitimate sender appears, the damage is smaller than with a rejection.

### How do I know if someone is spoofing my domain to send emails?

Aggregate reports show it as unknown IPs sending in your name with nothing aligned. In the demo, two unknown IPs sent 77 fake messages.

### Does the staged DMARC plan work for a law firm or a small business?

Yes, the process is the same for any domain. The demo simulates a fictional law firm sending from Google Workspace, newsletters, invoices and payments.

### How much does it cost to have you take my domain to p=reject?

The page does not publish a price. You can book a 15-minute call to talk about your domain and its senders.

### What happens in the DMARC observe stage?

You publish p=none with an rua address and collect 14 days of reports to see every sender before changing anything.

### What tests does the DMARC lab code have?

20 of 20 unit tests passing, covering the reader, XXE attacks, .gz and .zip files, size limits, the inventory, the plan and the page contrast.

### Where is the DMARC record published in DNS?

As a TXT record at the name _dmarc in front of your domain, for example _dmarc.ortega-lane.test in the demo.

### Which senders in the demo domain were already aligned?

Google Workspace, HubSpot, SendGrid, Stripe and Amazon SES were 100% aligned; only Mailchimp and QuickBooks still needed fixing.

### What could go wrong if I jump straight from p=none to p=reject without reviewing reports?

Legitimate mail from unaligned services, such as newsletters or invoices, could start getting rejected without warning. That is why the plan goes in stages with rules for moving on.
