# Postmortem: [Incident title]

| Field | Value |
| --- | --- |
| Date | [YYYY-MM-DD] |
| Severity | [Level] |
| Duration | [Start and end time] |
| Authors | [Names] |
| Status | Draft, Reviewed |

## Situation

[Describe what happened in two or three sentences. Example: a batch run looped on one chunk and produced an unreadable wav.]

### Impact

- Output file or chunk cache affected:
- Runs or scripts affected:
- Text or reference audio affected:
- Cost or time lost:

## Problem

### Timeline

| Time | Event |
| --- | --- |
| [HH:MM] | [Event.] |

### Contributing causes

[Describe the conditions that allowed the incident: chunk text, model precision, cache state, flags, or environment. Focus on systems, information, and procedures. Do not blame a person.]

## Response

### Detection and response

- How did the operator detect the incident?
- What slowed the response?
- What helped?

### Actions

| Action | Owner | Due date | Status |
| --- | --- | --- | --- |
| [Preventive action, test, or documentation fix.] | [Name] | [Date] | [Open] |

## Evaluation

### Links

- Incident issue:
- Relevant ADR:
- Regression test:
- Runbook update:
