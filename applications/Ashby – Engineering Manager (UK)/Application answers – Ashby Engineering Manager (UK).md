# Ashby Engineering Manager (UK) – application answers
Drafts in my voice. Text in [square brackets] needs my own facts. The first answer depends on two real people, so it is a frame until I fill it in.

## Describe the best engineer you've worked with, someone else in your top 5, and the difference between the two
*Draft (about 250 words once filled)*

The best engineer I've worked with is [first name, role, company, year]. What made them exceptional was [one specific trait, not "smart and hard-working"]. The clearest example: [situation]. Most engineers would have [the expected response]. Instead they [what they actually did]. The outcome was [result, with a number if possible], and nobody was surprised along the way, because they [how they kept people informed without being asked].

Also in my top five is [first name, role]. Their strength was [a different trait]. [Two or three sentences: one concrete story.]

Both delivered without needing oversight, so autonomy is not what separated them. The difference was that [Name 1] [e.g. questioned the problem itself and found a simpler, better one], while [Name 2] [e.g. took the problem as given and executed it with unusual depth and reliability]. [Name 2] made the plan succeed. [Name 1] changed what the plan should have been. That is the reference point I hire and coach against now: [the signal I look for, e.g. "in a design review, do they ask what problem we are really solving before they ask how"].

### Notes for filling this in
- Pick two people whose difference is about judgement or how they work, not seniority or raw speed. Colin asks for depth because he wants to see my model of great engineering.
- One real story per person, with what others would have done instead. Concrete beats adjectives.
- No growth story ("they started junior and grew"). The question rules it out.
- Ashby rewards engineers who own a customer problem end to end and keep stakeholders informed without process. Choose traits that show I recognise that, if they are true of my people.
- Contrasts to test: widened the problem vs. executed it superbly; simplified vs. built for depth; pulled others up vs. delivered alone; knew when to cut scope vs. always shipped the full version.

## What is something you've built that you're particularly proud of?
*Draft (about 280 words once filled)*

At Peninsula Business Services I led the technical work to migrate about 7 million customer records from an acquired company's SAP system into our live Salesforce org. That org was shared by [number] companies in the group and was in use throughout the migration.

The SAP system was undocumented, so the first job was reverse-engineering it: [how I worked out the schema and business meaning, e.g. profiling tables and interviewing users]. The domain models were very different. SAP held customers across several account-level objects, which had to collapse into a single Salesforce account without losing relationships or creating duplicates against records already in the org.

I built the pipeline in SQL Server. SSIS and DBAmp brought SAP data into a relational staging area, where I did the transformation, deduplication and matching in SQL before loading it into Salesforce's object model. The hard parts were [e.g. matching rules for customers that already existed, preserving parent-child links across objects, and loading within Salesforce API limits without disrupting live users]. I handled them by [my approach, e.g. idempotent batches, reconciliation reports, dry runs into a sandbox].

The result: [e.g. cut-over in N days or weekends, error rate, records reconciled]. The acquired company's staff could work their customers in the same system as the rest of the group from [date], and [business impact, e.g. sales or service teams retired the SAP system].

I'm proud of it because [my honest reason, e.g. it was the first time I owned a problem with real business risk end to end, and the reconciliation approach I built became how the team handled later migrations].

### Notes on choosing the project
- Ashby's second interview is an hour-long deep dive, so pick the project I can talk about longest and in most technical detail.
- The migration is the strongest choice from my CV: business-critical, clearly mine, with real technical depth (undocumented source, domain-model mismatch, live target).
- Alternative: the Salesforce logging application used across three companies' orgs. Also mine, and it fits Ashby's "spot a pattern, build the automation" theme. It needs a clear user-impact story (failures caught, time saved).
- Avoid the AI software factory unless it is live with measured results. A design in progress reads as weaker for "something you built with real user impact".
