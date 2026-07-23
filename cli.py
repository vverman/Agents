import asyncio
import os
from google.adk.runners import InMemoryRunner
from google.genai import types

async def main():
    # Make sure we have the character definition
    if not os.path.exists('career_success_coach.py'):
        print("Error: career_success_coach.py not found. Please ensure it is in the same directory.")
        return

    import career_success_coach

    # 1. Initialize the runner with your agent
    runner = InMemoryRunner(
        agent=career_success_coach.root_agent,
        app_name="Career Success Coach",
    )

    # 2. Create a session for the terminal conversation
    session_id = "terminal_session"
    adk_session = await runner.session_service.create_session(
        app_name=runner.app_name, 
        user_id="local_user", 
        session_id=session_id
    )

    print("Career Success Coach Chat Started! (Type 'quit' or 'exit' to stop)\n" + "-"*40)

    # 3. Start the continuous conversation loop
    next_message = None
    while True:
        if next_message is not None:
            # Trigger the next active agent automatically with an empty message
            content = next_message
            next_message = None
        else:
            # Accept input from the terminal
            user_message = input("\nClient: ")
            
            # Exit condition
            if user_message.strip().lower() in ['quit', 'exit']:
                print("Goodbye!")
                break
                
            content = types.Content(role="user", parts=[types.Part(text=user_message)])

        has_transfer = False
        current_author = None
        
        # 4. Stream the response back to the terminal
        async for event in runner.run_async(
            user_id=adk_session.user_id,
            session_id=adk_session.id,
            new_message=content,
        ):
            # Check if this event triggers a transfer to another agent
            if event.actions and event.actions.transfer_to_agent:
                has_transfer = True
            
            # Print a clear section header when the active agent (author) changes
            if event.author and event.author != current_author:
                current_author = event.author
                print(f"\n--- {current_author.upper()} ---")
            
            if event.content and event.content.parts and event.content.parts[0].text:
                # Print each chunk as it arrives to create a streaming effect
                chunk = event.content.parts[0].text
                print(chunk, end="", flush=True)
        
        print() # Add a newline after the response is finished
        
        if has_transfer:
            # Queue a blank message to immediately run the next active agent in the loop
            next_message = types.Content(role="user", parts=[types.Part(text="")])

if __name__ == '__main__':
    # Run the async main loop
    asyncio.run(main())