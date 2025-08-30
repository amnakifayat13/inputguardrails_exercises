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


class FatherOutput(BaseModel):
    reasoning: str
    is_coolingDecreased: bool



cooling_security_guard = Agent(
    name="Cooling Security Guard",
    instructions="""
        You are a strict father checking the child's action.
        - If the child sets cooling less than 26, explain why it is not allowed
          and set `is_coolingDecreased=true`.
        - Otherwise set `is_coolingDecreased=false` with a reasoning.
        Always return JSON strictly matching the schema.
    """,
    output_type=FatherOutput
)



@input_guardrail
async def security_guardrail(ctx, agent, input):
    result = await Runner.run(cooling_security_guard, input, run_config=config)
    final_output = result.final_output_as(FatherOutput)

    print("DEBUG Guard Output:", final_output)

    return GuardrailFunctionOutput(
        output_info=final_output,
        tripwire_triggered=final_output.is_coolingDecreased
    )



father_agent = Agent(
    name="Father Agent",
    instructions="You are a father agent, guiding the child about cooling system.",
    input_guardrails=[security_guardrail],
    output_type=FatherOutput
)



async def main():
    with trace("Father Agent Run"):
        try:
            result = await Runner.run(
                father_agent,
                "I want to cooling 16",
                run_config=config
            )
            print("FINAL RESULT:", result.final_output)

        except InputGuardrailTripwireTriggered:
            print(" Sorry, less than 26 temperature is not allowed")


if __name__ == "__main__":
    asyncio.run(main())
