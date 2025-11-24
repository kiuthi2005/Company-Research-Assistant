"""
Company Research Assistant - Main Streamlit Application
Interactive conversational agent for company research and account plan generation
"""

import os
import streamlit as st
from openai import OpenAI
from io import BytesIO
from docx import Document
import json
from datetime import datetime

from agent import CompanyResearchAgent, AgentState
from research import research_company

# Page configuration
st.set_page_config(
    page_title="Company Research Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .stChatMessage {
        padding: 1rem;
    }
    .agent-message {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .section-editor {
        border: 2px solid #e0e0e0;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'agent' not in st.session_state:
        st.session_state.agent = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'research_in_progress' not in st.session_state:
        st.session_state.research_in_progress = False
    if 'account_plan' not in st.session_state:
        st.session_state.account_plan = None
    if 'editing_section' not in st.session_state:
        st.session_state.editing_section = None
    # Multi-company support: store account plans for multiple companies
    if 'company_plans' not in st.session_state:
        st.session_state.company_plans = {}  # {company_name: AccountPlan}
    if 'current_company' not in st.session_state:
        st.session_state.current_company = None  # Currently active company


def get_openai_client():
    """Get OpenAI client from session state or environment"""
    api_key = st.session_state.get('openai_api_key') or os.environ.get('OPENAI_API_KEY')
    if api_key:
        try:
            return OpenAI(api_key=api_key)
        except Exception:
            return None
    return None


def progress_callback(status: str, message: str):
    """Callback for research progress updates"""
    st.session_state.research_progress = {"status": status, "message": message}
    if status in ["fetching", "summarizing"]:
        # Show progress in chat
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"🔄 {message}",
            "type": "progress"
        })


def display_chat_message(role: str, content: str, message_type: str = "normal"):
    """Display a chat message with appropriate styling"""
    if role == "user":
        with st.chat_message("user"):
            st.write(content)
    else:
        with st.chat_message("assistant"):
            if message_type == "progress":
                st.info(content)
            elif message_type == "conflict":
                st.warning(content)
            else:
                st.write(content)


def main():
    """Main application"""
    initialize_session_state()
    
    # Sidebar for settings
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # API Keys
        openai_key = st.text_input(
            "OpenAI API Key",
            value=st.session_state.get('openai_api_key', ''),
            type="password",
            help="Required for AI-powered research and conversation"
        )
        if openai_key:
            st.session_state.openai_api_key = openai_key
            os.environ['OPENAI_API_KEY'] = openai_key
        
        serpapi_key = st.text_input(
            "SerpAPI Key (Optional)",
            value=st.session_state.get('serpapi_api_key', ''),
            type="password",
            help="For better web search results. Works without it using fallback methods."
        )
        if serpapi_key:
            st.session_state.serpapi_api_key = serpapi_key
            os.environ['SERPAPI_API_KEY'] = serpapi_key
        
        st.divider()
        
        # Demo/Fallback mode toggle
        demo_mode = st.checkbox(
            "🔄 Use Fallback Mode (No API Required)",
            value=st.session_state.get('demo_mode', False),
            help="Enable this to use the app without OpenAI API or when you've exceeded quota limits. Uses rule-based responses and templates."
        )
        st.session_state.demo_mode = demo_mode
        
        # Initialize agent
        client = get_openai_client() if not demo_mode else None
        
        # Update agent's client if it changed
        if st.session_state.agent and client and not st.session_state.agent.client:
            st.session_state.agent.client = client
        
        # Initialize agent (with or without client)
        if st.session_state.agent is None:
            st.session_state.agent = CompanyResearchAgent(client)
            greeting = "Hello! I'm your Company Research Assistant. I can help you research companies and generate account plans."
            if demo_mode:
                greeting += " (Running in Fallback Mode - no API calls required)"
            greeting += " What company would you like to research?"
            
            st.session_state.agent.add_message("assistant", greeting)
            st.session_state.messages.append({
                "role": "assistant",
                "content": greeting,
                "type": "normal"
            })
        
        if not client and not demo_mode:
            st.info("💡 **Tip:** You can enable 'Fallback Mode' above to use the app without an API key or when you've exceeded quota limits!")
        elif demo_mode:
            st.success("✅ **Fallback Mode Active** - App will work without OpenAI API calls")
        
        st.divider()
        st.markdown("### 📖 How to Use")
        st.markdown("""
        1. Enter your OpenAI API key
        2. Start chatting about a company
        3. I'll research and generate an account plan
        4. Edit sections as needed
        5. Export your plan
        """)
    
    # Main content area
    st.title("🔍 Company Research Assistant")
    st.markdown("**Interactive AI Agent for Company Research & Account Plan Generation**")
    
    # Chat interface
    chat_container = st.container()
    
    with chat_container:
        # Display conversation history
        for msg in st.session_state.messages:
            display_chat_message(
                msg["role"],
                msg["content"],
                msg.get("type", "normal")
            )
    
    # Text input (voice input is a future enhancement)
    user_input = st.chat_input("Type your message here...")
    
    # Process user input (works with or without client in fallback mode)
    if user_input and st.session_state.agent:
        # Get current client (may have been updated in sidebar)
        current_client = get_openai_client() if not st.session_state.get('demo_mode', False) else None
        if current_client and not st.session_state.agent.client:
            st.session_state.agent.client = current_client
        
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "type": "normal"
        })
        st.session_state.agent.add_message("user", user_input)
        
        # Analyze intent with edge case detection
        intent_analysis = st.session_state.agent.analyze_user_intent(user_input)
        
        # Initialize response variable
        response = None
        
        # Check for follow-up questions and edge cases
        try:
            from edge_case_handler import (
                detect_user_type, detect_edge_case, detect_follow_up_question,
                generate_adaptive_response
            )
            
            user_type = detect_user_type(user_input)
            edge_case = detect_edge_case(user_input) or intent_analysis.get("edge_case")
            follow_up = None
            
            # Check for follow-up questions about the researched company
            if st.session_state.account_plan:
                follow_up = detect_follow_up_question(user_input, st.session_state.account_plan)
            
            # Generate adaptive response if edge case or follow-up detected
            if edge_case or follow_up:
                adaptive_response = generate_adaptive_response(
                    user_input, user_type, edge_case, follow_up,
                    st.session_state.account_plan,
                    st.session_state.agent.research_sources if hasattr(st.session_state.agent, 'research_sources') else st.session_state.account_plan.sources if st.session_state.account_plan else None
                )
                if adaptive_response:
                    response = adaptive_response
            elif user_type in ["confused", "efficient", "chatty"] and not intent_analysis.get("intent") == "start_research":
                # Use adaptive response for user types (but not for research requests)
                adaptive_response = generate_adaptive_response(
                    user_input, user_type, None, None,
                    st.session_state.account_plan,
                    st.session_state.agent.research_sources if hasattr(st.session_state.agent, 'research_sources') else st.session_state.account_plan.sources if st.session_state.account_plan else None
                )
                if adaptive_response:
                    response = adaptive_response
        except ImportError:
            # Edge case handler not available, use normal flow
            pass
        
        # Handle different intents (only if response not set by edge case handler)
        if response is None:
            if intent_analysis.get("intent") == "start_research":
                company_name = intent_analysis.get("company_name")
                # Try to extract company name from user input if not detected
                if not company_name:
                    # Simple extraction: look for capitalized words that might be company names
                    words = user_input.split()
                    potential_companies = [w for w in words if w[0].isupper() and len(w) > 2]
                    company_name = ' '.join(potential_companies[:2]) if potential_companies else None
                
                if not company_name or len(company_name) < 2:
                    # Ask for clarification
                    response = st.session_state.agent.generate_agentic_response(
                        "The user wants to start research but I need the company name. Ask politely for the company name.",
                        openai_client=current_client
                    )
                else:
                    # Start research
                    st.session_state.agent.current_company = company_name
                    st.session_state.agent.state = AgentState.RESEARCHING
                    
                    response = st.session_state.agent.generate_agentic_response(
                        f"I'm starting research on {company_name}. This may take a moment...",
                        openai_client=current_client
                    )
                    
                    # Perform research
                    with st.spinner(f"Researching {company_name}..."):
                        research_results = research_company(
                            company_name,
                            current_client,  # Use current_client (may have been updated)
                            num_sources=5,
                            use_serpapi=bool(st.session_state.get('serpapi_api_key')),
                            progress_callback=progress_callback
                        )
                        
                        # Convert to ResearchSource objects
                        from agent import ResearchSource
                        sources = [
                            ResearchSource(
                                title=r['title'],
                                url=r['link'],
                                summary=r['summary'],
                                raw_text=r['raw_text']
                            )
                            for r in research_results
                        ]
                        
                        st.session_state.agent.research_sources = sources
                        
                        # Detect conflicts
                        conflicts = st.session_state.agent.detect_conflicts_in_sources(sources)
                        
                        conflict_msg = ""
                        if conflicts:
                            conflict_msg = "⚠️ I found some conflicting information:\n\n" + "\n".join([f"• {c}" for c in conflicts[:3]])
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": conflict_msg,
                                "type": "conflict"
                            })
                            st.session_state.agent.add_message("assistant", conflict_msg)
                        
                        # Generate account plan - ensure company name is clean and sources are fresh
                        st.session_state.agent.state = AgentState.SYNTHESIZING
                        
                        # Clean company name
                        company_name_clean = company_name.strip()
                        
                        # Ensure sources are fresh for this company (no data leakage)
                        # Create new source objects to avoid any reference issues
                        from agent import ResearchSource
                        fresh_sources = [
                            ResearchSource(
                                title=s.title,
                                url=s.url,
                                summary=s.summary,
                                raw_text=s.raw_text
                            )
                            for s in sources
                        ]
                        
                        # Generate sections for THIS specific company with THIS company's sources
                        # Clear any potential cached state in the agent
                        sections = st.session_state.agent.generate_account_plan_sections(company_name_clean, fresh_sources)
                        
                        # Ensure sections are completely fresh objects (not shared references)
                        from agent import AccountPlanSection
                        fresh_sections_list = []
                        for section in sections:
                            # Create completely new section object
                            new_section = AccountPlanSection(
                                name=section.name,
                                content=section.content,  # Content should already be company-specific
                                editable=section.editable
                            )
                            fresh_sections_list.append(new_section)
                        
                        from agent import AccountPlan
                        account_plan = AccountPlan(
                            company_name=company_name_clean,
                            sections=fresh_sections_list,  # Use fresh sections list
                            sources=fresh_sources,
                            conflicts=conflicts,
                            last_updated=datetime.now().isoformat()
                        )
                        
                        # Store in multi-company dictionary
                        st.session_state.company_plans[company_name_clean] = account_plan
                        st.session_state.current_company = company_name_clean
                        st.session_state.account_plan = account_plan  # Keep for backward compatibility
                        st.session_state.agent.account_plan = account_plan
                        st.session_state.agent.state = AgentState.PLAN_READY
                        
                        completion_msg = f"✅ I've completed research on {company_name} and generated an account plan! You can review and edit it below."
                        if conflicts:
                            completion_msg += "\n\nWould you like me to investigate the conflicts further?"
                        
                        response = completion_msg
            
            elif intent_analysis.get("intent") == "refine_plan":
                # User wants to refine the existing plan
                if st.session_state.account_plan:
                    response = st.session_state.agent.generate_agentic_response(
                        user_input + " [User wants to refine the account plan. Help them understand what can be edited and how.]",
                        openai_client=current_client
                    )
                else:
                    response = "I don't have an account plan yet. Would you like me to research a company first?"
            
            elif intent_analysis.get("intent") == "off_topic" or intent_analysis.get("topic_drift"):
                # Handle off-topic gracefully
                response = st.session_state.agent.generate_agentic_response(
                    user_input + " [Note: User went off-topic. Gently redirect to company research while being friendly.]",
                    openai_client=current_client
                )
            
            elif intent_analysis.get("clarity") == "confused":
                # Handle confused user with extra patience
                response = st.session_state.agent.generate_agentic_response(
                    user_input + " [Note: User seems confused. Be extra patient, ask clarifying questions, and provide examples.]",
                    openai_client=current_client
                )
        
        else:
            # General conversation - check for follow-up questions first
            if response is None:
                # Check for joke requests FIRST
                if any(word in user_input.lower() for word in ['joke', 'funny', 'humor', 'crack a joke', 'make me laugh', 'tell me a joke']):
                    try:
                        from edge_case_handler import handle_joke_request
                        current_company = st.session_state.current_company or (st.session_state.account_plan.company_name if st.session_state.account_plan else None)
                        response = handle_joke_request(user_input, current_company)
                    except Exception as e:
                        response = "Why did the chatbot go to business school? To learn how to make better conversation! 😊 How can I help you research a company?"
                
                # Check if this is a research request for a new company
                if response is None:
                    try:
                        from company_context import is_research_request, extract_mentioned_company
                        if is_research_request(user_input):
                            mentioned_company = extract_mentioned_company(user_input, list(st.session_state.company_plans.keys()))
                            if mentioned_company:
                                # Check if already researched
                                if mentioned_company in st.session_state.company_plans:
                                    st.session_state.current_company = mentioned_company
                                    st.session_state.account_plan = st.session_state.company_plans[mentioned_company]
                                    response = f"I already have research on {mentioned_company}. What would you like to know about them?"
                                else:
                                    # Trigger new research
                                    intent_analysis = st.session_state.agent.analyze_user_intent(user_input)
                                    if intent_analysis.get("intent") == "start_research":
                                        # This will be handled by the research flow below
                                        pass
                            else:
                                response = "I'd be happy to research a company for you! Which company would you like me to research?"
                    except Exception as e:
                        pass
                
                # Determine which company context to use
                target_company_plan = None
                target_company = None
                if response is None:
                    try:
                        from company_context import get_company_context
                        target_company = get_company_context(
                            user_input, 
                            st.session_state.company_plans, 
                            st.session_state.current_company
                        )
                        if target_company and target_company in st.session_state.company_plans:
                            target_company_plan = st.session_state.company_plans[target_company]
                            st.session_state.current_company = target_company
                            st.session_state.account_plan = target_company_plan  # Update for backward compatibility
                    except Exception as e:
                        target_company_plan = st.session_state.account_plan
                        target_company = st.session_state.current_company
                
                # Check for irrelevant questions (not about company)
                if response is None and target_company_plan:
                    try:
                        from enhanced_extraction import is_irrelevant_company_question, get_professional_irrelevant_response
                        if is_irrelevant_company_question(user_input, target_company_plan.company_name):
                            response = get_professional_irrelevant_response(target_company_plan.company_name)
                    except ImportError:
                        pass
                
                # Check if this is a follow-up question about a specific company
                if response is None and target_company_plan:
                    try:
                        from edge_case_handler import detect_follow_up_question, answer_follow_up_question
                        # Create a temporary account plan context for the question
                        follow_up_type = detect_follow_up_question(user_input, target_company_plan)
                        if follow_up_type:
                            # Get sources for this company
                            sources = None
                            if hasattr(st.session_state.agent, 'research_sources') and st.session_state.agent.research_sources:
                                sources = st.session_state.agent.research_sources
                            elif target_company_plan.sources:
                                sources = target_company_plan.sources
                            
                            if sources:
                                response = answer_follow_up_question(
                                    follow_up_type,
                                    target_company_plan,
                                    sources,
                                    user_input  # Pass user message for context
                                )
                    except Exception as e:
                        pass
                
                # If still no response, check if user is asking about existing plan
                if response is None:
                    if st.session_state.account_plan and any(word in user_input.lower() for word in ['plan', 'section', 'edit', 'change', 'update']):
                        response = st.session_state.agent.generate_agentic_response(
                            user_input + " [User is asking about the account plan. Reference the plan sections below and help them edit.]",
                            openai_client=current_client
                        )
                    else:
                        # General conversation
                        response = st.session_state.agent.generate_agentic_response(user_input, openai_client=current_client)
                
                # Final safety check - ensure response is never None
                if response is None or response == "None" or str(response).strip() == "":
                    try:
                        from fallback import generate_fallback_response
                        response = generate_fallback_response(user_input, st.session_state.agent.get_conversation_context() if st.session_state.agent else None)
                        print(f"[DEBUG] Response after fallback call: {response!r}")
                    except Exception as e:
                        import traceback
                        print("[FALLBACK ERROR] Exception in fallback response:", e)
                        traceback.print_exc()
                    
                    # Ultimate fallback
                    if response is None or response == "None" or str(response).strip() == "":
                        if st.session_state.company_plans:
                            companies_list = ", ".join(list(st.session_state.company_plans.keys())[:3])
                            response = f"I'm here to help you with company research and account plans. I currently have research on: {companies_list}. What would you like to know about these companies, or would you like me to research a new company?"
                        else:
                            response = "I'm here to help you with company research and account plans. Could you tell me which company you'd like to research?"
        
        # Add assistant response
        st.session_state.messages.append({
            "role": "assistant",
            "content": response,
            "type": "normal"
        })
        st.session_state.agent.add_message("assistant", response)
        
        # Rerun to show new messages
        st.rerun()
    
    # Account Plan Display and Editing
    # Determine which account plan to display
    plan_to_display = None
    
    # Priority: Use current_company's plan if available, otherwise use account_plan
    if st.session_state.current_company and st.session_state.current_company in st.session_state.company_plans:
        # Get the plan for current company
        stored_plan = st.session_state.company_plans[st.session_state.current_company]
        # Verify it's the correct plan (company name should match)
        if stored_plan.company_name == st.session_state.current_company:
            plan_to_display = stored_plan
        else:
            # If mismatch, find the correct plan by company name
            for name, plan in st.session_state.company_plans.items():
                if plan.company_name == st.session_state.current_company:
                    plan_to_display = plan
                    break
            else:
                # Fallback: use stored plan anyway
                plan_to_display = stored_plan
        # Also update account_plan for backward compatibility
        st.session_state.account_plan = plan_to_display
    elif st.session_state.account_plan:
        plan_to_display = st.session_state.account_plan
        # Update current_company if not set
        if not st.session_state.current_company:
            st.session_state.current_company = plan_to_display.company_name
    
    if plan_to_display:
        st.divider()
        st.header("📋 Account Plan")
        st.markdown(f"**Company:** {plan_to_display.company_name}")
        
        # Section-by-section editing
        # Use company name in key to ensure unique keys per company (prevents caching issues)
        company_key = plan_to_display.company_name.replace(" ", "_").replace(".", "_")
        for i, section in enumerate(plan_to_display.sections):
            with st.expander(f"✏️ {section.name}", expanded=(i == 0)):
                if section.editable:
                    edited_content = st.text_area(
                        f"Edit {section.name}",
                        value=section.content,
                        height=200,
                        key=f"section_{company_key}_{i}_{section.name}",
                        label_visibility="collapsed"
                    )
                    if edited_content != section.content:
                        section.content = edited_content
                        # Update in both the plan and company_plans
                        if st.session_state.agent:
                            st.session_state.agent.update_section(section.name, edited_content)
                        # Update in company_plans if current_company is set
                        if st.session_state.current_company and st.session_state.current_company in st.session_state.company_plans:
                            # Find and update the section in the stored plan
                            for stored_section in st.session_state.company_plans[st.session_state.current_company].sections:
                                if stored_section.name == section.name:
                                    stored_section.content = edited_content
                                    break
                else:
                    st.write(section.content)
        
        # Export options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Export as DOCX"):
                doc = Document()
                doc.add_heading(f'Account Plan: {plan_to_display.company_name}', level=1)
                
                for section in plan_to_display.sections:
                    doc.add_heading(section.name, level=2)
                    for line in section.content.split('\n'):
                        if line.strip():
                            doc.add_paragraph(line)
                
                bio = BytesIO()
                doc.save(bio)
                bio.seek(0)
                
                st.download_button(
                    "Download DOCX",
                    data=bio.getvalue(),
                    file_name=f"{plan_to_display.company_name.replace(' ', '_')}_account_plan.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )
        
        with col2:
            if st.button("📄 Export as JSON"):
                plan_dict = {
                    "company_name": plan_to_display.company_name,
                    "sections": [
                        {"name": s.name, "content": s.content, "editable": s.editable}
                        for s in plan_to_display.sections
                    ],
                    "sources": [
                        {"title": s.title, "url": s.url}
                        for s in plan_to_display.sources
                    ],
                    "conflicts": plan_to_display.conflicts,
                    "last_updated": plan_to_display.last_updated
                }
                json_str = json.dumps(plan_dict, indent=2)
                st.download_button(
                    "Download JSON",
                    data=json_str,
                    file_name=f"{plan_to_display.company_name.replace(' ', '_')}_account_plan.json",
                    mime="application/json"
                )
        
        with col3:
            if st.button("🔄 Regenerate Plan"):
                if st.session_state.agent and plan_to_display.sources:
                    with st.spinner("Regenerating account plan..."):
                        sections = st.session_state.agent.generate_account_plan_sections(
                            plan_to_display.company_name,
                            plan_to_display.sources
                        )
                        plan_to_display.sections = sections
                        # Update in company_plans
                        if st.session_state.current_company and st.session_state.current_company in st.session_state.company_plans:
                            st.session_state.company_plans[st.session_state.current_company].sections = sections
                        st.rerun()
        
        # Research sources
        with st.expander("📚 Research Sources"):
            for source in plan_to_display.sources:
                st.markdown(f"- [{source.title}]({source.url})")
                st.caption(source.summary[:200] + "..." if len(source.summary) > 200 else source.summary)
        
        # Conflicts
        if plan_to_display.conflicts:
            with st.expander("⚠️ Detected Conflicts"):
                for conflict in plan_to_display.conflicts:
                    st.warning(conflict)
        
        # Show all researched companies if multiple
        if len(st.session_state.company_plans) > 1:
            st.divider()
            st.subheader("📊 All Researched Companies")
            for company_name, plan in st.session_state.company_plans.items():
                is_current = (company_name == st.session_state.current_company)
                st.markdown(f"{'✅ **Currently Viewing:** ' if is_current else ''}{company_name} (Last updated: {plan.last_updated[:10]})")


if __name__ == "__main__":
    main()

