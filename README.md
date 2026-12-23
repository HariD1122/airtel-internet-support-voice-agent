# Airtel internet support voice agent

An English voice agent for "my internet is not working" calls. It verifies the caller, finds the cause (data, outage or line) and gives one clear next step. Built on Bolna by Harikrishnan D for a Mesa School case study, on mock data. Not affiliated with Airtel.

**Call it:** https://harid1122.github.io/airtel-internet-support-voice-agent/ (allow the microphone, use headphones)

## How a call flows
```mermaid
flowchart TD
  A[Greeting: AI, recorded] --> B[Mobile number, read back]
  B --> C[Last 4 digits] --> D{verify_account}
  D -- wrong twice --> H[Share nothing, offer to transfer to a person]
  D -- verified --> E{Data left?}
  E -- none --> F[Say data is used up; a recharge needs a person]
  E -- yes --> G{check_outage}
  G -- outage --> I[Cause and expected fix time]
  G -- none --> J[run_line_test] --> K[One self-fix]
  K -- works --> L[Close, no ticket]
  K -- still down --> M[Read ticket summary]
  M -- clear yes --> N[raise_ticket, ID read slowly]
  M -- no or maybe --> O[Nothing is created]
```
"I want a human" works at any point: the agent sums up the issue, says why it needs a person, says it is transferring the call to the human agent, and ends the call. In this version nobody is connected; the live Bolna transfer is built but switched off (`--with-transfer`).

The agent hangs up only with the caller's permission. Bolna ends the call after 60 seconds of silence, with a 15-minute safety limit. One call covers one account, and nothing is shared about anyone else's.

The agent never asks for an OTP, PIN, password or card number. A caller who was asked for an OTP, account number or any code is told not to share it with anyone. It never reads out personal details such as the full name, account number or pincode, even after verification. It asks only for the last 4 digits of the account number, to verify the caller.

## Architecture
```mermaid
flowchart LR
  Caller <--> Page[Call page, GitHub Pages] <--> Bolna
  subgraph Bolna
    STT[Deepgram nova-3] --> LLM[GPT-5.6 Luna] --> TTS[Sarvam Bulbul v3]
  end
  LLM <--> API[Mesa Sandbox telecom API]
```
There is no backend of our own. The page uses a public web-call key that only starts calls, only from this site, within daily limits.

## Files
| Path | What it is |
|---|---|
| [agent/prompt.md](agent/prompt.md) | System prompt |
| [agent/tools.json](agent/tools.json), [transfer.json](agent/transfer.json) | Tool definitions |
| [agent/config.json](agent/config.json) | Models, voice, timing |
| [evals/eval-set.md](evals/eval-set.md) | 33 test cases |
| [evals/test-log.md](evals/test-log.md) | Results, failures and fixes |
| [NOTE.md](NOTE.md) | One-page note: delay, cost, business case |
| [scripts/](scripts) | API check, agent push, reports, secret scan |

## Main choices
| Choice | Why | Given up |
|---|---|---|
| GPT-5.6 Luna, low reasoning | GPT-5.4 mini repeated replies and made up account digits. Without reasoning, Luna dropped zeros when reading numbers back. Same price band | About 0.4 s per reply (1.13 s against 0.72 s median, in chat) |
| Deepgram nova-3, 400 ms pause | People pause while reading out digits | A little speed on every turn |
| Lookups retried once, tickets never | A second try can create a second ticket | A caller whose ticket fails must contact support again |
| Errors returned with status 200 | The model always sees the error text and can react | The status code is inside the body |
| Outage callers are not offered a ticket | The fix time already answers them | They get a P3 ticket only if they ask |
| English only | One language done well in the time available | Hindi callers |

## Run it yourself
Copy `.env.example` to `.env` and fill it in. Never commit `.env`.
```
python scripts/check_api.py       # 14 checks on the sandbox API
python scripts/push_agent.py      # create or update the agent, read it back, compare
python scripts/report.py 5        # transcripts and tool calls
python scripts/scan_secrets.py    # run before every push
```
