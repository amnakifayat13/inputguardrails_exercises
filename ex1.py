import rich
import asyncio
from connection import config
from pydantic import BaseModel

from agents import (Agent,  Runner, 
    input_guardrail,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered, trace
)

class TeacherOutput(BaseModel):
    reasoning: str
    is_time_change: bool
     
class_security_guard = Agent(
    name = "Class Security Guard",
    instructions= """ 
        Your task is to check the students' query.
        If student's query is related to admin aspect, gracefully answer them 
    """,
    output_type = TeacherOutput
)

@input_guardrail
async def security_guardrail(ctx, agent, input):
    result= await Runner.run(class_security_guard, input, run_config=config)
    final_output= result.final_output_as(TeacherOutput)
    return GuardrailFunctionOutput(
        output_info= final_output,
        tripwire_triggered=final_output.is_time_change
    )

# Main agent
teacher_agent = Agent(
    name = 'Teacher Agent',
    instructions="You are a teacher agent",
    input_guardrails=[security_guardrail],
    output_type=TeacherOutput
)

async def main():
    with trace("Teacher Agent"):
        try:
            result = await Runner.run(teacher_agent , 'I want to change my time', run_config=config)
            print(result.final_output)

        except InputGuardrailTripwireTriggered:
             print("""Sorry I am a teacher I am unable to treat admin aspect's tasks""")


if __name__ == "__main__":
    asyncio.run(main())

