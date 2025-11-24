"""
Fallback Module - Works without OpenAI API
Provides rule-based responses, template-based account plans, and simple text analysis
"""

import re
from typing import Dict, List, Optional
from agent import ResearchSource, AccountPlanSection


def extract_company_name(text: str) -> Optional[str]:
    """Extract company name from text using simple heuristics"""
    # Look for capitalized words that might be company names
    words = text.split()
    potential_companies = []
    
    for i, word in enumerate(words):
        # Skip common words
        if word.lower() in ['research', 'about', 'company', 'the', 'a', 'an', 'for', 'to', 'i', 'want', 'would', 'like']:
            continue
        
        # Look for capitalized words
        if word[0].isupper() and len(word) > 2:
            # Check if next word is also capitalized (multi-word company names)
            if i + 1 < len(words) and words[i + 1][0].isupper():
                potential_companies.append(f"{word} {words[i + 1]}")
            else:
                potential_companies.append(word)
    
    # Return the first substantial company name found
    for company in potential_companies:
        if len(company) > 3:
            return company
    
    return None


def analyze_intent_fallback(user_message: str) -> Dict:
    """Enhanced fallback intent analysis with edge case detection"""
    try:
        from edge_case_handler import detect_user_type, detect_edge_case, detect_follow_up_question
    except ImportError:
        # Fallback if edge_case_handler not available
        pass
    
    message_lower = user_message.lower()
    
    # Check for research intent
    research_keywords = ['research', 'find', 'search', 'information', 'about', 'company', 'plan', 'account']
    is_research = any(keyword in message_lower for keyword in research_keywords)
    
    # Extract company name
    company_name = extract_company_name(user_message)
    
    # Determine urgency
    urgency = "normal"
    if any(word in message_lower for word in ['urgent', 'quick', 'fast', 'asap', 'immediately']):
        urgency = "high"
    elif any(word in message_lower for word in ['whenever', 'later', 'no rush']):
        urgency = "low"
    
    # Determine clarity
    clarity = "clear"
    if any(word in message_lower for word in ['not sure', 'unsure', 'maybe', 'think', 'perhaps', 'confused', 'don\'t know']):
        clarity = "confused"
    elif len(user_message.split()) < 3:
        clarity = "vague"
    
    # Check for topic drift
    topic_drift = False
    off_topic_words = ['weather', 'sports', 'news', 'movie', 'music', 'food', 'recipe']
    if any(word in message_lower for word in off_topic_words) and not is_research:
        topic_drift = True
    
    # Determine intent
    intent = "start_research" if (is_research and company_name) else "clarify"
    
    # Check for edge cases
    edge_case = None
    try:
        from edge_case_handler import detect_edge_case
        edge_case = detect_edge_case(user_message)
        if edge_case:
            intent = "edge_case"
    except ImportError:
        pass
    
    return {
        "intent": intent,
        "company_name": company_name,
        "urgency": urgency,
        "clarity": clarity,
        "topic_drift": topic_drift,
        "edge_case": edge_case
    }


def generate_fallback_response(user_message: str, context: List[Dict] = None) -> str:
    """Generate conversational response without LLM"""
    if not user_message or not user_message.strip():
        return "I'm here to help you research companies and create account plans. What company would you like to research?"
    
    message_lower = user_message.lower().strip()
    
    # Check for joke requests
    if any(word in message_lower for word in ['joke', 'funny', 'humor', 'crack a joke', 'make me laugh', 'tell me a joke']):
        try:
            from edge_case_handler import handle_joke_request
            return handle_joke_request(user_message, None)
        except:
            return "Why did the chatbot go to business school? To learn how to make better conversation! 😊 How can I help you research a company?"
    
    # Greeting responses
    if any(word in message_lower for word in ['hi', 'hello', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening']):
        return "Hello! I'm here to help you research companies and create account plans. What company would you like to research?"
    
    # Research request
    if any(word in message_lower for word in ['research', 'find', 'search', 'information', 'about', 'i want', 'i would like', 'can i research', 'let me research']):
        company = extract_company_name(user_message)
        if company:
            return f"Great! I'll help you research {company}. Let me gather information from multiple sources. This may take a moment..."
        else:
            return "I'd be happy to help you research a company! Which company would you like me to research?"
    
    # Thank you responses
    if any(word in message_lower for word in ['thank', 'thanks', 'appreciate', 'grateful']):
        return "You're welcome! Is there anything else you'd like to know or research?"
    
    # Confused user
    if any(word in message_lower for word in ['help', 'how', 'what', 'confused', 'unsure', 'not sure', 'don\'t know', 'don\'t understand']):
        return "I can help you research companies and generate account plans. Just tell me the company name, for example: 'Research Microsoft' or 'I need an account plan for Apple'."
    
    # Questions about companies (CEO, revenue, competitors, etc.)
    if any(word in message_lower for word in ['ceo', 'revenue', 'competitor', 'employee', 'employees', 'founded', 'headquarters', 'products', 'services']):
        return "I'd be happy to answer questions about companies! First, please tell me which company you'd like to know about, or ask me to research a company first."
    
    # Off-topic handling
    if any(word in message_lower for word in ['weather', 'sports', 'movie', 'music', 'recipe', 'cooking', 'travel', 'politics', 'prime minister', 'president']):
        return "I'm focused on helping with company research and account plans. What company would you like me to research?"
    
    # Questions starting with "who", "what", "where", "when", "why", "how"
    if any(message_lower.startswith(word) for word in ['who', 'what', 'where', 'when', 'why', 'how']):
        return "I can help answer questions about companies! Please tell me which company you're asking about, or ask me to research a company first."
    
    # Default response - ALWAYS return something
    return "I understand. I'm here to help you research companies and create account plans. Could you tell me which company you'd like to research, or ask me a question about a company?"


def summarize_content_fallback(title: str, text: str) -> str:
    """Create a simple summary without LLM"""
    if not text or text.startswith('['):
        return f"Content from {title} could not be fully retrieved."
    
    # Extract first few sentences
    sentences = re.split(r'[.!?]+', text)
    meaningful_sentences = [s.strip() for s in sentences if len(s.strip()) > 20][:3]
    
    summary = f"Key points from {title}:\n"
    for i, sentence in enumerate(meaningful_sentences, 1):
        summary += f"• {sentence[:200]}{'...' if len(sentence) > 200 else ''}\n"
    
    # Add a note about potential questions
    summary += "\nNote: Some details may need verification from additional sources."
    
    return summary


def detect_conflicts_fallback(sources: List[ResearchSource]) -> List[str]:
    """Simple conflict detection without LLM"""
    conflicts = []
    
    if len(sources) < 2:
        return conflicts
    
    # Look for numerical discrepancies (revenue, employee count, etc.)
    numbers = {}
    for source in sources:
        # Extract numbers that might be metrics
        nums = re.findall(r'\$?[\d,]+\.?\d*\s*(?:billion|million|thousand|B|M|K|employees|people)', source.summary, re.IGNORECASE)
        for num in nums:
            if num not in numbers:
                numbers[num] = []
            numbers[num].append(source.title)
    
    # Check for conflicting numbers
    for num, sources_list in numbers.items():
        if len(sources_list) > 1:
            conflicts.append(f"Different sources report different values for {num}")
    
    return conflicts[:3]  # Limit to 3 conflicts


def extract_company_info(sources: List[ResearchSource], company_name: str = "") -> Dict:
    """Extract detailed company information from research sources - COMPANY SPECIFIC"""
    if not company_name:
        company_name = ""
    
    company_name_lower = company_name.lower()
    company_name_words = company_name_lower.split()
    
    # Filter sources to only include those relevant to the company
    # This prevents data leakage from other companies
    relevant_sources = []
    for source in sources:
        source_text = (source.raw_text[:2000] + " " + source.summary + " " + source.title).lower()
        # Check if company name appears in source (at least one word match for multi-word names)
        if company_name_lower in source_text or any(word in source_text for word in company_name_words if len(word) > 2):
            relevant_sources.append(source)
    
    # Use all sources if no matches found (fallback)
    if not relevant_sources:
        relevant_sources = sources
    
    # Only extract from relevant sources
    all_text = " ".join([s.raw_text[:2000] + " " + s.summary for s in relevant_sources])
    all_text_lower = all_text.lower()
    
    info = {
        "industry": None,
        "products": [],
        "services": [],
        "revenue": None,
        "employees": None,
        "founded": None,
        "headquarters": None,
        "key_people": [],
        "recent_news": [],
        "competitors": [],
        "technologies": []
    }
    
    # Extract industry
    industries = {
        'technology': ['tech', 'software', 'saas', 'cloud', 'ai', 'machine learning'],
        'finance': ['financial', 'banking', 'fintech', 'payment', 'investment'],
        'healthcare': ['health', 'medical', 'pharmaceutical', 'biotech'],
        'retail': ['retail', 'e-commerce', 'shopping', 'consumer'],
        'manufacturing': ['manufacturing', 'production', 'industrial'],
        'consulting': ['consulting', 'advisory', 'services']
    }
    
    for industry, keywords in industries.items():
        if any(keyword in all_text_lower for keyword in keywords):
            info["industry"] = industry.capitalize()
            break
    
    # Extract products/services (look for common patterns)
    product_patterns = [
        r'products?[:\s]+([^\.]+)',
        r'offers?[:\s]+([^\.]+)',
        r'services?[:\s]+([^\.]+)',
        r'provides?[:\s]+([^\.]+)'
    ]
    
    for pattern in product_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        for match in matches[:5]:  # Limit to 5
            items = [item.strip() for item in match.split(',')[:3]]
            info["products"].extend(items)
    
    # Extract revenue/financial info
    revenue_patterns = [
        r'\$([\d,]+\.?\d*)\s*(?:billion|million|B|M)',
        r'revenue[:\s]+\$?([\d,]+\.?\d*)\s*(?:billion|million|B|M)?',
    ]
    for pattern in revenue_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            info["revenue"] = f"${matches[0]}B" if 'billion' in all_text_lower or 'B' in str(matches[0]) else f"${matches[0]}M"
            break
    
    # Extract employee count
    employee_patterns = [
        r'([\d,]+)\s+employees?',
        r'employs?\s+([\d,]+)',
        r'workforce[:\s]+([\d,]+)'
    ]
    for pattern in employee_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            info["employees"] = matches[0]
            break
    
    # Extract founding year
    year_matches = re.findall(r'founded[:\s]+(\d{4})', all_text, re.IGNORECASE)
    if year_matches:
        info["founded"] = year_matches[0]
    
    # Extract key people (CEO, CTO, etc.)
    people_patterns = [
        r'(?:CEO|CTO|CFO|President)[:\s]+([A-Z][a-z]+\s+[A-Z][a-z]+)',
        r'([A-Z][a-z]+\s+[A-Z][a-z]+)[,\s]+(?:CEO|CTO|CFO|President)'
    ]
    for pattern in people_patterns:
        matches = re.findall(pattern, all_text)
        info["key_people"].extend(matches[:3])
    
    # Extract competitors (look for "competitors", "competes with", etc.) - COMPANY SPECIFIC
    competitor_keywords = ['competitor', 'competes with', 'rival', 'vs', 'versus']
    sentences = re.split(r'[.!?]+', all_text)
    for sentence in sentences:
        # Only process sentences that mention the company (to avoid wrong company data)
        sentence_lower = sentence.lower()
        if company_name_lower and company_name_lower not in sentence_lower:
            # Skip sentences that don't mention the target company
            continue
            
        if any(kw in sentence_lower for kw in competitor_keywords):
            # Extract company names (capitalized words)
            companies = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', sentence)
            if company_name_lower:
                # Filter out the target company and common false positives
                filtered = [c for c in companies 
                           if c.lower() != company_name_lower 
                           and c.lower() not in ['the', 'company', 'corporation', 'inc', 'ltd', 'llc']
                           and len(c) > 2]
                info["competitors"].extend(filtered[:3])
            else:
                info["competitors"].extend(companies[:3])
    
    # Extract technologies mentioned
    tech_keywords = ['ai', 'artificial intelligence', 'machine learning', 'cloud', 'saas', 'api', 'blockchain', 'iot']
    for keyword in tech_keywords:
        if keyword in all_text_lower:
            info["technologies"].append(keyword.title())
    
    # Clean up duplicates
    info["products"] = list(set(info["products"][:10]))
    info["competitors"] = list(set(info["competitors"][:5]))
    info["key_people"] = list(set(info["key_people"][:5]))
    
    return info


def generate_account_plan_fallback(company_name: str, sources: List[ResearchSource]) -> List[AccountPlanSection]:
    """Generate detailed account plan using extracted information from research sources - COMPANY SPECIFIC"""
    
    # Validate company name
    if not company_name or not company_name.strip():
        raise ValueError("Company name is required for account plan generation")
    
    company_name = company_name.strip()
    
    # Filter sources to ensure they're relevant to this company
    company_name_lower = company_name.lower()
    company_name_words = [w for w in company_name_lower.split() if len(w) > 2]
    
    # Filter sources by company name relevance
    filtered_sources = []
    for source in sources:
        source_text = (source.raw_text[:1000] + " " + source.summary + " " + source.title).lower()
        # Check if company name or significant words appear in source
        if (company_name_lower in source_text or 
            any(word in source_text for word in company_name_words) or
            (company_name_words and company_name_words[0] in source_text)):
            filtered_sources.append(source)
    
    # Use filtered sources, or all if none match (shouldn't happen, but safety)
    sources_to_use = filtered_sources if filtered_sources else sources
    
    # Extract detailed information from sources - COMPANY SPECIFIC
    company_info = extract_company_info(sources_to_use, company_name)
    
    # Combine all source summaries for context (use filtered sources)
    all_summaries = "\n".join([f"• {s.summary[:300]}" for s in sources_to_use[:5]])
    all_text_sample = " ".join([s.raw_text[:500] for s in sources_to_use[:3]])
    
    sections = []
    
    # Executive Summary - Use extracted info (validate company name matches)
    exec_summary = f"""Based on comprehensive research from {len(sources_to_use)} sources, {company_name} is a{'n ' + company_info['industry'] if company_info['industry'] else ' major'} company.
    
Key Highlights:
• Industry: {company_info['industry'] or 'Technology/Business Services'}
{f"• Revenue: {company_info['revenue']}" if company_info['revenue'] else ""}
{f"• Employees: {company_info['employees']}" if company_info['employees'] else ""}
{f"• Founded: {company_info['founded']}" if company_info['founded'] else ""}
{f"• Key Products/Services: {', '.join(company_info['products'][:5])}" if company_info['products'] else "• Multiple products and services"}
• Research indicates strong market presence and potential opportunities for engagement

Research Sources Analyzed:
{all_summaries[:500]}..."""
    
    sections.append(AccountPlanSection(
        name="Executive Summary",
        content=exec_summary,
        editable=True
    ))
    
    # Company Overview - Detailed
    overview = f"""Company: {company_name}

Business Information:
• Industry: {company_info['industry'] or 'Technology/Business Services'}
{f"• Founded: {company_info['founded']}" if company_info['founded'] else ""}
{f"• Headquarters: {company_info['headquarters']}" if company_info['headquarters'] else ""}
{f"• Revenue: {company_info['revenue']}" if company_info['revenue'] else ""}
{f"• Employees: {company_info['employees']}" if company_info['employees'] else ""}

{chr(10) + "Products & Services:" + chr(10) if company_info['products'] else ""}
{chr(10).join([f"• {p}" for p in company_info['products'][:8]]) if company_info['products'] else "• Multiple products and services across various sectors"}

{chr(10) + "Technologies & Focus Areas:" + chr(10) if company_info['technologies'] else ""}
{chr(10).join([f"• {t}" for t in company_info['technologies'][:5]]) if company_info['technologies'] else "• Technology-focused operations"}

Market Position:
• Active player in the {company_info['industry'].lower() if company_info['industry'] else 'technology'} sector
• Strong market presence based on research findings
• Multiple information sources confirm company's industry standing

Note: Detailed information extracted from {len(sources_to_use)} research sources specific to {company_name}. See Research Sources section below for full details."""
    
    sections.append(AccountPlanSection(
        name="Company Overview",
        content=overview,
        editable=True
    ))
    
    # Key Contacts - Use extracted people info
    key_people_section = ""
    if company_info['key_people']:
        key_people_section = "Key Leadership Identified:" + chr(10) + chr(10).join([f"• {person} (Leadership)" for person in company_info['key_people']]) + chr(10) + chr(10)
    
    contacts = f"""Recommended Contacts to Target:

{key_people_section}Primary Targets:
• C-Level Executives (CEO, CTO, CFO, President)
• Department Heads (IT, Operations, Sales, Marketing)
• Decision Makers in Technology/Innovation
• Business Development & Partnerships Team
• Product Management Leadership

Contact Strategy:
• Research specific contacts via LinkedIn
• Use company directories and professional networks
• Identify decision makers in relevant departments
• Focus on technology and innovation leaders

Note: Specific contact information should be researched through LinkedIn, company websites, or professional directories."""
    
    sections.append(AccountPlanSection(
        name="Key Contacts to Target",
        content=contacts,
        editable=True
    ))
    
    # Pain Points - Extract from content
    all_text_lower = " ".join([s.raw_text[:1000].lower() + " " + s.summary.lower() for s in sources])
    
    pain_points_list = []
    pain_keywords = {
        'Digital Transformation': ['digital transformation', 'modernization', 'legacy systems', 'outdated'],
        'Scalability': ['scaling', 'growth challenges', 'infrastructure', 'capacity'],
        'Competition': ['competitive', 'market pressure', 'competition', 'rival'],
        'Innovation': ['innovation', 'keeping up', 'technology adoption', 'disruption'],
        'Efficiency': ['efficiency', 'optimization', 'cost reduction', 'streamlining'],
        'Data & Analytics': ['data', 'analytics', 'insights', 'decision making']
    }
    
    for pain_point, keywords in pain_keywords.items():
        if any(kw in all_text_lower for kw in keywords):
            pain_points_list.append(pain_point)
    
    # Build default pain points string
    default_pain_points = chr(10).join([
        "• Digital Transformation Needs",
        "• Operational Efficiency Improvements", 
        "• Technology Modernization",
        "• Cost Optimization",
        "• Competitive Market Pressures"
    ])
    
    pain_points_content = chr(10).join([f"• {pp}" for pp in pain_points_list]) if pain_points_list else default_pain_points
    
    industry_sector = company_info['industry'].lower() if company_info['industry'] else 'technology'
    
    pain_points = f"""Potential Pain Points & Challenges (Based on Research):

{pain_points_content}

Industry-Specific Challenges:
• Staying competitive in the {industry_sector} sector
• Managing growth and scalability
• Technology adoption and integration
• Market positioning and differentiation

Note: These are potential pain points identified from research. Specific challenges should be confirmed through direct engagement and discovery meetings."""
    
    sections.append(AccountPlanSection(
        name="Pain Points & Challenges",
        content=pain_points,
        editable=True
    ))
    
    # Opportunities - Based on extracted tech and company info
    opportunities_list = []
    
    if company_info['technologies']:
        opportunities_list.append(f"AI/ML Integration: Leverage {', '.join(company_info['technologies'][:3])} capabilities for enhanced solutions")
    
    if 'cloud' in all_text_lower or 'saas' in all_text_lower:
        opportunities_list.append("Cloud Solutions: Cloud migration, SaaS optimization, or hybrid cloud strategies")
    
    if 'data' in all_text_lower or 'analytics' in all_text_lower:
        opportunities_list.append("Data Analytics: Advanced analytics, business intelligence, or data-driven decision making")
    
    if company_info['products']:
        opportunities_list.append(f"Product Enhancement: Integration opportunities with existing {company_info['products'][0] if company_info['products'] else 'products'}")
    
    # Default opportunities if none found
    if not opportunities_list:
        opportunities_list = [
            "Automation Solutions: Streamline operations with AI-powered automation",
            "Data Analytics: Leverage data insights for better decision-making",
            "Customer Experience: Enhance customer interactions with AI tools",
            "Process Optimization: Improve efficiency through technology solutions",
            "Innovation Support: Accelerate innovation with AI capabilities"
        ]
    
    # Build opportunities content
    opportunities_content = chr(10).join([f"• {opp}" for opp in opportunities_list[:6]])
    tech_focus = company_info['technologies'][0] if company_info['technologies'] else 'technology'
    industry_focus = company_info['industry'].lower() if company_info['industry'] else 'technology'
    
    opportunities = f"""Opportunities (where AI/technology can help):

{opportunities_content}

Strategic Opportunities:
• Technology Partnership: Collaborate on {tech_focus} initiatives
• Innovation Programs: Support innovation and R&D efforts
• Digital Transformation: Assist with modernization initiatives
• Market Expansion: Technology solutions for growth

Value Proposition:
• Proven expertise in {industry_focus} solutions
• Track record of successful implementations
• Customized solutions tailored to specific needs"""
    
    sections.append(AccountPlanSection(
        name="Opportunities (where AI/technology can help)",
        content=opportunities,
        editable=True
    ))
    
    # Competitors - Use extracted competitor info
    competitors_section = ""
    if company_info['competitors']:
        competitors_section = "Identified Competitors:" + chr(10) + chr(10).join([f"• {comp}" for comp in company_info['competitors']]) + chr(10) + chr(10)
    
    industry_name = company_info['industry'] or 'Technology/Business Services'
    industry_lower = company_info['industry'].lower() if company_info['industry'] else 'technology'
    
    competitors_text = f"""Competitors & Market Position:

{competitors_section}Market Analysis:
• Industry: {industry_name}
• Market Position: {company_name} operates in a competitive {industry_lower} market
• Competitive Landscape: Multiple players in similar markets and sectors

Competitive Factors:
• Technology leadership and innovation
• Market share and brand recognition
• Product/service portfolio
• Customer base and market reach

Note: Detailed competitor analysis should be conducted through market research. The above competitors were mentioned in research sources."""
    
    sections.append(AccountPlanSection(
        name="Competitors & Market Position",
        content=competitors_text,
        editable=True
    ))
    
    # Outreach Steps - Tailored based on company info
    outreach = f"""Recommended Outreach Steps (next 3 steps):

1. Initial Contact & Research
   - Research key decision makers: {', '.join(company_info['key_people'][:2]) if company_info['key_people'] else 'C-Level executives and department heads'}
   - Reach out via LinkedIn or professional email
   - Introduce your company and value proposition
   - Highlight relevant experience in {company_info['industry'].lower() if company_info['industry'] else 'technology'} sector
   - Request a brief discovery call (15-30 minutes)

2. Discovery Meeting
   - Schedule a meeting to understand their specific needs
   - Discuss current challenges and pain points
   - Explore opportunities in: {', '.join(company_info['technologies'][:2]) if company_info['technologies'] else 'technology and innovation'}
   - Identify decision-making process and stakeholders
   - Understand their priorities and timeline

3. Proposal Development
   - Create a tailored proposal based on discovery findings
   - Address specific needs: {', '.join(pain_points_list[:2]) if pain_points_list else 'technology and business challenges'}
   - Present relevant solutions and case studies
   - Include ROI analysis and implementation timeline
   - Schedule follow-up meeting for proposal review

Next Steps Timeline:
• Week 1-2: Initial contact and research
• Week 2-3: Discovery meeting scheduling
• Week 3-4: Proposal development and presentation"""
    
    sections.append(AccountPlanSection(
        name="Recommended Outreach Steps",
        content=outreach,
        editable=True
    ))
    
    return sections


def enhance_plan_with_sources(company_name: str, sections: List[AccountPlanSection], sources: List[ResearchSource]) -> List[AccountPlanSection]:
    """Enhance the plan with actual information from sources"""
    # Extract additional info
    company_info = extract_company_info(sources, company_name)
    all_text = " ".join([s.raw_text[:2000] + " " + s.summary for s in sources])
    all_text_lower = all_text.lower()
    
    # Update sections with extracted information
    for section in sections:
        if section.name == "Company Overview":
            # Already has detailed info from generate_account_plan_fallback
            # Just ensure it's complete
            if "Technology/Business Services" in section.content and company_info['industry']:
                section.content = section.content.replace("Technology/Business Services", company_info['industry'])
        
        elif section.name == "Key Contacts to Target":
            # Add any additional people found
            if company_info['key_people'] and "Key Leadership Identified:" not in section.content:
                people_list = "\n".join([f"• {person} (Leadership)" for person in company_info['key_people']])
                section.content = f"Key Leadership Identified:\n{people_list}\n\n" + section.content
        
        elif section.name == "Competitors & Market Position":
            # Add competitors if found
            if company_info['competitors']:
                comp_list = "\n".join([f"• {comp}" for comp in company_info['competitors']])
                if "Identified Competitors:" not in section.content:
                    section.content = f"Identified Competitors:\n{comp_list}\n\n" + section.content
    
    return sections

