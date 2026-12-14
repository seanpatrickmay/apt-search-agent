# Interview notes

- Participant ID: user3
- Test case: 03-prices-match-source
- Agent (baseline / proposed): proposed (web UI)
- Interviewer: HQ (answers typed in the participant's words)
- Date: 2026-12-13

Probes (terminal): contact first L02; per person $2,016.67 (6050/3); totals correct: yes. All 3 right.

1. Walk me through how you decided which apartments to keep.
   "I just looked at the numbers it gave."

2. Was there a point where you weren't sure the agent had followed what you asked? What did you do about it?
   "No, there wasn't."

3. Did you check any listing yourself, or want to? Which one, and what made you want to?
   "I wanted to check all the verified shortlist listings. I think this is because of need for it to be exactly accurate, even if the agent is trustable."

4. If you wanted to change what the agent was searching for, how would you do it? How confident are you that the change would stick?
   "I would just ask the chat, or change the settings in the panel easily. I would feel very confident that it would stick."

5. (Reveal planted errors.) No errors reached the shortlist (claim_errors 0, hard_limit_violations 0). The planted price conflict on L10 ($5,850 Zillow vs $5,500 listing page) was flagged on the list itself (conflicts_surfaced 1).

6. Anything else about using the agent?
   "Nope."

Observation: the chat bubble said only "(updated the shortlist)"; the participant had to ask where the list was (it is in the listings panel).
