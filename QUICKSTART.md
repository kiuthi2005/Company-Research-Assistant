# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Choose Your Mode
- **Option A - Fallback Mode (Recommended for Testing)**: 
  - No API keys needed! Just check "Use Fallback Mode" in the sidebar
  - Works without OpenAI API - perfect if you've exceeded quota
- **Option B - Full AI Mode**: 
  - **OpenAI API Key**: Get one at https://platform.openai.com/api-keys
  - **SerpAPI Key** (Optional): Get one at https://serpapi.com/

### Step 3: Run the App
```bash
streamlit run app.py
```

The app will open in your browser automatically!

## 💬 Example Conversations

### Simple Research Request
```
You: Research Microsoft
Agent: I'm starting research on Microsoft. This may take a moment...
[Agent researches and generates plan]
Agent: ✅ I've completed research on Microsoft and generated an account plan!
```

### With Conflict Detection
```
Agent: ⚠️ I found some conflicting information:
• Source A says revenue is $50B, Source B says $45B
Should I dig deeper into these conflicts?
You: Yes, please investigate
Agent: [Researches further and updates plan]
```

### Editing Sections
1. Research completes and plan appears
2. Click on any section (e.g., "Pain Points & Challenges")
3. Edit the content in the text area
4. Changes are saved automatically
5. Export when ready!

## 🎯 Tips

- **Voice Mode**: Future enhancement (text chat available now)
- **Multiple Companies**: Start a new conversation for each company
- **Export Options**: Use DOCX for Word documents, JSON for data processing
- **Regeneration**: Click "Regenerate Plan" to get a fresh version with same research

## 🐛 Troubleshooting

**"Unable to call OpenAI API"**
→ Check your API key is correct and has credits

**"No search results found"**
→ App will use fallback methods, but consider adding SerpAPI key

**Voice input** (Future Feature)
→ Voice input is planned as a future enhancement
→ Text-based chat is fully functional

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Try different user personas (confused, efficient, chatty)
- Explore the section-by-section editing features
- Test conflict detection with companies that have mixed information

Happy researching! 🔍

