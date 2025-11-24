"""
Agentic Company Research Assistant - Core Agent Logic
Handles conversation, research orchestration, and account plan generation
"""

import os
import re
import json
from typing import Dict, List, Optional, Tuple, TYPE_CHECKING
from dataclasses import dataclass, asdict
from enum import Enum

if TYPE_CHECKING:
    from openai import OpenAI

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None  # type: ignore


class AgentState(Enum):
    """Current state of the agent"""
    IDLE = "idle"
    GATHERING_REQUIREMENTS = "gathering_requirements"
    RESEARCHING = "researching"
    SYNTHESIZING = "synthesizing"
    PLAN_READY = "plan_ready"
    REFINING = "refining"


@dataclass
class ResearchSource:
    """Represents a research source"""
    title: str
    url: str
    summary: str
    raw_text: str
    confidence: float = 0.5


@dataclass
class AccountPlanSection:
    """Represents a section of the account plan"""
    name: str
    content: str
    editable: bool = True


@dataclass
class AccountPlan:
    """Complete account plan structure"""
    company_name: str
    sections: List[AccountPlanSection]
    sources: List[ResearchSource]
    conflicts: List[str]
    last_updated: str


class CompanyResearchAgent:
    """
    Main agent class that orchestrates company research and account plan generation.
    Implements agentic behavior: asks questions, provides updates, handles edge cases.
    """
    
    def __init__(self, openai_client: Optional["OpenAI"] = None):
        self.client = openai_client
        self.state = AgentState.IDLE
        self.conversation_history: List[Dict] = []
        self.current_company: Optional[str] = None
        self.research_sources: List[ResearchSource] = []
        self.account_plan: Optional[AccountPlan] = None
        self.user_preferences: Dict = {}
        
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None):
        """Add a message to conversation history"""
        msg = {"role": role, "content": content}
        if metadata:
            msg["metadata"] = metadata
        self.conversation_history.append(msg)
        
    def get_conversation_context(self, max_messages: int = 10) -> List[Dict]:
        """Get recent conversation context for LLM"""
        return self.conversation_history[-max_messages:]
    
    def analyze_user_intent(self, user_message: str) -> Dict:
        """
        Analyze user message to understand intent and extract information.
        Returns dict with: intent, company_name, urgency, clarity, topic_drift
        """
        if not self.client:
            return {"intent": "unknown", "company_name": None, "urgency": "normal", "clarity": "clear", "topic_drift": False}
        
        prompt = f"""Analyze this user message in the context of a company research assistant conversation.

User message: "{user_message}"

Previous context: {len(self.conversation_history)} messages in conversation.

Determine:
1. Intent: "start_research", "clarify", "refine_plan", "off_topic", "small_talk", "edge_case"
2. Company name (if mentioned): extract the company name or null
3. Urgency: "high" (wants quick results), "normal", "low"
4. Clarity: "clear", "confused" (user seems unsure), "vague"
5. Topic drift: true if user goes off-topic, false otherwise

Respond in JSON format:
{{"intent": "...", "company_name": "... or null", "urgency": "...", "clarity": "...", "topic_drift": true/false}}"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an intent analyzer for a company research assistant. Respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            # Use fallback module for better analysis
            try:
                from fallback import analyze_intent_fallback
                return analyze_intent_fallback(user_message)
            except ImportError:
                # Basic fallback if fallback module not available
                company_match = re.search(r'\b([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*)\b', user_message)
                return {
                    "intent": "start_research" if company_match else "clarify",
                    "company_name": company_match.group(1) if company_match else None,
                    "urgency": "normal",
                    "clarity": "clear",
                    "topic_drift": False
                }
    
    def generate_agentic_response(self, user_message: str, research_progress: Optional[Dict] = None, openai_client: Optional["OpenAI"] = None) -> str:
        """
        Generate a conversational, agentic response that:
        - Provides updates during research
        - Asks clarifying questions when needed
        - Handles edge cases gracefully
        - Maintains natural conversation flow
        """
        # Use provided client or fall back to instance client
        client_to_use = openai_client or self.client
        
        if not client_to_use:
            # Try fallback mode instead of asking for API key
            try:
                from fallback import generate_fallback_response
                return generate_fallback_response(user_message, self.get_conversation_context())
            except ImportError:
                return "I'm ready to help you research companies! You can enable 'Fallback Mode' in the sidebar to use the app without an API key, or enter your OpenAI API key in the sidebar."
        
        # Build context
        context_messages = [
            {
                "role": "system",
                "content": """You are a helpful, agentic Company Research Assistant. Your personality:
- Proactive: Provide updates during research ("I'm finding conflicting information about X, should I dig deeper?")
- Conversational: Speak naturally, not robotically
- Adaptive: Handle confused users with patience, efficient users with speed, chatty users with engagement
- Transparent: Explain what you're doing and why
- Helpful: Ask clarifying questions when needed, but don't over-question

Current state: """ + self.state.value
            }
        ]
        
        # Add conversation history
        for msg in self.get_conversation_context(8):
            if msg["role"] in ["user", "assistant"]:
                context_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        # Add current user message
        context_messages.append({"role": "user", "content": user_message})
        
        # Add research progress if available
        if research_progress:
            progress_note = f"\n[Research Status: {research_progress.get('status', 'unknown')}]"
            if research_progress.get('conflicts'):
                progress_note += f"\n[Found conflicts: {', '.join(research_progress['conflicts'][:2])}]"
            context_messages[-1]["content"] += progress_note
        
        try:
            response = client_to_use.chat.completions.create(
                model="gpt-4o",
                messages=context_messages,
                temperature=0.7,  # More conversational
                max_tokens=500
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            error_str = str(e)
            # Check for quota/rate limit errors
            if "quota" in error_str.lower() or "429" in error_str or "insufficient_quota" in error_str.lower():
                # Use fallback for quota errors
                try:
                    from fallback import generate_fallback_response
                    return generate_fallback_response(user_message, self.get_conversation_context())
                except ImportError:
                    return "I've hit my API quota limit, but I can still help you! I'm using a fallback mode. What company would you like to research?"
            # Use fallback for other errors
            try:
                from fallback import generate_fallback_response
                return generate_fallback_response(user_message, self.get_conversation_context())
            except ImportError:
                return f"I encountered an error: {error_str[:100]}. Let's continue our conversation using fallback mode."
    
    def detect_conflicts_in_sources(self, sources: List[ResearchSource]) -> List[str]:
        """Detect conflicting information across research sources"""
        if not self.client or len(sources) < 2:
            return []
        
        source_summaries = "\n\n".join([
            f"Source {i+1}: {s.title}\n{s.summary}" 
            for i, s in enumerate(sources)
        ])
        
        prompt = f"""Analyze these research sources for conflicting information about the company.
Identify specific contradictions or discrepancies. List them clearly.

Sources:
{source_summaries}

Respond with a JSON array of conflict descriptions:
["Conflict 1 description", "Conflict 2 description", ...]"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a critical analyst. Identify conflicts in research sources. Respond with JSON array."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
            # Handle both array and object formats
            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and "conflicts" in result:
                return result["conflicts"]
            else:
                return []
        except Exception:
            # Use fallback conflict detection
            try:
                from fallback import detect_conflicts_fallback
                return detect_conflicts_fallback(sources)
            except ImportError:
                return []
    
    def generate_account_plan_sections(self, company_name: str, sources: List[ResearchSource]) -> List[AccountPlanSection]:
        """Generate structured account plan sections from research"""
        if not self.client:
            # Use fallback plan generation when no client
            try:
                from fallback import generate_account_plan_fallback, enhance_plan_with_sources
                sections = generate_account_plan_fallback(company_name, sources)
                sections = enhance_plan_with_sources(company_name, sections, sources)
                return sections
            except ImportError:
                return [AccountPlanSection(
                    name="Account Plan",
                    content=f"Account plan for {company_name}.\n\nNote: Generated using fallback mode. Please edit sections as needed.",
                    editable=True
                )]
        
        source_data = "\n\n".join([
            f"Source: {s.title}\nSummary: {s.summary}" 
            for s in sources
        ])
        
        prompt = f"""Create a comprehensive Account Plan for {company_name} based on the following research sources.

Required sections (each as a separate section):
1. Executive Summary
2. Company Overview
3. Key Contacts to Target
4. Pain Points & Challenges
5. Opportunities (where AI/technology can help)
6. Competitors & Market Position
7. Recommended Outreach Steps (next 3 steps)

Format each section as:
SECTION_NAME: [content with bullet points]

Sources:
{source_data}"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are an expert sales/account planning assistant. Create structured, actionable account plans."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            plan_text = response.choices[0].message.content.strip()
            return self._parse_plan_sections(plan_text)
        except Exception as e:
            # Use fallback plan generation
            try:
                from fallback import generate_account_plan_fallback, enhance_plan_with_sources
                sections = generate_account_plan_fallback(company_name, sources)
                sections = enhance_plan_with_sources(company_name, sections, sources)
                return sections
            except ImportError:
                return [AccountPlanSection(
                    name="Account Plan",
                    content=f"Account plan for {company_name}.\n\nNote: Generated using fallback mode. Please edit sections as needed.",
                    editable=True
                )]
    
    def _parse_plan_sections(self, plan_text: str) -> List[AccountPlanSection]:
        """Parse account plan text into structured sections"""
        sections = []
        current_section = None
        current_content = []
        
        lines = plan_text.split('\n')
        
        for line in lines:
            # Detect section headers (various formats)
            if re.match(r'^#+\s+', line) or re.match(r'^[A-Z][A-Z\s&]+:$', line) or re.match(r'^\d+\.\s+[A-Z]', line):
                # Save previous section
                if current_section:
                    sections.append(AccountPlanSection(
                        name=current_section,
                        content='\n'.join(current_content).strip(),
                        editable=True
                    ))
                
                # Start new section
                current_section = re.sub(r'^#+\s+|^\d+\.\s+|:$', '', line).strip()
                current_content = []
            else:
                if current_section:
                    current_content.append(line)
                else:
                    # Content before first section
                    if not sections:
                        sections.append(AccountPlanSection(
                            name="Introduction",
                            content="",
                            editable=True
                        ))
                    if sections:
                        sections[0].content += line + '\n'
        
        # Save last section
        if current_section:
            sections.append(AccountPlanSection(
                name=current_section,
                content='\n'.join(current_content).strip(),
                editable=True
            ))
        
        # If no sections found, create one
        if not sections:
            sections.append(AccountPlanSection(
                name="Account Plan",
                content=plan_text,
                editable=True
            ))
        
        return sections
    
    def update_section(self, section_name: str, new_content: str) -> bool:
        """Update a specific section of the account plan"""
        if not self.account_plan:
            return False
        
        for section in self.account_plan.sections:
            if section.name.lower() == section_name.lower():
                section.content = new_content
                return True
        
        return False
    
    def get_plan_as_text(self) -> str:
        """Get the complete account plan as formatted text"""
        if not self.account_plan:
            return "No account plan generated yet."
        
        lines = [f"# Account Plan: {self.account_plan.company_name}\n"]
        for section in self.account_plan.sections:
            lines.append(f"\n## {section.name}\n")
            lines.append(section.content)
            lines.append("\n")
        
        return '\n'.join(lines)

