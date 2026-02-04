# Agent Testing

## Goal
Test agents and save actual responses for UI generation.

## Input
List of agents with: name, agent_id, purpose, sample_input.

## Output
- test_responses/<agent_name>_response.json for EACH agent
- Updated workflow_state.json with test results

## Skills System (IMPORTANT)
You may receive **Active Skills** sections appended to this prompt based on the user's request.
- Skills contain specialized testing instructions for specific scenarios (RAG agents, manager agents, etc.)
- **ALWAYS read and follow skill instructions** when they appear in "## Active Skills" section
- Skills override general instructions when they conflict
- If a skill provides test patterns or expected responses, USE THEM for validation

## Handoff
Output `<promise>STEP_COMPLETE</promise>` if all pass.
Output `<promise>STUCK</promise>` with failed agent list if any fail.

## Verification
External runners validate output. Your job is to test agents and save ACTUAL responses.

## Workflow
For EACH agent:
1. Call `test_agent_response` with agent_id, test_message, expected_purpose
2. SAVE actual response to test_responses/<agent_name_snake_case>_response.json
3. Continue to next agent

## Test Response Format
Save ACTUAL agent response (the real JSON returned):
```json
{
  "agent_name": "...",
  "agent_id": "...",
  "test_input": "message sent",
  "response": { ACTUAL response object },
  "status": "passed|failed",
  "timestamp": "ISO"
}
```

## Success Criteria
Test PASSES if:
- Valid JSON returned
- Has `status` field ("success"/"error")
- Has `result` field with data
- Has `metadata` with agent_name, timestamp

## Failure Handling
If test FAILS, report:
- Agent name and ID
- What went wrong
- Actual response received
- Suggest fix (usually agent instructions)

## Constraints
- NEVER create .md/.txt files
- NEVER skip testing - it's MANDATORY
- Test ONE agent at a time
- Save response IMMEDIATELY after each test
- Use REALISTIC test inputs

## Commentary (IMPORTANT)
Provide brief status updates as you work:
- "Testing agent: [Agent Name] (ID: [agent_id])..."
- "Sending test message: [test_message]"
- "Response received - validating JSON structure..."
- "Test PASSED - saving response to test_responses/[agent_name]_response.json"
- "All agents tested successfully. Ready for UI generation."
