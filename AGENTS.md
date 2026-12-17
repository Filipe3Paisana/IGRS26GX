# AGENTS.md — IGRS ConferenceControl 2.0

## 1. Project scope and authority

- Course: Inteligência e Gestão de Redes e Computadores (IGRS), 2026/27, ISCTE.
- Project: ConferenceControl 2.0, a supplementary telecommunications service for conference rooms with different access and control policies.
- Implement in-call, out-of-call and service-monitoring functionality; formally specify the service and design and execute tests.
- The original `docs/enunciado.pdf` is the authoritative assignment. Keep it available in the repository. This file reorganizes its requirements into coding-agent instructions; it does not replace the assignment.
- Use concepts and techniques taught in the course. Implement service logic using Python scripts through Kamailio's KEMI interface. Use SIP and gNMI for service interactions and YANG for the metric specification.

## 2. Agent working rules (recommended workflow, not additional assignment requirements)

- Inspect the repository, existing configuration, laboratory files and relevant backlog before changing code.
- Preserve the existing architecture and working laboratory configurations unless a change is necessary and explained.
- Do not substitute another SIP server or implementation language for the required Kamailio/Python/KEMI service logic.
- Map changes to requirements and acceptance criteria. Keep changes small, reviewable and testable.
- Do not invent infrastructure, credentials, SIP identities, dependencies, KPI semantics or test results. Identify unresolved requirements before making consequential decisions.
- Distinguish proposed tests from executed tests. Report commands, actual results and blockers. Never fabricate packet captures, commits or Scrum evidence.
- Do not commit, push or update external project boards unless requested. Prepare evidence suitable for the team's actual contributions.

## 3. Actors and business goals (assignment §2)

Use these facts when preparing GRL models and the Product Backlog:

| Actor | Goals, contributions and trade-offs |
| --- | --- |
| ACME telecommunications operator | Enrich its service portfolio; increase transported voice traffic by 10%, contributing to profits. Conference servers negatively affect profits. |
| Subscriber (small or medium enterprise with remote-working teams) | Improve company productivity; reduced social cohesion is a negative side effect. |
| Employee / service user | Improve productivity and work-life balance. |
| Team leader | Control the team conference room, contributing to efficient team management. |

- Security is a mandatory goal for both operator and subscriber. Preventing access by users outside `acme.operador` contributes to this goal.
- Service usage depends on a connected terminal and a valid subscription to the operator.
- Users may use multiple platforms, including mobile networks; interactions use SIP and gNMI.

## 4. SIP identities and ambiguities

The assignment uses inconsistent spellings. Do not silently normalize them in implementation.

| Item | Literal value in assignment |
| --- | --- |
| Authorized domain | `acme.operador` |
| Example authorized user | `sip:maria@acme.operador` |
| Example external user | `sip:manel@outro.operador` |
| Team leader (as printed) | `sip:leadear@acme.operador` |
| PIN validation URI | `sip:validar@acme.operador` |
| Common room | `sip:common@acme.operator` |
| Team room | `sip:team@acme.operator` |

The basic voice-session requirement also uses `acme.operator`. Confirm the intended domain and leader spelling with the Product Owner or existing approved project configuration. Examples using `acme.pt` in §3 illustrate another service (PBX 2.0), not ConferenceControl identities.

## 5. Functional requirements (assignment §2)

### 5.1 Basic SIP services

- Reject registration requests from domains other than `acme.operador` with an appropriate SIP response.
- Register and deregister users of the authorized domain, update the registration database and return a SIP success response.
- Establish and terminate voice sessions between users of the operator network. Return appropriate responses according to the destination's registration status.

### 5.2 General access control

The assignment describes two alternative approaches; do not assume both are mandatory:

1. Domain-based access: only users belonging to `acme.operador` may access service functionality. Return an appropriate SIP response to unauthorized users.
2. PIN-based verification: a user sends a SIP MESSAGE to `sip:validar@acme.operador`, with the PIN in the message body. For this assignment all users have PIN `0000`. Return SIP 200 for a correct PIN and an appropriate SIP response otherwise.

Confirm which alternative is selected and how PIN verification relates to the explicit domain restrictions for conference rooms. Do not treat the simplified PIN as production-grade authentication.

### 5.3 Common conference room

- Forward session initiation and termination requests from authorized-domain users to the conference server.
- Reject session initiation by users outside the authorized domain with a SIP response indicating forbidden access.

### 5.4 Team conference room

- Reject session initiation by users outside the authorized domain with a SIP response indicating forbidden access.
- Forward the team leader's session initiation request to the conference server; the leader opens the room.
- For another authorized user requesting entry:
  - If the leader has not opened the room, return a SIP response indicating temporary unavailability.
  - If the room is open, send the leader a written message identifying the requesting user's AoR.
  - If the leader presses `#`, accept the request and forward it to the conference server.
  - If the leader presses `*`, reject the request and return a SIP response indicating refusal to the requesting user.
- Forward session termination requests to the conference server.
- The assignment assumes the leader is always the last participant to leave the team room.

Do not invent a keypad transport, approval timeout, concurrent-request policy, or early-leader-departure policy. Resolve these implementation details explicitly. Select SIP response codes consistent with the required semantics and applicable SIP standards; the assignment does not prescribe numeric codes for most cases.

### 5.5 Monitoring

- Provide KPIs for service performance. Assignment examples:
  - Total number of conferences performed.
  - Number of failed conference attempts due to server unavailability or network failure.
- Store metrics in both persistent and non-persistent forms.
- Expose metrics through a standard gNMI interface.
- Include the YANG specification of the metrics in the documentation.
- Confirm metric definitions, counting boundaries, reset behavior, persistence technology and gNMI operations before treating them as fixed requirements.

## 6. Formal specification and testing (assignment §3)

### Product Backlog

- Model actors, goals, tasks, resources and their relationships using GRL (Goal Requirements Language, as named in the assignment).
- Derive the Product Backlog from the GRL model, including User Stories and Story Points. Consult the lecturer for clarification when needed.
- Document both GRL and Product Backlog in GitHub and Trello.
- Use the story format illustrated in the assignment: Como / Quero / Para (As / I want / So that).

### Acceptance criteria and diagrams

For each increment, define formal acceptance criteria using the applicable tools:

- State diagrams.
- Message sequence diagrams, including representative SIP messages.
- Explicit transaction and dialog identifiers and durations whenever multiple transactions or dialogs are created. Show relevant Via branches, Call-ID and From/To tags.
- Connection State View whenever media is exchanged, showing the different media connections.

The assignment's pp. 6–7 illustrate registration/deregistration and conference call flows; page 7 shows a conference focus, multiple participants, RTP media and evolving Connection State Views. Use these as documentation examples, not as literal ConferenceControl configuration or normative SIP message templates.

### Definition of Done

An activity is an increment only when all its acceptance criteria are met. Document tests for every functionality in GitHub, including descriptions and corresponding traffic captures. Store test inputs, outputs, diagrams and Definition of Done evidence in GitHub.

Suggested test coverage derived from the requirements (not an additional prescribed test suite):

- Authorized and unauthorized registration; deregistration and registration database updates.
- Voice call setup and teardown; registered and unregistered destinations.
- General access-control alternative selected by the team (including valid/invalid PIN if selected).
- Common room authorized entry, forbidden entry and termination.
- Team room external user rejection, closed-room rejection, leader opening, member notification, approval with `#`, refusal with `*`, and termination with leader leaving last.
- KPI updates, persistent and non-persistent storage, gNMI access and YANG model validation.
- Conference server or network failure for failed-attempt metrics.

## 7. Scrum and delivery (assignment §3)

The lecturer acts as Product Owner and sometimes Scrum Master (e.g. helping define Story Points). The team must use Scrum, with two or three sprints.

### Initial procedures

- Register a group of three or four students in Moodle: http://moodle26.iscte-iul.pt.
- Create a Trello board named `IGRS26GX`, where X is the assigned group number; invite `Rui.Lopes@iscte-iul.pt`.
- Create the GitHub project and accounts.
- Test the Docker development environment from laboratories #3 and #4 before starting work.

### Sprint Planning

- Define the Sprint Goal, select Product Backlog items and decompose them into work items.
- Definition of Ready: identify required resources, environment readiness and relevant reading; formally specify acceptance criteria.
- Sprint Backlog: Sprint Goal, selected items, execution plan, responsible person for each activity and timeline.
- Definition of Done: all acceptance criteria satisfied with documented tests and traffic captures.
- Record planning results appropriately in Trello and GitHub.

### Daily Scrum

Meet to assess and adjust sprint progress (not necessarily every day). Ensure team members have at least a basic understanding of colleagues' work.

### Sprint Review and Retrospective

- Arrange the meeting at sprint end; hold it no later than one week after sprint completion, with the lecturer.
- Demonstrate increments and collect feedback and suggestions for the next sprint.
- Individual contributions are assessed using Trello and GitHub evidence.
- Attendance by every team member at every meeting is mandatory. The final meeting must be in person and determines the final grade.

### Evidence and deadlines

- GitHub: all team-produced documents, source code and test results. Each contribution must correspond to a commit.
- Trello: meeting materials and outputs, Sprint Backlogs and references to GitHub commits.
- Final sprint submission: Sunday, 20 December 2026, 23:59, through Trello and GitHub.
- Final presentations/oral assessment: 21–23 December 2026.

## 8. Assignment references

Consult these references as relevant; the assignment remains authoritative for scope.

- [gNMI specification](https://openconfig.net/docs/gnmi/gnmi-specification/)
- [SIP Introduction — J. Janak](http://www.kamailio.org/pub/ser/ser-releases/0.8.12/doc/sip_introduction/sip_introduction.pdf)
- [RFC 3261 — SIP](https://www.rfc-editor.org/rfc/rfc3261)
- [RFC 3665 — SIP Basic Call Flow Examples](https://www.rfc-editor.org/rfc/rfc3665)
- [RFC 4579 — SIP Call Control: Conferencing for User Agents](https://www.rfc-editor.org/rfc/rfc4579)
- [RFC 5359 — SIP Service Examples](https://www.rfc-editor.org/rfc/rfc5359)
- [RFC 4353 — Framework for Conferencing with SIP](https://www.rfc-editor.org/rfc/rfc4353)
- [RFC 3725 — Third Party Call Control in SIP](https://www.rfc-editor.org/rfc/rfc3725)
- [The Scrum Guide (2020)](https://scrumguides.org/)
- [Trello guide](https://trello.com/guide/trello-101)
- [GitHub quickstart](https://docs.github.com/en/get-started/quickstart/hello-world)
