# Company Research Assistant (Account Plan Generator)

An interactive, agentic AI assistant that helps users research companies through natural conversation and generate comprehensive account plans.

## 🎯 Features

- **Conversational Interface**: Natural chat-based interaction with context awareness
- **Agentic Behavior**: Proactively asks questions, provides research updates, and handles edge cases
- **Multi-Source Research**: Gathers information from multiple web sources and synthesizes findings
- **Conflict Detection**: Identifies conflicting information and asks if you want to dig deeper
- **Section-by-Section Editing**: Edit specific sections of generated account plans
- **🆕 Fallback Mode**: Works without OpenAI API - no quota limits, no API key required!
- **Export Options**: Export plans as DOCX or JSON
- **Adaptive Responses**: Handles different user types (confused, efficient, chatty, edge cases)

## 🏗️ Architecture & Design Decisions

### 1. **Modular Architecture**

The application is split into three main modules:

- **`agent.py`**: Core agent logic with state management, conversation handling, and plan generation
- **`research.py`**: Web scraping and information gathering from multiple sources
- **`app.py`**: Streamlit UI and user interaction layer

**Rationale**: Separation of concerns allows for easier testing, maintenance, and future enhancements. The agent logic is independent of the UI framework.

### 2. **Agentic Behavior Implementation**

The agent demonstrates true agentic behavior through:

- **State Management**: Tracks conversation state (IDLE, RESEARCHING, SYNTHESIZING, PLAN_READY, REFINING)
- **Intent Analysis**: Uses LLM to understand user intent, urgency, clarity, and topic drift
- **Proactive Updates**: Provides real-time updates during research ("I'm finding conflicting information about X, should I dig deeper?")
- **Adaptive Responses**: Adjusts communication style based on user type:
  - **Confused User**: Extra patience, clarifying questions, examples
  - **Efficient User**: Quick, concise responses
  - **Chatty User**: Engages naturally, handles off-topic gracefully
  - **Edge Cases**: Graceful error handling, validation, fallbacks

**Rationale**: This creates a more human-like interaction that builds trust and improves user experience.

### 3. **Conversational Quality**

- **Context Awareness**: Maintains conversation history and uses it for coherent responses
- **Natural Language**: Uses GPT-4o for more conversational responses (temperature=0.7)
- **Progress Feedback**: Real-time updates during research operations
- **Conflict Handling**: Proactively identifies and reports conflicts, asks for user input

**Rationale**: High conversational quality is prioritized over pure functionality, as specified in the requirements.

### 4. **Research Strategy**

- **Multi-Source**: Fetches from 5+ sources by default
- **Fallback Chain**: SerpAPI → DuckDuckGo → Stub (ensures app works even without API keys)
- **Content Extraction**: Intelligent HTML parsing with main content detection
- **Summarization**: Each source is summarized with key points and potential questions

**Rationale**: Multiple sources provide comprehensive coverage, while fallbacks ensure reliability.

### 5. **Account Plan Structure**

Plans are generated with structured sections:
- Executive Summary
- Company Overview
- Key Contacts to Target
- Pain Points & Challenges
- Opportunities (where AI/technology can help)
- Competitors & Market Position
- Recommended Outreach Steps

Each section is independently editable, allowing users to refine specific parts without regenerating the entire plan.

**Rationale**: Structured output is more actionable, and section-by-section editing provides granular control.

### 6. **Error Handling & Edge Cases**

- **API Failures**: Graceful fallbacks when APIs are unavailable
- **Invalid Inputs**: Intent analysis detects and handles unclear requests
- **Off-Topic**: Detects topic drift and gently redirects
- **Empty Results**: Fallback search methods ensure something is always returned
- **Network Issues**: Timeout handling and error messages

**Rationale**: Robust error handling ensures the app works reliably in various scenarios.

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8 or higher
- OpenAI API key (optional - app works in Fallback Mode without it!)
- SerpAPI key (optional, for better search results)

### Installation Steps

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API keys** (optional - app works in Fallback Mode without them!):
   - **Method 1**: Set environment variables
     ```bash
     export OPENAI_API_KEY="your-key-here"
     export SERPAPI_API_KEY="your-key-here"  # optional
     ```
   - **Method 2**: Enter keys in the app's sidebar (they'll be stored in session)
   - **Method 3**: Use Fallback Mode - no API keys needed! Just check the box in the sidebar.

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** to the URL shown (typically `http://localhost:8501`)

## 📖 Usage Guide

### Basic Workflow

1. **Start a conversation**: Enter a company name or ask to research a company
   - Example: "Research Microsoft" or "I need an account plan for Stripe"

2. **Agent conducts research**: The agent will:
   - Search for information from multiple sources
   - Fetch and summarize each source
   - Detect conflicts and ask if you want to investigate further
   - Generate a structured account plan

3. **Review and edit**: 
   - Review the generated plan
   - Edit individual sections as needed
   - The plan updates in real-time

4. **Export**: Download your plan as DOCX or JSON

### Voice Mode (Future Enhancement)

Voice input is planned as a future enhancement. Currently, the app uses text-based chat which is fully functional.

### Advanced Features

- **Conflict Resolution**: When conflicts are detected, the agent will ask if you want to dig deeper
- **Regeneration**: Click "Regenerate Plan" to create a new version based on the same research
- **Section Editing**: Each section can be edited independently
- **Source Review**: Expand "Research Sources" to see all sources used

## 🎭 Demo Scenarios

### 1. The Confused User

**Scenario**: User is unsure what they want or how to use the system.

**Example Interaction**:
```
User: "I don't know, maybe something about companies?"
Agent: "No problem! I'm here to help you research companies and create account plans. 
        Could you tell me which company you're interested in? For example, you could say 
        'Research Apple' or 'I need info about Microsoft'."
```

**Agent Behavior**: 
- Detects low clarity in intent analysis
- Provides examples and guidance
- Asks clarifying questions patiently
- Uses simpler language

### 2. The Efficient User

**Scenario**: User wants quick results without chit-chat.

**Example Interaction**:
```
User: "Research Tesla. Fast."
Agent: "Researching Tesla now. Gathering information from multiple sources..."
[Research happens quickly]
Agent: "✅ Research complete. Account plan generated below."
```

**Agent Behavior**:
- Detects high urgency
- Minimizes conversational overhead
- Provides concise updates
- Gets to results quickly

### 3. The Chatty User

**Scenario**: User frequently goes off-topic or engages in small talk.

**Example Interaction**:
```
User: "Hey! How's your day? Also, can you research Amazon? I love their delivery service."
Agent: "Hello! I'm doing well, thank you for asking! I appreciate that you like Amazon's 
        delivery - they do have impressive logistics. Let me research Amazon for you now..."
[Research proceeds]
```

**Agent Behavior**:
- Detects topic drift but remains friendly
- Acknowledges off-topic comments briefly
- Gently redirects to main task
- Maintains engagement without being robotic

### 4. Edge Case Users

#### Invalid Inputs
```
User: "Research 12345"
Agent: "I'm not sure '12345' is a company name. Could you clarify which company you'd 
        like me to research? For example, 'Research IBM' or 'Tell me about Google'."
```

#### Beyond Capabilities
```
User: "Can you hack into their systems?"
Agent: "I can't help with that, but I can help you research publicly available 
        information about companies and create account plans. What company would you 
        like to research?"
```

#### Empty/No Results
```
Agent: "I found limited information about [Company]. I'm using fallback sources. 
        The account plan may be less detailed. Would you like me to try different 
        search terms or sources?"
```

## 🔧 Technical Details

### Technology Stack

- **Streamlit**: Web UI framework
- **OpenAI GPT-4o/GPT-4o-mini**: LLM for conversation and analysis
- **BeautifulSoup4**: Web scraping and HTML parsing
- **Requests**: HTTP requests for web content
- **python-docx**: Document generation
- **LangChain**: (Optional) For advanced prompt management

### Key Components

1. **CompanyResearchAgent** (`agent.py`):
   - Manages conversation state and history
   - Analyzes user intent
   - Generates agentic responses
   - Creates and manages account plans

2. **Research Module** (`research.py`):
   - Multi-source search (SerpAPI, DuckDuckGo, stub)
   - Content fetching and extraction
   - Summarization

3. **Streamlit App** (`app.py`):
   - Chat interface
   - Voice input support
   - Section-by-section editing
   - Export functionality

### API Usage

- **OpenAI API**: Used for conversation, intent analysis, summarization, and plan generation
- **SerpAPI** (optional): For reliable web search results
- **DuckDuckGo**: Fallback search (no API key required)

## 🎯 Evaluation Criteria Alignment

### ✅ Conversational Quality
- Natural, context-aware responses
- Handles different user personalities
- Maintains conversation flow
- Provides helpful guidance

### ✅ Agentic Behaviour
- Proactive updates during research
- Asks clarifying questions
- Detects and reports conflicts
- Adapts to user needs

### ✅ Technical Implementation
- Modular, maintainable code
- Error handling and fallbacks
- Efficient API usage
- Extensible architecture

### ✅ Intelligence & Adaptability
- Intent analysis
- Conflict detection
- Multi-source synthesis
- Handles edge cases gracefully

## 🐛 Troubleshooting

### "Unable to call OpenAI API" or "Quota Exceeded"
- **Solution 1**: Enable **Fallback Mode** in the sidebar (no API required!)
- **Solution 2**: Check that your OpenAI API key is correctly set
- **Solution 3**: Verify the key has sufficient credits
- **Solution 4**: Ensure you're using a valid API key format

**Note**: The app works perfectly in Fallback Mode - just check the "Use Fallback Mode" box in the sidebar!

### "No search results found"
- The app will use fallback methods, but results may be less accurate
- Consider adding a SerpAPI key for better search results
- Check your internet connection

### Voice input (Future Feature)
- Voice input is planned as a future enhancement
- Currently, text-based chat is the primary interaction method

### Slow research
- Research involves multiple API calls and web requests
- Consider reducing the number of sources in the code
- SerpAPI is faster than fallback methods

## 📝 Future Enhancements

Potential improvements:
- Caching research results
- Support for multiple companies in one session
- Integration with LinkedIn for contact discovery
- Advanced conflict resolution workflows
- Custom section templates
- Multi-language support
- Batch processing for multiple companies

## 📄 License

This project is provided as-is for evaluation purposes.

## 🙏 Acknowledgments

Built with:
- Streamlit for the UI framework
- OpenAI for language model capabilities
- BeautifulSoup for web scraping
- The open-source community

---

**Note**: This application is designed to demonstrate agentic AI behavior, conversational quality, and technical implementation. It prioritizes user experience and adaptability over pure functionality.

