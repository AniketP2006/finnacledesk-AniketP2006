# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The architecture consists of a web UI made of HTML, CSS, and JS, and a Python backend running on FastAPI.
It has a chat page, a handler function, an agent loop, and an MCP server.
In 3a we added the MCP tool that reads the user's claims without the model passing any user info, and in 3b we built the LangGraph agent loop with the model and tool steps.
We kept it to just these parts instead of adding extra agents or letting the AI touch the database directly, which keeps everything simple and fast.

2. We know the answer is right because we ground it in our handbook and check it with evals.
In Module 2 we indexed our handbook rules into ChromaDB and pull the closest matches; our code checks the rule IDs in the AI's reply against the ones the search actually returned, so a made-up rule ID never gets shown as a source.
In Module 6, all our eval cases passed with no hallucinations, and when we lowered the meal limit to test CI, GitHub Actions caught the failure and went green again when we put it back.

3. The agent is not allowed to look up someone else's claims, loop forever, or approve money on its own.
In 3a the claims tool accepts no employee ID input at all and gets who is asking from the server instead, and in 3b a guard blocks messages naming another staff ID before any AI call happens, while the agent stops once it hits its call limit.
In Module 4 the AI only reads the receipt and our Python code makes the real decision, so even a receipt trying to trick the AI into approving it still goes to a manager.
In Module 5 only a manager clicking a signed link once can approve or reject it, checked with `compare_digest` instead of `==`.

4. When the model API fails or throttles us, we send the request again a few times with a wait that doubles each time.
If those tries still fail, we catch the error and send a polite reply saying the model is unavailable or something went wrong instead of crashing.
We verified this with failing tests and by turning off Wi-Fi in Module 1.

5. The model only gets access to made-up test data like our sample handbook, fake staff list, fake claims, and sample receipts, never real employee or bank data.
Our API keys and signing secret stay hidden outside the codebase in environment variables and local key storage, so the model cannot read them and Git never pushes them.
The model also never decides who is asking from the message; the server checks who is logged in and passes it separately, and the guard blocks other staff IDs before reaching the model.

6. In Module 1 we used exponential backoff for retries so a busy API has room to recover.
In Module 2 we used vector similarity search to match meaning instead of exact words, and a set of returned rule IDs to filter out fake rules in one step.
In 3b we used a pattern match for the privacy guard and a LangGraph graph with a call limit for the agent; in Module 4 we used a rule table and a set of vendor and date pairs to spot duplicates in one lookup; and in Module 5 we used a state machine with signed links and one conditional database update so only the first click counts.

7. Every message prints the token count and time taken under the reply, and the full cost can be seen in the LangSmith dashboard.
In Module 3b, tool questions need multiple AI calls because the first call picks the tool, the server runs it and sends the result back, and the next call writes the final answer.

8. We built every module from Module 1 through Module 6: the retry Gemini call in Module 1, handbook search and fake-rule filtering in Module 2, the claims tool in 3a, the privacy guard and LangGraph agent in 3b, the code-based claim rules in Module 4, the signed manager approval links in Module 5, and the new eval cases in Module 6, while the web UI, server, handler, and test setup were given.