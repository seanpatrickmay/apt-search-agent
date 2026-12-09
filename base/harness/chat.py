#!/usr/bin/env python3
"""Run one test-case session: a user (LLM-simulated or a real person) chats with the agent.

Both modes use the same channel. Every user message, whoever wrote it, is sent to the agent
with the same `pi -p --continue` call, so the agent cannot tell the two modes apart.

Environment:
  CASE   case folder name under /task/cases (required)
  MODE   sim (LLM plays the user) | human (a person types) | web (a person uses the browser page)   default: sim
  AGENT  folder under /task/agents with system-prompt.md        default: baseline
  OUT    output folder                                           default: /output
"""
import json
import os
import signal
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
transcript_path = os.path.join(OUT, "transcript.jsonl")
pi_started = False  # the first pi call starts the session; every later one (user turn or harness) continues it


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


def kill_agent_processes():
    """Stop everything the unprivileged agent user is running (pi and the tools it started). Killing `runuser`
    alone is not enough: pi keeps running and would collide with the next turn."""
    import pwd
    uid = pwd.getpwnam("agent").pw_uid
    for p in os.listdir("/proc"):
        try:
            if p.isdigit() and os.stat(f"/proc/{p}").st_uid == uid:
                os.kill(int(p), signal.SIGKILL)
        except OSError:
            pass  # already gone


def agent_turn(message, timeout=None):
    """One pi call. With `timeout` (seconds), stop it and raise TimeoutError if it runs longer."""
    global pi_started
    first = not pi_started
    pi_started = True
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
        # stdin=DEVNULL: pi must never read the terminal (or piped input) meant for the probes and survey.
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err, text=True,
                                cwd="/task/workspace")
        try:
            stdout, _ = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_agent_processes()
            proc.kill()
            proc.communicate()
            with open(os.path.join(OUT, "pi_exit_codes.txt"), "a") as f:
                f.write("timeout\n")
            raise TimeoutError(f"the agent did not finish within {timeout}s")
    with open(os.path.join(OUT, "pi_exit_codes.txt"), "a") as f:
        f.write(f"{proc.returncode}\n")
    return stdout.strip()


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
    # Proposed agents add harness controls (criteria store, shortlist gate) around the same pi call.
    sys.path.insert(0, "/task/harness")
    import controls
    cfg = controls.load_config(AGENT)
    ctl = controls.Controls(cfg, OUT, record) if cfg else None

    def run_turn(msg, source):
        record("user", msg, source)
        history.append({"role": "user", "text": msg})
        print(f"\n[{source}] {msg}\n\n[agent is working...]", flush=True)
        reply = ctl.turn(msg, agent_turn) if ctl else agent_turn(msg)
        record("assistant", reply, AGENT)
        history.append({"role": "assistant", "text": reply})
        print(f"\nagent> {reply}", flush=True)
        return reply

    if MODE == "web":
        import web
        web.serve(web.Session(case, AGENT, ctl, run_turn, OUT))
        finish(site)
        return

    max_turns = case["simulated_user"]["max_user_turns"] if MODE == "sim" else 50
    if MODE == "human":
        show_task_card()
    for turn in range(max_turns):
        if MODE == "sim":
            msg = case["initial_prompt"] if turn == 0 else sim_user_reply(history)
            if msg.strip().upper().startswith("DONE"):
                record("user", msg, "simulated_user")
                break
            source = "scripted_initial_prompt" if turn == 0 else "simulated_user"
        else:
            msg = human_read(case["initial_prompt"] if turn == 0 else None)
            if msg == "/done":
                break
            source = "human"
        run_turn(msg, source)
    finish(site)


def finish(site):
    with open(os.path.join(OUT, "finished_at.txt"), "w") as f:
        f.write(now())
    site.terminate()
    if MODE in ("human", "web"):
        try:
            run_probes_and_survey()
        except (EOFError, KeyboardInterrupt):
            print("\nSurvey ended early; writing the run's outputs anyway.")
    subprocess.run([sys.executable, "/task/harness/make_outputs.py", OUT])


if __name__ == "__main__":
    main()
