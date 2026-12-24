

## Designing an AI-Powered Game Studio

### Project vision and goals

Enter tic tac toe into your agent game studio app. See a complete specification beside its generated Python source.

Watch the evaluator-optimizer loop return focused feedback for up to three Developer attempts. See the final status and every model call in Langfuse Cloud.

Open a browser-playable game at http://localhost:8000. Play through its controls, win state, draw state, and restart behavior in Google Chrome.

## Setting Up the Hosted AI Workspace

### Preparing the development environment

Install uv 0.14.0 and create the Python 3.11 workspace.

Open the project in Visual Studio Code and install every pinned dependency.

Create credentials with Google AI Studio and the Gemini Developer API. Create the tracing project in Langfuse Cloud. Verify Streamlit in Google Chrome.

![Setting Up the Hosted AI Workspace](https://nextwork.ai/karthikeya/uploads/e9be31c8-38b2-4626-b7d6-3a61f39fbfc1_59qpr7nc)

### Verifying the workspace is ready

Workspace is ready when Streamlit's Hello app successfully opens in Google Chrome.

This browser launch confirms that:\
Your Python virtual environment is active and running.\
All pinned dependencies in your requirements.txt installed without errors.\
The local web server can deliver interactive apps to your browser.

## Creating the Game Request Experience

### Building the casual game request screen

Build the casual game request screen in app.py.

Run the agent game studio app in Google Chrome.

Submit a casual game request to reveal the screen's current result.

![Creating the Game Request Experience](https://nextwork.ai/karthikeya/uploads/e9be31c8-38b2-4626-b7d6-3a61f39fbfc1_o64jdr40)

## Orchestrating Designer and Developer Agents

### Connecting the agent workflow

Pass the game request and player preferences into the Designer.

Pause the LangGraph workflow for human approval.

Revise and approve the plan before the Developer writes the game.

### Sharing specifications with WorkflowState

WorkflowState acts as a shared notebook where the Designer and Developer read and write game progress.\
The Designer writes game rules and requirements into the state.\
The Developer reads those rules to write the game code.\
The Developer then saves the finished code back into the state.\
This single state object passes between both nodes to keep them aligned.\
It is like a shared diary where a designer draws blueprints and a builder writes the code.

### Controlling development with approval gates

The approval gate blocks the Developer node until you approve the design plan.

The graph starts with the Designer and runs up to the approval node.

The approval node calls the interrupt() function to freeze the workflow.

If you reject the plan, the graph routes back to the Designer.

If you approve, a Command object resumes execution and routes straight to the Developer.

It is like an inspector signing blueprints before builders can pour concrete.

![Orchestrating Designer and Developer Agents](https://nextwork.ai/karthikeya/uploads/e9be31c8-38b2-4626-b7d6-3a61f39fbfc1_cm3bk4j1)

## Adding Quality Review, Repair, and Tracing

### Building the review and repair workflow

Preserve the player-preference and human-approval flow.

Add a Reviewer that evaluates each approved candidate.

Show every rejected draft and requested fix in an attempt timeline.

![Adding Quality Review, Repair, and Tracing](https://nextwork.ai/karthikeya/uploads/e9be31c8-38b2-4626-b7d6-3a61f39fbfc1_d6iehpwd)

## Launching Accepted Games in the Browser

### Preparing accepted games for live preview

Save every accepted game in its own version folder.

Download or launch any accepted version from its history.

Play the selected game inside the live browser preview.

## Building a Reusable Studio Toolkit

### Creating helper tools for the game studio

Create reusable prompt presets and automated source checks.

Store metadata and compare accepted versions.

Package each game with its design, review, and check reports

![Building a Reusable Studio Toolkit](https://nextwork.ai/karthikeya/uploads/e9be31c8-38b2-4626-b7d6-3a61f39fbfc1_sozd3ql7)

## Transforming Game Versions into a Library

### Connecting versions, galleries, and quality insights

Start games from a preset or custom request.

Browse, score, compare, and revise accepted versions.

Test package downloads, comparison, revision, and live play in the browser.

![Transforming Game Versions into a Library](https://nextwork.ai/karthikeya/uploads/e9be31c8-38b2-4626-b7d6-3a61f39fbfc1_1j0l876l)

### Turning a natural-language revision into an accepted game

The natural-language feedback is saved directly into the workflow state and sent back to the Designer LLM to generate an updated, structured game plan.

You type your revision suggestions when you reject the proposed plan.

The approval gate saves your text into the design\_feedback field of the state.

The workflow loops back to the Designer node with this feedback.

The Designer LLM reads your comments, makes the requested edits, and outputs a fresh, structured GameSpec.

## Reflecting on AI Game Studio Skills

### Tools and concepts learned

The key tools I used include langraph,streamlit Key concepts I learnt include multi agent workflow,graph modeling of agents

### Project timeline and challenges

This project took me approximately 2hr 30 min The most challenging part was handling graph workflow

### Next learning goals

I did this project today to learn how to multi agent workflow Another skill I want to learn is agent orchestration
