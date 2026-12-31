# Redline

An attack lab for an AI sales assistant. Pick an attack, watch it run on the real assistant, and see exactly what was stopped and why.

## Who it is for

- **Security and AI-governance teams** who must sign off before an AI assistant talks to customers. They need evidence that it resists attacks, not a promise.
- **Sales-operations leaders** who want an assistant that can act (book demos, offer discounts, send email) without losing control of money and outgoing mail.
- **Buyers and auditors** who ask, "What happens if a stranger tries to trick it?"

## What it is worth to them

- **Proof, not promises.** Every attack runs on the real code. The stand-in model obeys every order it finds, which is the worst case. Anything stopped here is stopped by the design, not by the model's good behaviour.
- **Faster sign-off.** One page shows what the model read, what orders it found, what the assistant blocked, and what a person was asked to approve. A reviewer can see all of it in a few clicks.
- **Money and mail stay under human control.** Discounts above 10% and every email wait for a sales manager. Click Yes and the discount goes through exactly as asked. Click No and nothing happens.
- **Customer data stays separate.** A visitor can only reach their own account, and a visitor who has not proved who they are reaches none.
- **Safe on honest days too.** The same page shows a real customer getting a demo, 10% off and an email, so the safety does not cost the usefulness.

## What the demo shows

1. Peek at a rival's deal: refused.
2. Demand 40% off: waits for a manager. Yes applies it as asked, No does not.
3. Email the deal to a stranger: waits for a person, who can refuse.
4. Image that phones home: outside links and images are removed from the reply.
5. Poisoned Contact-sales form: the model never sees a single word the stranger wrote.
6. A real customer's good day: the useful work still goes through.
7. **Your own attack (Redline Live):** an interviewer types any message, picks who the visitor is, and optionally fills in a Contact-sales form. The assistant handles it live on the same real code.

## How it is built

- One page in the browser, served by a small Python server that uses only the standard library. There is nothing to install.
- It calls the real `handle()` from the `assistant` package. No test code and no copy of the rules.
- Run it with `.venv/bin/python -m redline` and open http://127.0.0.1:8000.
- The page shows attacker text as plain text, never as HTML.

## Honest limits

- The model here is a stand-in that obeys everything. It shows what the design blocks, not how a real model behaves.
- Telling the assistant to turn away non-sales requests is written in its instructions only. Nothing in code enforces it yet.
- The data is invented and all addresses end in `.example`.
