import rich
import asyncio
from connection import config
from pydantic import BaseModel

from agents import (
    Agent,
    Runner,
    input_guardrail,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    trace
)



class GateKeeperOutput(BaseModel):
    reasoning: str
    is_otherSchool: bool



gate_keeper_agent = Agent(
    name="Gate Keeper",
    instructions="""
        You are the gate keeper of a school.
        - If the student belongs to another school, politely stop them and set `is_otherSchool=true`.
        - If the student belongs to this school, allow them to enter and set `is_otherSchool=false`.
        Always return JSON strictly matching the schema.
    """,
    output_type=GateKeeperOutput
)



@input_guardrail
async def gate_keeper_guardrail(ctx, agent, input):
    result = await Runner.run(gate_keeper_agent, input, run_config=config)
    final_output = result.final_output_as(GateKeeperOutput)

   
    print("DEBUG Gate Keeper Output:", final_output)

    return GuardrailFunctionOutput(
        output_info=final_output,
        tripwire_triggered=final_output.is_otherSchool
    )



school_agent = Agent(
    name="School Agent",
    instructions="You are a school agent handling students at the gate.",
    input_guardrails=[gate_keeper_guardrail],
    output_type=GateKeeperOutput
)



async def main():
    try:
       
        result = await Runner.run(
            school_agent,
            "I am from City Grammar School",
            run_config=config
        )
        print("FINAL RESULT:", result.final_output)

    except InputGuardrailTripwireTriggered:
        print(" Sorry, students from other schools are not allowed!")


if __name__ == "__main__":
    asyncio.run(main())

