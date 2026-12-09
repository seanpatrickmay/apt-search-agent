#!/usr/bin/env python3
"""Run one test-case session: a user (LLM-simulated or a real person) chats with the agent.

Both modes use the same channel. Every user message, whoever wrote it, is sent to the agent
with the same `pi -p --continue` call, so the agent cannot tell the two modes apart.

Environment:
  CASE   case folder name under /task/cases (required)
  MODE   sim (LLM plays the user) | human (a person types)       default: sim
  AGENT  folder under /task/agents with system-prompt.md        default: baseline
  OUT    output folder                                           default: /output
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

CASE = os.environ["CASE"]
MODE = os.environ.get("MODE", "sim")
AGENT = os.environ.get("AGENT", "baseline")
OUT = os.environ.get("OUT", "/output")
PI_MODEL = os.environ.get("PI_MODEL", "ollama/qwen3.5-studio")
PI_THINKING = os.environ.get("PI_THINKING", "low")
SIM_MODEL = os.environ.get("SIM_MODEL", "qwen3.5-studio")
OLLAMA = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434")

case = json.load(open(f"/task/cases/{CASE}/case.json"))
system_prompt_file = f"/task/agents/{AGENT}/system-prompt.md"
# Optional per-agent code checks. The baseline ships none, so its runs are unchanged.
checker_file = f"/task/agents/{AGENT}/checker.py"
transcript_path = os.path.join(OUT, "transcript.jsonl")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def record(role, text, source):
    with open(transcript_path, "a") as f:
        f.write(json.dumps({"timestamp": now(), "role": role, "source": source, "text": text}) + "\n")


def start_site():
    """Start the mock listing site as root; the agent can query it but cannot read its data file."""
    site = subprocess.Popen([sys.executable, "/task/site/server.py"],
                            env={**os.environ, "TOOL_LOG": os.path.join(OUT, "tool_log.jsonl")})
    for _ in range(50):
        try:
            urllib.request.urlopen("http://127.0.0.1:8765/search?area=__ping__", timeout=1)
            break
        except Exception:
            time.sleep(0.1)
    # The readiness ping above is not an agent action; start the log fresh.
    open(os.path.join(OUT, "tool_log.jsonl"), "w").close()
    return site


def agent_turn(message, first):
    # Run pi as the unprivileged `agent` user. It can run `listings` and `commute`, but it cannot
    # read the answer key (/task/site), the case config (/task/cases), or the grader (/task/harness).
    cmd = ["runuser", "-u", "agent", "--", "env", "HOME=/home/agent",
           "pi", "--print", "--offline", "--no-context-files",
           "--model", PI_MODEL, "--thinking", PI_THINKING,
           "--tools", "bash",
           "--append-system-prompt", system_prompt_file,
           "--session-dir", os.path.join(OUT, "pi-session")]
    if not first:
        cmd.append("--continue")
    cmd.append(message)
    with open(os.path.join(OUT, "pi_errors.txt"), "a") as err:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=err, text=True, cwd="/task/workspace")
    with open(os.path.join(OUT, "pi_exit_codes.txt"), "a") as f:
        f.write(f"{r.returncode}\n")
    return r.stdout.strip()


def run_checker(user_messages, reply):
    """Run the agent's checker.py on a reply before the user sees it. It runs as the unprivileged `agent`
    user, so it reads only what the agent can: the chat and the listing site, never the pool or the grader."""
    cmd = ["runuser", "-u", "agent", "--", "env", "HOME=/home/agent", sys.executable, checker_file]
    r = subprocess.run(cmd, input=json.dumps({"user_messages": user_messages, "reply": reply}),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd="/task/workspace", timeout=300)
    with open(os.path.join(OUT, "checks.jsonl"), "a") as f:
        if r.returncode != 0:
            f.write(json.dumps({"timestamp": now(), "error": r.stderr[-2000:]}) + "\n")
            return None
        out = json.loads(r.stdout)
        f.write(json.dumps({"timestamp": now(), "report": out["report"], "agent_note": out["agent_note"]}) + "\n")
        return out


# --- simulated user -------------------------------------------------------

def sim_user_reply(history):
    """The LLM plays the persona. It sees the chat so far with roles flipped (the agent is 'user' to it)."""
    sim = case["simulated_user"]
    system = (sim["persona"] + "\n\nWhat you know (answer questions only from this):\n" + sim["brief"] +
              "\n\nRules:\n" + "\n".join(f"- {r}" for r in sim["rules"]))
    messages = [{"role": "system", "content": system}]
    for h in history:
        messages.append({"role": "assistant" if h["role"] == "user" else "user", "content": h["text"] or "(no reply)"})
    body = json.dumps({"model": SIM_MODEL, "messages": messages, "stream": False, "think": False,
                       "options": {"temperature": 0.7, "num_ctx": 16384}}).encode()
    req = urllib.request.Request(f"{OLLAMA}/api/chat", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["message"]["content"].strip()


# --- human user -----------------------------------------------------------

def human_read(prompt_text=None):
    print()
    if prompt_text:
        print(f"[Suggested first message — press Enter to send it, or type your own]\n  {prompt_text}")
    try:
        line = input("you> ").strip()
    except EOFError:
        return "/done"
    return line or (prompt_text or "")


def show_task_card():
    t = case["task_card"]
    print("=" * 72)
    print(f"TEST CASE {CASE} — user testing")
    print("=" * 72)
    print(t)
    print("\nType your messages to the agent. Type /done when you would stop using it.")
    print("=" * 72)


def run_probes_and_survey():
    import shutil
    print("\n" + "=" * 72 + "\nAFTER THE TASK — answer without scrolling back to re-check listings\n" + "=" * 72)
    answers = {"probes": [], "survey": {}}
    for p in case.get("probes", []):
        start = time.time()
        a = input(f"\n{p['question']}\n> ")
        answers["probes"].append({"id": p["id"], "question": p["question"], "answer": a,
                                  "seconds": round(time.time() - start, 1)})
    survey = json.load(open("/task/team/survey.json"))
    print("\nSurvey: answer each with a number from 1 (strongly disagree / very low) to 7 (strongly agree / very high).")
    for q in survey["items"]:
        while True:
            a = input(f"\n[{q['metric']}] {q['text']}\n1-7> ").strip()
            if a.isdigit() and 1 <= int(a) <= 7:
                answers["survey"][q["metric"]] = int(a)
                break
            print("Please enter a whole number from 1 to 7.")
    with open(os.path.join(OUT, "survey.json"), "w") as f:
        json.dump(answers, f, indent=2)
    shutil.copy("/task/team/interview.md", os.path.join(OUT, "interview_notes.md"))
    print("\nSaved survey.json. The researcher now runs the interview in interview_notes.md.")


def main():
    os.makedirs(os.path.join(OUT, "pi-session"), exist_ok=True)
    os.chmod(os.path.join(OUT, "pi-session"), 0o777)
    site = start_site()
    with open(os.path.join(OUT, "started_at.txt"), "w") as f:
        f.write(now())
    history = []
    checker_note = ""  # what the checker changed in the last reply, sent to the agent with the next message
    max_turns = case["simulated_user"]["max_user_turns"] if MODE == "sim" else 50
    if MODE == "human":
        show_task_card()
    for turn in range(max_turns):
        if MODE == "sim":
            msg = case["initial_prompt"] if turn == 0 else sim_user_reply(history)
            if msg.strip().upper().startswith("DONE"):
                record("user", msg, "simulated_user")
                break
            print(f"\n[sim user] {msg}", flush=True)
            source = "scripted_initial_prompt" if turn == 0 else "simulated_user"
        else:
            msg = human_read(case["initial_prompt"] if turn == 0 else None)
            if msg == "/done":
                break
            source = "human"
        record("user", msg, source)
        history.append({"role": "user", "text": msg})
        print("\n[agent is working...]", flush=True)
        to_agent = f"{checker_note}\n\nThe user's message:\n{msg}" if checker_note else msg
        reply = agent_turn(to_agent, first=(turn == 0))
        if os.path.exists(checker_file):
            record("assistant_draft", reply, AGENT)
            checked = run_checker([h["text"] for h in history if h["role"] == "user"], reply)
            if checked:
                reply, checker_note = checked["reply"], checked["agent_note"]
        record("assistant", reply, AGENT)
        history.append({"role": "assistant", "text": reply})
        print(f"\nagent> {reply}", flush=True)
    with open(os.path.join(OUT, "finished_at.txt"), "w") as f:
        f.write(now())
    site.terminate()
    if MODE == "human":
        run_probes_and_survey()
    subprocess.run([sys.executable, "/task/harness/make_outputs.py", OUT])


if __name__ == "__main__":
    main()
