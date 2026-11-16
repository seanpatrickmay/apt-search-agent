# One image for all three test cases. Choose the case at run time with -e CASE=...
FROM node:22-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# The agent harness. Same pinned version as the course's week 8 example.
RUN npm install -g @earendil-works/pi-coding-agent@0.86.1

# The agent runs as an unprivileged user so it cannot read the answer key or the grader.
RUN useradd -m agent
COPY base/pi-config/ /home/agent/.pi/agent/

# The agent's only tools besides bash: thin clients for the mock listing site and mock maps.
COPY base/bin/ /usr/local/bin/

# Root-only: the mock site and its frozen listing pool (ground truth), the chat driver and grader,
# the case configs (hard limits, simulated-user persona), and the survey.
COPY base/site/ /task/site/
COPY base/listings.json /task/site/listings.json
COPY base/harness/ /task/harness/
COPY cases/ /task/cases/
COPY team/survey.json team/interview.md /task/team/
# Readable by the agent: its system prompts.
COPY agents/ /task/agents/

# The agent's working folder starts empty in every container. Nothing persists between runs.
RUN mkdir -p /task/workspace \
 && chown -R agent:agent /task/workspace /home/agent \
 && chmod 755 /usr/local/bin/listings /usr/local/bin/commute \
 && chmod 700 /task/site /task/harness /task/cases /task/team \
 && chmod -R a+rX /task/agents
WORKDIR /task/workspace
CMD ["python3", "/task/harness/chat.py"]
