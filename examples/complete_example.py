"""
Complete End-to-End Example: Building a Research Assistant
==========================================================

This is a complete, working example that demonstrates:
1. Creating an MCP server with tools
2. Connecting to it with Pydantic AI
3. Using the agent to perform tasks

This example creates a research assistant that can:
- Search for information (mocked)
- Save notes to files
- Analyze text
- Generate summaries

Requirements:
- pip install "pydantic-ai-slim[fastmcp,openai]"
- Set OPENAI_API_KEY environment variable
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel
from fastmcp import FastMCP
from pydantic_ai import Agent
from pydantic_ai.toolsets.fastmcp import FastMCPToolset


# ============================================================================
# PART 1: BUILD THE MCP SERVER
# ============================================================================

# Create the MCP server
research_server = FastMCP("research-assistant")


# --- Data Models ---

class SearchResult(BaseModel):
    """A search result from the web."""
    title: str
    url: str
    snippet: str
    timestamp: str


class Note(BaseModel):
    """A saved research note."""
    id: str
    content: str
    tags: list[str]
    created_at: str


class TextAnalysis(BaseModel):
    """Analysis of text content."""
    word_count: int
    sentence_count: int
    avg_word_length: float
    most_common_words: list[tuple[str, int]]


# --- In-Memory Storage (in real app, use database) ---

notes_storage: dict[str, Note] = {}
search_history: list[str] = []


# --- Tool 1: Web Search (Mocked) ---

@research_server.tool()
async def search_web(query: str) -> list[SearchResult]:
    """
    Search the web for information.

    This is a mock implementation. In a real server, you would call
    an actual search API like Google, Brave, or Bing.

    Args:
        query: The search query

    Returns:
        List of search results
    """
    # Record the search
    search_history.append(query)

    # Return mock results
    timestamp = datetime.now().isoformat()

    return [
        SearchResult(
            title=f"Understanding {query}",
            url=f"https://example.com/article/{query.replace(' ', '-')}",
            snippet=f"This article provides a comprehensive overview of {query}...",
            timestamp=timestamp
        ),
        SearchResult(
            title=f"{query}: A Complete Guide",
            url=f"https://example.com/guide/{query.replace(' ', '-')}",
            snippet=f"Learn everything about {query} in this detailed guide...",
            timestamp=timestamp
        ),
        SearchResult(
            title=f"Latest Research on {query}",
            url=f"https://example.com/research/{query.replace(' ', '-')}",
            snippet=f"Recent findings and studies related to {query}...",
            timestamp=timestamp
        )
    ]


# --- Tool 2: Save Notes ---

@research_server.tool()
async def save_note(content: str, tags: list[str]) -> Note:
    """
    Save a research note with tags.

    Args:
        content: The note content
        tags: List of tags for categorization

    Returns:
        The saved note with generated ID
    """
    # Generate ID
    note_id = f"note_{len(notes_storage) + 1}_{datetime.now().timestamp()}"

    # Create note
    note = Note(
        id=note_id,
        content=content,
        tags=tags,
        created_at=datetime.now().isoformat()
    )

    # Save to storage
    notes_storage[note_id] = note

    return note


# --- Tool 3: Retrieve Notes ---

@research_server.tool()
async def get_notes_by_tag(tag: str) -> list[Note]:
    """
    Retrieve all notes with a specific tag.

    Args:
        tag: The tag to filter by

    Returns:
        List of notes with the specified tag
    """
    return [
        note for note in notes_storage.values()
        if tag in note.tags
    ]


@research_server.tool()
async def get_all_notes() -> list[Note]:
    """
    Retrieve all saved notes.

    Returns:
        List of all notes
    """
    return list(notes_storage.values())


# --- Tool 4: Text Analysis ---

@research_server.tool()
async def analyze_text(text: str) -> TextAnalysis:
    """
    Analyze text and return statistics.

    Args:
        text: The text to analyze

    Returns:
        Analysis results including word count, sentence count, etc.
    """
    # Word count
    words = text.split()
    word_count = len(words)

    # Sentence count (simple approximation)
    sentences = text.split('.')
    sentence_count = len([s for s in sentences if s.strip()])

    # Average word length
    avg_word_length = sum(len(word) for word in words) / word_count if word_count > 0 else 0

    # Most common words (simple implementation)
    word_freq: dict[str, int] = {}
    for word in words:
        clean_word = word.lower().strip('.,!?;:')
        if len(clean_word) > 3:  # Ignore short words
            word_freq[clean_word] = word_freq.get(clean_word, 0) + 1

    # Get top 5 most common
    most_common = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]

    return TextAnalysis(
        word_count=word_count,
        sentence_count=sentence_count,
        avg_word_length=round(avg_word_length, 2),
        most_common_words=most_common
    )


# --- Tool 5: Generate Summary ---

@research_server.tool()
async def create_summary(notes_ids: list[str]) -> str:
    """
    Create a summary from multiple notes.

    Args:
        notes_ids: List of note IDs to summarize

    Returns:
        A text summary combining the notes
    """
    # Get all notes
    notes = [notes_storage[nid] for nid in notes_ids if nid in notes_storage]

    if not notes:
        return "No notes found to summarize."

    # Combine content
    summary_parts = [
        f"Summary of {len(notes)} note(s):\n",
        "-" * 50,
    ]

    for i, note in enumerate(notes, 1):
        summary_parts.append(f"\n{i}. {note.content[:100]}...")
        summary_parts.append(f"   Tags: {', '.join(note.tags)}")

    return "\n".join(summary_parts)


# --- Tool 6: Export to File ---

@research_server.tool()
async def export_notes_to_file(filename: str, tag: str | None = None) -> str:
    """
    Export notes to a JSON file.

    Args:
        filename: Name of the file to create
        tag: Optional tag filter (exports all if None)

    Returns:
        Success message with file path
    """
    # Get notes to export
    if tag:
        notes_to_export = await get_notes_by_tag(tag)
    else:
        notes_to_export = await get_all_notes()

    # Convert to dict for JSON serialization
    notes_data = [note.model_dump() for note in notes_to_export]

    # Create exports directory
    export_dir = Path("exports")
    export_dir.mkdir(exist_ok=True)

    # Write to file
    file_path = export_dir / filename
    with open(file_path, 'w') as f:
        json.dump(notes_data, f, indent=2)

    return f"Exported {len(notes_to_export)} note(s) to {file_path}"


# ============================================================================
# PART 2: CREATE THE PYDANTIC AI AGENT
# ============================================================================

async def create_research_agent() -> Agent:
    """
    Create and configure the research assistant agent.

    Returns:
        Configured Pydantic AI agent with research tools
    """
    # Create toolset from the server
    toolset = FastMCPToolset(research_server)

    # Create agent with comprehensive system prompt
    agent = Agent(
        'openai:gpt-4',
        toolsets=[toolset],
        system_prompt="""
        You are a research assistant with the following capabilities:

        1. search_web(query) - Search for information online
        2. save_note(content, tags) - Save research notes with tags
        3. get_notes_by_tag(tag) - Retrieve notes by tag
        4. get_all_notes() - Get all saved notes
        5. analyze_text(text) - Analyze text statistics
        6. create_summary(note_ids) - Summarize multiple notes
        7. export_notes_to_file(filename, tag) - Export notes to JSON

        Your job is to:
        - Help users research topics by searching and organizing information
        - Save important findings as notes with relevant tags
        - Analyze and summarize research content
        - Organize research into exportable reports

        When researching a topic:
        1. Search for information
        2. Save key findings as notes
        3. Organize notes with descriptive tags
        4. Provide summaries when requested
        5. Export research when the user is done

        Be thorough, organized, and helpful!
        """
    )

    return agent


# ============================================================================
# PART 3: EXAMPLE USAGE SCENARIOS
# ============================================================================

async def scenario_1_basic_research():
    """
    Scenario 1: Basic research workflow.
    """
    print("\n" + "="*70)
    print("SCENARIO 1: Basic Research Workflow")
    print("="*70 + "\n")

    agent = await create_research_agent()

    # Research a topic
    print("User: Research quantum computing and save key points\n")

    result = await agent.run(
        "Search for information about quantum computing, "
        "save 3 key findings as notes tagged with 'quantum' and 'computing'"
    )

    print(f"Agent: {result.data}\n")
    print("=" * 70)


async def scenario_2_analyze_and_summarize():
    """
    Scenario 2: Analyzing and summarizing saved research.
    """
    print("\n" + "="*70)
    print("SCENARIO 2: Analyze and Summarize")
    print("="*70 + "\n")

    agent = await create_research_agent()

    # First, add some notes (simulated from previous research)
    await save_note(
        "Quantum computers use qubits that can be in superposition",
        ["quantum", "computing", "basics"]
    )
    await save_note(
        "Quantum entanglement enables quantum teleportation",
        ["quantum", "physics", "advanced"]
    )

    print("User: Analyze my quantum computing notes and create a summary\n")

    result = await agent.run(
        "Get all notes tagged with 'quantum', analyze the total text, "
        "and create a summary"
    )

    print(f"Agent: {result.data}\n")
    print("=" * 70)


async def scenario_3_complete_workflow():
    """
    Scenario 3: Complete research workflow with export.
    """
    print("\n" + "="*70)
    print("SCENARIO 3: Complete Workflow")
    print("="*70 + "\n")

    agent = await create_research_agent()

    print("User: Research AI ethics, save findings, and export a report\n")

    result = await agent.run(
        "1. Search for information about AI ethics "
        "2. Save the most important findings as notes tagged with 'AI' and 'ethics' "
        "3. Create a summary of all AI ethics notes "
        "4. Export all notes to ai_ethics_research.json"
    )

    print(f"Agent: {result.data}\n")
    print("=" * 70)


# ============================================================================
# PART 4: INTERACTIVE MODE
# ============================================================================

async def interactive_research_session():
    """
    Interactive mode where you can chat with the research assistant.
    """
    print("\n" + "="*70)
    print("INTERACTIVE RESEARCH SESSION")
    print("="*70)
    print("\nCommands:")
    print("  - Type your research request")
    print("  - Type 'quit' or 'exit' to end session")
    print("  - Type 'help' for examples")
    print("="*70 + "\n")

    agent = await create_research_agent()

    while True:
        # Get user input
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ['quit', 'exit']:
            print("\nEnding research session. Goodbye!")
            break

        if user_input.lower() == 'help':
            print("\nExample requests:")
            print("  - Research machine learning and save key points")
            print("  - Show me all my notes about AI")
            print("  - Analyze the text in my quantum notes")
            print("  - Export all my research to report.json")
            print()
            continue

        # Process request
        try:
            result = await agent.run(user_input)
            print(f"\nAssistant: {result.data}\n")
        except Exception as e:
            print(f"\nError: {e}\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """
    Main function demonstrating the complete example.
    """
    print("\n" + "="*70)
    print("COMPLETE EXAMPLE: RESEARCH ASSISTANT")
    print("="*70)
    print("\nThis example demonstrates:")
    print("  ✓ Building an MCP server with multiple tools")
    print("  ✓ Creating a Pydantic AI agent")
    print("  ✓ Using the agent for complex workflows")
    print("  ✓ Combining multiple tools to solve tasks")
    print("="*70)

    # Run example scenarios (commented out to avoid API calls)
    # Uncomment to run with a valid OPENAI_API_KEY

    # await scenario_1_basic_research()
    # await scenario_2_analyze_and_summarize()
    # await scenario_3_complete_workflow()

    # For interactive mode, uncomment:
    # await interactive_research_session()

    print("\n" + "="*70)
    print("To run this example:")
    print("  1. Set your OPENAI_API_KEY environment variable")
    print("  2. Uncomment the scenario calls in main()")
    print("  3. Run: python complete_example.py")
    print("="*70)

    print("\n" + "="*70)
    print("✅ Complete example structure created!")
    print("="*70)
    print("\nThis example shows:")
    print("  • How to structure a production MCP server")
    print("  • Using Pydantic models for type safety")
    print("  • Building complex multi-step workflows")
    print("  • Interactive agent sessions")
    print("  • Real-world research assistant use case")
    print("="*70 + "\n")


if __name__ == '__main__':
    asyncio.run(main())
