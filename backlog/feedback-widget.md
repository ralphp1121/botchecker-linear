# v2 backlog: Feedback-to-Linear widget

**Status:** Parked. Create it as a *Planned* Linear project on Day 7 and use this file as the project document.

## Problem
In v1, tester feedback comes in through a form and I copy it into Linear by hand. That's slow, and details get lost.
Linear's own web forms and email intake are paid features, so BotCheck needs its own intake.

## Proposal
A small "Feedback" button on the results page opens a form (message, optional email, auto-attached scanned URL and
scan ID). On submit, a server-side endpoint:
1. Creates an issue in the **SUP** team, in Triage, through the Linear GraphQL API, using an API key stored as a server secret.
2. Adds the label `Source: tester` and a description built from the **Support ticket** template.
3. Optionally finds or creates the Linear **customer** from the email and attaches the issue as a **customer request**.
4. Shows the user a confirmation: "Thanks. We read every message. If you left an email, we'll reply within 1–2 days."

Stretch: a Linear **webhook** that posts back to Slack `#botcheck-support` when a SUP issue is resolved, so I remember to
reply to the customer.

## Acceptance criteria
- The API key is never exposed to the browser. The endpoint is rate-limited and has a honeypot field to stop spam.
- If Linear's API fails, the feedback is still saved locally and retried later. The user never sees a raw error.
- No more than 1 Linear issue per submission. Duplicate submissions within 5 minutes are dropped. (The 250-issue cap still applies.)

## What it teaches (for the role)
Linear API authentication, GraphQL mutations, rate limits, webhooks and customer requests: the integration
questions a Product Support Specialist will get from customers who build on Linear.

## OpenSpec
Change ID when started: `bot-n-feedback-widget`. Seed: use the Proposal and Acceptance criteria sections above.
