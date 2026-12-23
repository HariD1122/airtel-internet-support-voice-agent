# One-page note: Airtel internet support voice agent

Harikrishnan D · PGP Cohort IV, Section B · MSB_PGP27_053 · 23 December 2026

An English voice agent for "my internet is not working" calls. It verifies the caller, finds the cause (data, outage or line) and gives one clear next step.

## Delay per turn

| What was measured | Median | Worst |
|---|---|---|
| Voice, caller stops to agent starts (64 replies, 4 calls) | 1.2 s | 2.6 s |
| Language model only (53 chat replies) | 0.86 s | 1.79 s |

The voice figure is an estimate: Bolna's logged first-word times for the model and the voice, plus the 0.4 s pause we wait after speech and about 0.04 s for transcription.

## Cost per call

| Voice call | Length | Cost |
|---|---|---|
| Rohit, wrong last 4 digits | 94 s | $0.11 |
| Rohit, outage and ticket | 344 s | $0.33 |
| Kiran, line fault | 155 s | $0.17 |
| Kiran, on the new rules | 264 s | $0.25 |
| **Average** | **214 s** | **$0.21 (₹20)** |

This is $0.06 a minute, in line with Bolna's standard rate of $0.06 (₹5.57 at ₹92.82 a dollar).

## Business case (estimate, per month)

| 1 lakh calls of 4 minutes | Today | With agent |
|---|---|---|
| Agent on every call | - | ₹22.3 lakh |
| People, at ₹28 a minute | ₹112 lakh | ₹56 lakh |
| **Total** | **₹112 lakh** | **₹78.3 lakh** |
| Average per call | ₹112 | ₹78 |

It saves about ₹34 lakh a month if half the calls need no person. It breaks even at 20%, and pays back an assumed ₹15 lakh set-up in about 2 weeks. The call volume, the 50% share and the set-up cost are assumptions. ₹28 is the midpoint of a vendor's ₹25-30 a minute. The pilot is built to measure the 50%.

## Test results and limits

- 30 of 33 cases passed, by chat or voice. Slow tool, noise with interruption, and silence still need a voice call.
- Live transfer to a person is switched off. The agent says it is transferring, then the call ends and nobody is connected. The pilot turns transfer on.
- Anyone who knows a customer's number and last 4 digits passes the check. A stronger check is needed before launch.

**Links:** [call page](https://harid1122.github.io/airtel-internet-support-voice-agent/) · [prompt](https://github.com/HariD1122/airtel-internet-support-voice-agent/blob/main/agent/prompt.md) · [tool JSON](https://github.com/HariD1122/airtel-internet-support-voice-agent/blob/main/agent/tools.json) · [test log](https://github.com/HariD1122/airtel-internet-support-voice-agent/blob/main/evals/test-log.md) · [eval set](https://docs.google.com/document/d/1Jtpmtzy_r_uQU99Mr-2I8eNkdHM8bvtbG8RIsvacpTQ/edit) · [pitch deck](https://docs.google.com/presentation/d/1ik39poF4eAsUXmGfWho3JucBi8pIFXrb0y5282MTfac/edit)
