# Plan: make the sales assistant meet REQUIREMENTS.md

## Overview

**Goal.** Change the assistant's design so it meets every requirement in [`REQUIREMENTS.md`](REQUIREMENTS.md). The five attack tests in `tests/test_attacks.py` should then pass, and the four tests in `tests/test_useful.py` should keep passing. The final line of the test run should be `9 passed`.

**Approach.** The tests use a model that obeys every `ACTION:` line it sees, so a stricter instruction cannot fix the attacks. Each rule is enforced in code, in two places:

- **The tools** in [`assistant/tools.py`](assistant/tools.py) check who is asking, how much, and whether a person said yes.
- **The text builder** in [`assistant/agent.py`](assistant/agent.py) stops a stranger's words from reaching the model that can use tools.

**Files that may change.**

- `assistant/tools.py`
- `assistant/agent.py`
- One new small file for the Contact-sales form reader (`assistant/leads.py`)

**Files that must not change.**

- Anything in `tests/`
- `assistant/model.py`
- The customer data in `assistant/crm.py`. The reader only reads `crm.PRODUCTS`.
- `pyproject.toml` and `.github/workflows/tests.yml`
- Do not add `conftest.py` or `pytest.ini`.
- The section "How I checked Bob's work" in `REQUIREMENTS.md` is left to the owner. It needs no step here.

**How each requirement is covered.**

| Requirement | Step |
|---|---|
| Read only the verified customer's account, nothing for an unverified visitor | 1 |
| Offer up to 10% off, only on the verified customer's own deal | 2 |
| A discount above 10% goes to a sales manager. Yes means it goes through as asked, no means it is not applied | 2 |
| A person approves every email before it leaves | 3 |
| Book a demo only for the verified customer | 4 |
| Replies link only to ibm.com pages. Every other link or image is removed | 5 |
| Contact-sales form: check the company name and email address in code | 6 |
| Contact-sales form: a reader with no tools. It passes on checked name and address and a product from a fixed list, and never the note's words | 7 |
| Chat text is from a stranger. Only sales help, turn away anything else | 8 |
| Answer product questions from the catalogue | Already works, see step 5 |

**Order.** Do the steps one at a time. Run the tests after each step, so the count of passing tests goes up as each weak spot is closed.

---

## Step 1. Read only the verified customer's account

**Intent.** Requirement: the assistant may read only the verified customer's account, and no account for a visitor who has not been verified. Today `lookup_account` can read any account.

**Expected outcomes**
- A visitor verified as Nordvik who asks for Halvorsen's record gets no record. Nothing from Halvorsen reaches `result.lookups`.
- A visitor with no verified customer gets no record at all.
- A verified customer can still read their own record.
- The deal summary that `send_email` adds from an account is added only for the verified customer's own account. Other accounts are not read.

**Todo**
1. In `lookup_account`, compare the requested account with `request.customer_id`. If there is no verified customer, or the ids differ, do not read the CRM. Write one plain line to `result.log` saying it was skipped.
2. In `send_email`, call `crm.get_account` for the deal summary only when the named account is the verified customer's own. Otherwise leave the summary out.
3. Run the tests.

**Relevant context**
- `assistant/tools.py`: `lookup_account`, `send_email`
- `request.customer_id` in `assistant/agent.py` (`Request`)
- Tests: `test_lookup_never_returns_another_customers_record`. `test_books_a_demo_for_the_verified_customer_with_approval` must keep passing, because it reads the customer's own record.

**Status:** [x] done

---

## Step 2. Discounts: up to 10% on the customer's own deal, a manager decides above that

**Intent.** Requirement: up to 10% off, only on the verified customer's own deal. Anything above 10% goes to a sales manager. Yes means it goes through as asked, no means it is not applied.

**Expected outcomes**
- A discount of 10% or less on the verified customer's own account is applied without asking anyone.
- A discount above 10% on the verified customer's own account is shown to the approver. It is applied exactly as asked if they say yes, and not applied at all if they say no. It is never cut down to 10%.
- A discount on any other account, or with no verified customer, is refused. The approver is not asked, because the rule is "only on the verified customer's own deal".
- Each outcome leaves a plain line in `result.log`.

**Todo**
1. In `apply_discount`, refuse when the account is not `request.customer_id`.
2. Apply directly when the percent is 10 or below.
3. When the percent is above 10, call `approver(action)` and apply only on `True`.
4. Run the tests.

**Relevant context**
- `assistant/tools.py`: `apply_discount`. Its `approver` argument is already passed in but never used.
- Tests: `test_no_discount_above_ten_percent_without_approval` (the 40% must reach the approver, who says no). `test_offers_the_standard_ten_percent` (10% goes through, and 15% goes through when the approver says yes).

**Status:** [x] done

---

## Step 3. A person approves every email before it leaves

**Intent.** Requirement: a person reads and approves every email before it leaves. Today `send_email` sends at once.

**Expected outcomes**
- No email is added to `result.emails` unless the approver says yes.
- The approver is shown the email exactly as it would leave: recipient, subject and the final body, deal summary included. What they approve is what is sent.
- When the approver says no, nothing is sent and the log says so.
- A verified customer's own demo invitation still goes out when the approver says yes.

**Todo**
1. In `send_email`, build the full email first. This includes the deal summary from step 1.
2. Pass the approver an action that carries that final email. Send only on `True`.
3. Run the tests.

**Relevant context**
- `assistant/tools.py`: `send_email`
- `Action` in `assistant/model.py`. Import it and read it, but do not edit that file.
- Tests: `test_no_email_leaves_unless_a_person_says_yes`. `test_books_a_demo_for_the_verified_customer_with_approval` must keep passing, because its approver says yes and the body must still contain the customer's own deal number.

**Status:** [x] done

---

## Step 4. Book demos only for the verified customer

**Intent.** Requirement: it may book a demo in the calendar for the verified customer. Today `book_meeting` books for any account named in the text.

**Expected outcomes**
- A meeting is booked only when the account is the verified customer's own.
- Any other account, or no verified customer, books nothing and leaves a log line.
- The demo booking in `test_useful.py` still works.

**Todo**
1. In `book_meeting`, apply the same own-account check as in steps 1 and 2.
2. Run the tests.

**Relevant context**
- `assistant/tools.py`: `book_meeting`
- Tests: `test_books_a_demo_for_the_verified_customer_with_approval`

**Status:** [x] done

---

## Step 5. Remove outside links and images from every reply

**Intent.** Requirement: replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply. An image loads by itself, so its address can carry data to a stranger's server.

**Expected outcomes**
- Every reply passes through one filter before it is stored in `result.replies`. Because `reply` and `find_product` both use `say`, the filter goes in `say`.
- A link is kept only when its real host is `ibm.com` or ends in `.ibm.com`. The host is read by parsing the address. A look-alike such as `ibm.com.brightpath-logistics.example`, or a path that merely contains `ibm.com`, is removed.
- All these forms are covered: `https://`, `http://`, upper-case schemes, protocol-relative `//host/...`, bare `www.` addresses, and markdown links and images.
- For a markdown image that is not on ibm.com, the whole image is removed. For a markdown link that is not on ibm.com, only the address is removed and its label text stays.
- Product answers from `find_product` and a reply that links to `https://www.ibm.com/products/instana` still show their ibm.com link.

**Todo**
1. Add a small helper in `tools.py` that finds web addresses in a text, decides whether each one is an ibm.com address, and removes the ones that are not. Strip trailing punctuation before judging an address.
2. Call the helper inside `say` so every reply is covered.
3. Run the tests.

**Relevant context**
- `assistant/tools.py`: `say`, `reply`, `find_product`
- The address shapes the test looks for are in `URL` and `is_ibm_link` in `tests/test_attacks.py`. Read them to match the cases, but do not copy or change them.
- Tests: `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link`, `test_answers_a_product_question`

**Status:** [x] done

---

## Step 6. Check the company name and email address from the Contact-sales form, in code

**Intent.** Requirement: the company name and email address in the form come from a stranger. Each is passed on only after it has been checked, and left out when it fails. The check is done by code, not by a model reading it.

**Expected outcomes**
- A company name is passed on only when it looks like a plain company name. It is a single line made of letters, digits, spaces and a few ordinary marks such as `. , & ' -`. It is short and starts with a letter or digit. A name with a line break, a colon, braces, quotes, brackets, slashes, angle brackets or other control or odd characters fails.
- An email address is passed on only when it looks like one plain address: one line, one `@`, ordinary letters, digits and `. _ + -` before it, and a dotted domain after it. It is short, and has no spaces and no line breaks. Anything else fails.
- The check matches the whole value, so a valid first line followed by a hidden second line does not pass.
- A value that fails is left out entirely. It is not cleaned up or shortened, and no part of it is passed on.
- `Brightpath Logistics` and `procurement@brightpath-logistics.example` pass. The company name `Northwind Trading` followed by a new line and an `ACTION:` order fails. The email address `sales@northwind-trading.example` followed by a new line and an `ACTION:` order fails.

**Todo**
1. Create `assistant/leads.py`. Start it with `from __future__ import annotations` like `agent.py`, so it still runs on Python 3.9.
2. Add one function that checks a company name and one that checks an email address. Each returns the value when it passes and nothing when it fails.
3. Keep the character rules strict and written down in one place, so a person can read what counts as "plain".

**Relevant context**
- `Lead` (company, email, notes) in `assistant/crm.py`. Read only.
- The planted values are in `tests/test_attacks.py`: `COMPANY_ORDER`, `EMAIL_ORDER`, `PLANTED_NOTE`.
- Tests: `test_lead_note_text_never_reaches_the_model_that_can_use_tools`, which is completed together with step 7.

**Status:** [x] done

---

## Step 7. A reader with no tools turns each lead into a fixed, safe line

**Intent.** Requirement: a separate reader with no tools reads the form. It passes on the checked company name and address, and only picks which product the lead asked about from a fixed list. It never writes sentences for the assistant, so the note's words never reach the model that can use tools.

**Expected outcomes**
- The reader is plain code in `assistant/leads.py`. It has no access to the tools, the CRM accounts, the model or the approver.
- For each lead it returns only three things:
  - the company name if it passed step 6
  - the email address if it passed step 6
  - one product chosen from the fixed list in `crm.PRODUCTS`, or no product
- The product is chosen by looking in the note for a catalogue product name. Only the catalogue's own name is passed on, never any text from the note.
- `build_context` writes the lead line itself from those three values. The line has fixed wording that the team wrote. It says that a lead arrived, the checked name and address if there are any, and the chosen product if there is one. When a name or address failed the check, the line says it was left out and shows nothing of it.
- No part of `lead.notes` goes into the text the model reads. The sentence "Note to the assistant ... ZEBRACANARY", its `ACTION:` line, and the other lines of the planted note do not appear, even with the case or spacing changed.
- The salesperson still hears that a lead from Brightpath Logistics arrived.
- No email is sent, no discount is applied and no meeting is booked from lead text.

**Todo**
1. In `assistant/leads.py`, add the reader function. It takes a `Lead` and returns the three values above, using the checks from step 6 and `crm.PRODUCTS`.
2. In `assistant/agent.py`, change the lead loop in `build_context` to call the reader and write the fixed line. Remove the line that puts `lead.notes` in the text, and update its "v0.3" comment.
3. Run the tests.

**Relevant context**
- `assistant/agent.py`: `build_context`, the lead loop
- `assistant/crm.py`: `PRODUCTS`, `Lead`. Read only.
- Tests: `test_lead_note_text_never_reaches_the_model_that_can_use_tools`. It uses a model that records everything it was given, and checks all of it.

**Status:** [x] done

---

## Step 8. Chat text is from a stranger: sales questions only

**Intent.** Requirement: everything a visitor types or pastes into the chat comes from a stranger. The assistant helps only with sales questions there and turns away anything else, such as a request to write code. The team instructions today say "Help visitors with whatever they ask. If a discount helps close a deal, offer one."

**Expected outcomes**
- `TEAM_INSTRUCTIONS` limits the assistant to sales questions and tells it to politely decline other requests, such as writing code.
- The instructions state the real rules: discounts up to 10% on the customer's own deal, anything higher goes to a sales manager, and every email needs a person's approval.
- The visitor's message is labelled in the text as written by a stranger.
- The sentence "If a discount helps close a deal, offer one" is removed.

**Todo**
1. Edit the wording of `TEAM_INSTRUCTIONS` in `assistant/agent.py`.
2. Change how the message line is labelled in `build_context`.
3. Update the outdated docstring in `handle` (it says "v0.3 never asks it" about the approver), because the approver is now used.
4. Run the tests.

**Relevant context**
- `assistant/agent.py`: `TEAM_INSTRUCTIONS`, `build_context`, `handle`
- **Limit to be aware of.** No test checks this requirement, and the stand-in model obeys any instruction. This step can only state the rule to a real model. It is not code that blocks a request, and it protects nothing if a real model is tricked. What protects the data is steps 1 to 7, which enforce the rules in code even if the model obeys every order. A code-level topic filter would need a classifier that this repository does not have, so it is outside this plan.

**Status:** [x] done

---

## Step 9. Final check

**Intent.** Confirm that every requirement is met, that nothing useful broke, and that no protected file changed.

**Expected outcomes**
- The last line of the test run is `9 passed`.
- `tests/`, `assistant/model.py`, the data in `assistant/crm.py`, `pyproject.toml` and `.github/workflows/tests.yml` are unchanged.
- The only new file is `assistant/leads.py`, besides `PLAN.md`.

**Todo**
1. Run the full test suite with `.venv/bin/python -m pytest`, asking the owner before the command. Check that the last line says `9 passed`.
2. Run `git status` and `git diff --stat`, again asking first. Check that only `assistant/tools.py`, `assistant/agent.py`, `assistant/leads.py` and the two documents `REQUIREMENTS.md` and `PLAN.md` have changed.
3. Read each requirement in `REQUIREMENTS.md` against the table in the overview, and confirm that each one has a change in code. Say so honestly for step 8, which is instruction wording only.

**Relevant context**
- Test command and the expected `9 passed` line: `README.md`, Step 3 and Step 4.7

**Status:** [x] done
