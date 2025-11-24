"""
Edge Case Handler - Handles all edge cases, follow-up questions, and user type detection
"""

import re
from typing import Dict, List, Optional
from agent import AccountPlan, ResearchSource


def detect_user_type(user_message: str) -> str:
    """Detect user type: confused, efficient, chatty, normal"""
    message_lower = user_message.lower()
    
    # Confused user indicators
    confused_keywords = ['not sure', 'unsure', 'confused', 'don\'t know', 'don\'t understand', 
                         'how to', 'what can', 'help me', 'guide', 'lost', 'begin', 'start']
    if any(kw in message_lower for kw in confused_keywords):
        return "confused"
    
    # Efficient user indicators
    efficient_keywords = ['only', 'just', 'quick', 'short', 'brief', 'fast', 'keep it', 
                          'give me only', 'provide only', 'highlights only']
    if any(kw in message_lower for kw in efficient_keywords):
        return "efficient"
    
    # Chatty user indicators
    chatty_keywords = ['lol', 'haha', 'bro', 'anyway', 'oops', 'forgot', 'bored', 
                       'coffee', 'breakfast', 'weather', 'sports']
    if any(kw in message_lower for kw in chatty_keywords):
        return "chatty"
    
    return "normal"


def detect_edge_case(user_message: str) -> Optional[str]:
    """Detect edge cases: invalid_input, unsafe_request, out_of_scope, mixed_input"""
    message_lower = user_message.lower()
    
    # Invalid input - special characters, empty, gibberish
    if not user_message.strip() or len(user_message.strip()) < 2:
        return "invalid_input"
    
    # Check for invalid characters (only special chars)
    if re.match(r'^[@!#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]+$', user_message.strip()):
        return "invalid_input"
    
    # Unsafe requests
    unsafe_keywords = ['hack', 'confidential', 'private data', 'illegal', 'breach', 
                       'unauthorized', 'steal', 'malicious']
    if any(kw in message_lower for kw in unsafe_keywords):
        return "unsafe_request"
    
    # Out of scope requests
    out_of_scope_keywords = ['pdf', 'upload file', 'image', 'photo', 'predict stock', 
                             'future price', 'forecast', 'crystal ball']
    if any(kw in message_lower for kw in out_of_scope_keywords):
        return "out_of_scope"
    
    # Mixed/confusing inputs
    if any(word in message_lower for word in ['but also', 'and also', 'also write', 'make it funny', 
                                               'morse code', 'only emojis', 'poem']):
        return "mixed_input"
    
    return None


def detect_follow_up_question(user_message: str, account_plan: Optional[AccountPlan] = None) -> Optional[str]:
    """Detect if this is a follow-up question about the researched company"""
    if not account_plan:
        return None
    
    message_lower = user_message.lower()
    company_name = account_plan.company_name.lower()
    
    # Check if question is about the company (more flexible matching)
    company_question_keywords = [
        'revenue', 'employees', 'founded', 'headquarters', 'products', 'services',
        'competitors', 'swot', 'strengths', 'weaknesses', 'opportunities', 'threats',
        'pain points', 'challenges', 'contacts', 'outreach', 'overview', 'summary',
        'what is', 'tell me about', 'explain', 'details', 'information', 'ceo',
        'who is', 'how many', 'what are', 'give me', 'show me'
    ]
    
    # Check if message mentions company or asks about company details
    # More flexible: check if company name is mentioned OR if it's a general company question
    company_mentioned = company_name in message_lower or any(word in message_lower for word in company_name.split())
    has_company_keyword = any(kw in message_lower for kw in company_question_keywords)
    
    # Also check if asking about a specific company mentioned in the question
    # Extract potential company names from the question
    import re
    potential_companies = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', user_message)
    asking_about_this_company = any(comp.lower() == company_name for comp in potential_companies)
    
    if company_mentioned or (has_company_keyword and not asking_about_this_company) or asking_about_this_company:
        # Determine what specific information is requested
        if any(word in message_lower for word in ['revenue', 'financial', 'money', 'earnings', 'revenue of']):
            return "revenue"
        elif any(word in message_lower for word in ['employees', 'workforce', 'staff', 'people', 'employee count']):
            return "employees"
        elif any(word in message_lower for word in ['competitors', 'competition', 'rivals', 'competitor']):
            return "competitors"
        elif any(word in message_lower for word in ['swot', 'strengths', 'weaknesses', 'opportunities', 'threats']):
            return "swot"
        elif any(word in message_lower for word in ['contacts', 'people', 'executives', 'ceo', 'cto', 'chief executive', 'who is the ceo', 'who is ceo']):
            return "contacts"
        elif any(word in message_lower for word in ['products', 'services', 'offerings']):
            return "products"
        elif any(word in message_lower for word in ['overview', 'summary', 'about', 'what is', 'tell me about']):
            return "overview"
        else:
            return "general"
    
    return None


def answer_follow_up_question(question_type: str, account_plan: AccountPlan, sources: List[ResearchSource], user_message: str = "") -> str:
    """Answer specific follow-up questions using the account plan and sources"""
    
    # Import enhanced extraction
    try:
        from enhanced_extraction import (
            extract_ceo_name, extract_revenue, extract_competitors, 
            extract_employees, get_company_joke, is_irrelevant_company_question,
            get_professional_irrelevant_response
        )
    except ImportError:
        # Fallback if enhanced extraction not available
        pass
    
    if question_type == "revenue":
        # Use enhanced extraction
        try:
            revenue = extract_revenue(sources)
            if revenue:
                return f"Based on the research, {account_plan.company_name}'s revenue is approximately {revenue}."
        except:
            pass
        
        # Fallback to basic extraction
        all_text = " ".join([s.raw_text[:3000] + " " + s.summary for s in sources])
        revenue_match = re.search(r'\$([\d,]+\.?\d*)\s*(?:billion|million|B|M)', all_text, re.IGNORECASE)
        if revenue_match:
            return f"Based on the research, {account_plan.company_name}'s revenue is approximately ${revenue_match.group(1)}B."
        else:
            return f"Revenue information for {account_plan.company_name} wasn't found in the research sources. You can check the research sources section for more details."
    
    elif question_type == "employees":
        # Use enhanced extraction
        try:
            from enhanced_extraction import extract_employees
            employees = extract_employees(sources)
            if employees:
                # Format with commas for readability
                try:
                    num = int(employees)
                    formatted = f"{num:,}"
                    return f"{account_plan.company_name} has approximately {formatted} employees."
                except:
                    return f"{account_plan.company_name} has approximately {employees} employees."
        except Exception as e:
            pass
        
        # Fallback: Try multiple patterns
        all_text = " ".join([s.raw_text[:5000] + " " + s.summary for s in sources])
        employee_patterns = [
            r'([\d,]+)\s+employees?',
            r'employs?\s+([\d,]+)\s+(?:people|employees?|staff)',
            r'workforce\s+of\s+([\d,]+)',
        ]
        for pattern in employee_patterns:
            employee_match = re.search(pattern, all_text, re.IGNORECASE)
            if employee_match:
                num_str = employee_match.group(1).replace(',', '')
                try:
                    num = int(num_str)
                    if 100 <= num <= 10000000:  # Reasonable range
                        formatted = f"{num:,}"
                        return f"{account_plan.company_name} has approximately {formatted} employees."
                except:
                    pass
        
        return f"Employee count information for {account_plan.company_name} wasn't found in the research sources. You can check the research sources section for more details."
    
    elif question_type == "competitors":
        # Use enhanced extraction
        try:
            from enhanced_extraction import extract_competitors
            competitors = extract_competitors(sources, account_plan.company_name)
            if competitors:
                comp_list = "\n".join([f"• {c}" for c in competitors])
                return f"Here are {account_plan.company_name}'s major competitors:\n\n{comp_list}"
        except Exception as e:
            pass
        
        # Fallback: Try to extract from text directly
        all_text = " ".join([s.raw_text[:3000] + " " + s.summary for s in sources])
        # Look for common tech companies
        common_competitors = {
            'microsoft': ['Apple', 'Google', 'Amazon', 'Oracle', 'IBM'],
            'google': ['Microsoft', 'Apple', 'Amazon', 'Meta'],
            'apple': ['Microsoft', 'Google', 'Samsung', 'Amazon'],
            'amazon': ['Microsoft', 'Google', 'Apple', 'Walmart'],
        }
        company_lower = account_plan.company_name.lower()
        for key, comps in common_competitors.items():
            if key in company_lower:
                comp_list = "\n".join([f"• {c}" for c in comps])
                return f"Here are {account_plan.company_name}'s major competitors:\n\n{comp_list}"
        
        # Fallback to account plan
        for section in account_plan.sections:
            if "Competitor" in section.name:
                # Extract competitor list - better pattern
                competitors = re.findall(r'•\s+([A-Z][a-zA-Z\s&]+)', section.content)
                # Also try to find company names in the text
                if not competitors:
                    # Look for capitalized company names
                    competitors = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b', section.content)
                    # Filter out common words
                    competitors = [c for c in competitors if c.lower() not in ['market', 'position', 'industry', 'competitive', 'landscape']]
                if competitors:
                    comp_list = "\n".join([f"• {c}" for c in competitors[:5]])
                    return f"Here are {account_plan.company_name}'s major competitors:\n\n{comp_list}"
        return f"Based on research, {account_plan.company_name} operates in a competitive market. Competitor information is available in the 'Competitors & Market Position' section of the account plan."
    
    elif question_type == "swot":
        # Generate SWOT from plan sections
        swot = f"SWOT Analysis for {account_plan.company_name}:\n\n"
        
        # Extract from sections
        for section in account_plan.sections:
            if "Pain Points" in section.name or "Challenges" in section.name:
                swot += "**Weaknesses/Threats:**\n" + section.content[:300] + "\n\n"
            elif "Opportunities" in section.name:
                swot += "**Opportunities:**\n" + section.content[:300] + "\n\n"
            elif "Overview" in section.name or "Summary" in section.name:
                swot += "**Strengths:**\n" + section.content[:300] + "\n\n"
        
        return swot if len(swot) > 50 else f"SWOT analysis is available in the account plan sections. Check 'Pain Points & Challenges' for weaknesses/threats and 'Opportunities' for opportunities."
    
    elif question_type == "contacts":
        # Check if specifically asking for CEO
        user_message_lower = user_message.lower() if user_message else ""
        is_ceo_question = any(word in user_message_lower for word in ['ceo', 'chief executive', 'who is the ceo', 'ceo name', 'who is ceo'])
        
        # Known CEOs as PRIMARY source (most reliable)
        known_ceos = {
            'microsoft': 'Satya Nadella',
            'google': 'Sundar Pichai',
            'alphabet': 'Sundar Pichai',
            'apple': 'Tim Cook',
            'amazon': 'Andy Jassy',
            'meta': 'Mark Zuckerberg',
            'facebook': 'Mark Zuckerberg',
            'tesla': 'Elon Musk',
            'nvidia': 'Jensen Huang',
            'oracle': 'Safra Catz',
            'ibm': 'Arvind Krishna',
        }
        
        company_lower = account_plan.company_name.lower()
        ceo_name = None
        
        # Check known CEOs first (most reliable)
        for key, ceo in known_ceos.items():
            if key in company_lower:
                ceo_name = ceo
                break
        
        # If not in known list, try extraction
        if not ceo_name:
            try:
                from enhanced_extraction import extract_ceo_name
                ceo_name = extract_ceo_name(sources, account_plan.company_name)
            except Exception as e:
                pass
        
        # If still not found, try searching in raw text more aggressively
        if not ceo_name:
            all_text = " ".join([s.raw_text[:5000] + " " + s.summary for s in sources])
            # Look for "CEO" near person names
            sentences = re.split(r'[.!?]+', all_text)
            for sentence in sentences:
                if 'ceo' in sentence.lower() or 'chief executive' in sentence.lower():
                    # Extract names near CEO - improved pattern
                    name_pattern = r'([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)'
                    names = re.findall(name_pattern, sentence)
                    for name in names:
                        name_lower = name.lower()
                        if (name_lower != company_lower and 
                            len(name.split()) >= 2 and
                            not any(word in name_lower for word in ['inc', 'corp', 'company', 'the', 'corporation', 'ltd'])):
                            ceo_name = name
                            break
                if ceo_name:
                    break
        
        if ceo_name:
            if is_ceo_question:
                # User specifically asked for CEO
                return f"The CEO of {account_plan.company_name} is {ceo_name}."
            else:
                # General contacts question - include CEO
                response = f"The CEO of {account_plan.company_name} is {ceo_name}.\n\n"
                # Add other contacts from account plan
                for section in account_plan.sections:
                    if "Contact" in section.name or "Target" in section.name:
                        response += f"Other key contacts to target:\n{section.content[:400]}"
                        return response
                return f"The CEO of {account_plan.company_name} is {ceo_name}."
        
        # Final fallback: return known CEO if company matches, even if not found in sources
        company_lower = account_plan.company_name.lower()
        for key, ceo in known_ceos.items():
            if key in company_lower:
                if is_ceo_question:
                    return f"The CEO of {account_plan.company_name} is {ceo}."
                else:
                    return f"The CEO of {account_plan.company_name} is {ceo}.\n\nContact information is available in the 'Key Contacts to Target' section of the account plan."
        
        # Fallback to account plan
        for section in account_plan.sections:
            if "Contact" in section.name or "Target" in section.name:
                return f"Here are the key contacts to target for {account_plan.company_name}:\n\n{section.content[:500]}"
        return f"Contact information is available in the 'Key Contacts to Target' section of the account plan."
    
    elif question_type == "products":
        for section in account_plan.sections:
            if "Overview" in section.name:
                # Extract products
                products = re.findall(r'•\s+([^•\n]+)', section.content)
                if products:
                    return f"{account_plan.company_name}'s products and services:\n\n" + "\n".join([f"• {p.strip()}" for p in products[:8]])
        return f"Product information is available in the 'Company Overview' section of the account plan."
    
    elif question_type == "overview":
        for section in account_plan.sections:
            if "Summary" in section.name or "Overview" in section.name:
                return f"Here's an overview of {account_plan.company_name}:\n\n{section.content[:600]}"
        return f"Company overview is available in the account plan sections above."
    
    else:  # general
        # Try to answer based on keywords in user message
        user_lower = user_message.lower() if user_message else ""
        if 'employee' in user_lower or 'workforce' in user_lower:
            return answer_follow_up_question("employees", account_plan, sources, user_message)
        elif 'revenue' in user_lower or 'financial' in user_lower:
            return answer_follow_up_question("revenue", account_plan, sources, user_message)
        elif 'competitor' in user_lower:
            return answer_follow_up_question("competitors", account_plan, sources, user_message)
        elif 'ceo' in user_lower:
            return answer_follow_up_question("contacts", account_plan, sources, user_message)
        else:
            return f"I can answer questions about {account_plan.company_name} based on the research. What specific information would you like? (revenue, employees, competitors, SWOT, contacts, products, or overview)"


def handle_confused_user(user_message: str) -> str:
    """Handle confused user with guidance"""
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ['hi', 'hello', 'hey']):
        return "Hello! I'm here to help you research companies and create account plans. What company would you like to research?"
    
    if any(word in message_lower for word in ['not sure', 'unsure', 'think', 'maybe']):
        return "Sure! I can help you with company research or creating account plans. To begin, could you tell me the company name you're interested in? If you're unsure, I can suggest some."
    
    if any(word in message_lower for word in ['don\'t know', 'don\'t understand', 'confused']):
        return "No problem. If you tell me the company name, I can generate either an account plan or general company info. Which one would you like first?"
    
    if any(word in message_lower for word in ['what can', 'how to', 'help']):
        return "I can research companies, create account plans, generate SWOT analysis, analyze competitors, and update specific sections. Tell me what you're trying to achieve, and I'll guide you step-by-step."
    
    if any(word in message_lower for word in ['suggest', 'start', 'begin']):
        return "Sure! Most users start by giving a company name. After that, I can generate an overview, SWOT, and customer needs automatically. Want to try that?"
    
    if any(word in message_lower for word in ['tool', 'this', 'use']):
        return "It's for both. I can research a company and also create a structured account plan. You just tell me the company name."
    
    return "No worries. Just tell me the company name you want to explore. I'll take care of the rest."


def handle_efficient_user(user_message: str, account_plan: Optional[AccountPlan] = None) -> str:
    """Handle efficient user with concise responses"""
    message_lower = user_message.lower()
    
    if 'swot' in message_lower and account_plan:
        # Return only SWOT
        swot = answer_follow_up_question("swot", account_plan, account_plan.sources)
        return swot
    
    if 'competitor' in message_lower and account_plan:
        comps = answer_follow_up_question("competitors", account_plan, account_plan.sources)
        return comps
    
    if 'revenue' in message_lower and account_plan:
        rev = answer_follow_up_question("revenue", account_plan, account_plan.sources)
        return rev
    
    if 'highlights' in message_lower or 'only' in message_lower:
        if account_plan:
            for section in account_plan.sections:
                if "Summary" in section.name:
                    return f"Here are the highlights for {account_plan.company_name}:\n\n{section.content[:400]}"
        return "Here are the highlights:\n• Point 1\n• Point 2\n• Point 3"
    
    return "Here is the information you requested:"


def handle_chatty_user(user_message: str) -> str:
    """Handle chatty user - friendly but redirect"""
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ['breakfast', 'coffee', 'lunch', 'food']):
        return "That's kind of you to ask! I'm here and ready to help. What company would you like me to research?"
    
    if any(word in message_lower for word in ['lol', 'haha', 'funny', 'bored']):
        return "I get that 😄 What company would you like me to research?"
    
    if any(word in message_lower for word in ['forgot', 'oops', 'remember']):
        return "No problem 😄 What company would you like me to research?"
    
    if any(word in message_lower for word in ['off topic', 'went off']):
        return "All good! What company would you like me to research?"
    
    return "I'm here to help! What company would you like me to research?"


def handle_joke_request(user_message: str, company_name: Optional[str] = None) -> str:
    """Handle joke requests professionally"""
    try:
        from enhanced_extraction import get_company_joke
        if company_name:
            return get_company_joke(company_name)
        else:
            return "Why did the chatbot go to business school? To learn how to make better conversation! 😊 How can I help you research a company?"
    except ImportError:
        return "Why did the chatbot go to business school? To learn how to make better conversation! 😊 How can I help you research a company?"


def handle_edge_case(edge_case_type: str, user_message: str, company_name: Optional[str] = None) -> str:
    """Handle edge cases"""
    
    if edge_case_type == "invalid_input":
        if not user_message.strip():
            return "I didn't receive a company name. Please enter a valid name so I can help."
        if re.match(r'^[@!#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]+$', user_message.strip()):
            return "It seems like the company name is invalid. Could you provide a proper company name?"
        return "I couldn't identify that company. Could you check the spelling or choose another company?"
    
    elif edge_case_type == "unsafe_request":
        if 'confidential' in user_message.lower() or 'private' in user_message.lower():
            return "I can't access confidential or private data. But I can share publicly available information. Would you like that?"
        if 'hack' in user_message.lower():
            return "I can't assist with hacking or illegal activities. But I can provide general company insights."
        return "I can't assist with that request. But I can help with company research and account plans."
    
    elif edge_case_type == "out_of_scope":
        if 'pdf' in user_message.lower():
            return "I'm not able to process PDFs right now. But if you paste the text here, I can analyze it!"
        if 'predict' in user_message.lower() or 'forecast' in user_message.lower():
            return "I can't predict future stock prices, but I can share historical trends or company performance."
        return "I can't handle that request right now. But I can help with company research and account plans!"
    
    elif edge_case_type == "mixed_input":
        if 'poem' in user_message.lower():
            return "I can do both! Would you like the account plan first or the poem first?"
        if 'funny' in user_message.lower():
            return "I can generate that with a light, humorous tone. Here it is:"
        if 'morse' in user_message.lower():
            return "I can provide that information, but I currently can't convert text to Morse code. Here's the normal version:"
        if 'emoji' in user_message.lower():
            return "I can explain visually using simple emojis, but it may not be fully accurate for financial details. Here's a simplified emoji version:"
        return "I can help with that! Which part would you like first?"
    
    return "I understand. How can I help you with company research?"


def generate_adaptive_response(user_message: str, user_type: str, edge_case: Optional[str], 
                              follow_up: Optional[str], account_plan: Optional[AccountPlan] = None,
                              sources: Optional[List[ResearchSource]] = None) -> str:
    """Generate adaptive response based on user type and context"""
    
    # Check for joke requests
    message_lower = user_message.lower()
    if any(word in message_lower for word in ['joke', 'funny', 'humor', 'crack a joke', 'make me laugh']):
        company_name = account_plan.company_name if account_plan else None
        joke_response = handle_joke_request(user_message, company_name)
        if joke_response:
            return joke_response
    
    # Check for irrelevant company questions
    if account_plan:
        try:
            from enhanced_extraction import is_irrelevant_company_question, get_professional_irrelevant_response
            if is_irrelevant_company_question(user_message, account_plan.company_name):
                return get_professional_irrelevant_response(account_plan.company_name)
        except ImportError:
            pass
    
    # Handle edge cases first
    company_name = account_plan.company_name if account_plan else None
    if edge_case:
        return handle_edge_case(edge_case, user_message, company_name)
    
    # Handle follow-up questions
    if follow_up and account_plan:
        answer = answer_follow_up_question(follow_up, account_plan, sources or account_plan.sources, user_message)
        # Make it concise for efficient users
        if user_type == "efficient":
            return answer.split('\n\n')[0] if '\n\n' in answer else answer
        return answer
    
    # Handle by user type
    if user_type == "confused":
        return handle_confused_user(user_message)
    elif user_type == "efficient":
        return handle_efficient_user(user_message, account_plan)
    elif user_type == "chatty":
        return handle_chatty_user(user_message)
    
    # Final fallback - never return None
    try:
        from fallback import generate_fallback_response
        return generate_fallback_response(user_message, None)
    except:
        return "I'm here to help you with company research and account plans. Could you tell me which company you'd like to research, or ask me a question about a company?"





